---
name: api-rate-limit-handler
description: "Use when APIs hit 429 or need retry and backoff."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- rate-limit
- retry
- backoff
- http-429
triggers:
- API membalas 429 atau 5xx berulang
- perlu retry yang menghormati Retry-After
- fan-out ke banyak provider butuh limiter proaktif
dependencies:
- klien HTTP (fetch/requests)
- idempotency key untuk request mutasi
metadata:
  hermes:
    category: software-development
---

# API Rate Limit Handler

Menangani rate limit dan kegagalan sementara dari API eksternal: membaca header
(`Retry-After`, `X-RateLimit-*`), retry dengan exponential backoff + jitter, dan
limiter sisi klien (token bucket) supaya tidak menabrak kuota penyedia.

## When to Use

- Memanggil API eksternal yang punya kuota (OpenAI, Stripe, GitHub, dsb.) dan ingin gagal dengan rapi, bukan crash.
- Menerima `429 Too Many Requests` atau `5xx` sementara dan perlu pemulihan bertahap.
- Membangun klien yang wajib menghormati `Retry-After` / `x-ratelimit-reset`.
- Melakukan fan-out ke banyak provider dan perlu limiter proaktif per provider.
- Pengguna menyebut "handle rate limits", "tambah retry", "backoff", atau "biar tidak kena throttle".

- Bukan untuk: membatasi trafik masuk ke server Anda sendiri (itu middleware rate limiter), antrean job offline (pakai worker queue), atau menggantikan timeout dan circuit breaker; untuk banyak instance pakai limiter bersama berbasis Redis (mis. `upstash-ratelimit`), bukan token bucket in-process.

## Alur kerja

1. **Klasifikasi respons** — 429 dan 408 boleh di-retry; 5xx idempoten boleh; 4xx lain jangan (perbaiki request).
2. **Baca header** — `Retry-After` (detik atau HTTP-date), lalu `X-RateLimit-Reset` / `X-RateLimit-Remaining` bila ada.
3. **Hitung delay** — pakai header dulu; fallback exponential backoff ber-cap dengan full jitter.
4. **Pasang batas** — maksimum percobaan + total timeout, dan catat setiap retry (status, delay, attempt).
5. **Tambahkan limiter proaktif** — token bucket per provider/endpoint sebelum request dikirim.
6. **Amankan mutasi** — request POST/PATCH hanya di-retry bila provider punya idempotency key dan kunci itu stabil.
7. **Verifikasi** — uji 429 palsu (server lokal) dan pastikan jeda serta jumlah percobaan sesuai batas.

## Perintah kunci

Periksa header rate limit dengan curl sebelum menulis kode:

```bash
curl -sS -D - -o /dev/null \
  -H "Authorization: Bearer $TOKEN" \
  https://api.github.com/repos/OWNER/REPO | grep -iE '^(HTTP/|retry-after|x-ratelimit)'
```

Contoh loop Python dengan header + backoff (stdlib):

```python
import random, time, requests

def request_with_retry(url, *, max_attempts=4, timeout=10, session=None, **kw):
    s = session or requests.Session()
    for attempt in range(1, max_attempts + 1):
        r = s.request(kw.pop("method", "GET"), url, timeout=timeout, **kw)
        if r.status_code not in (408, 429) and r.status_code < 500:
            return r
        if attempt == max_attempts:
            return r
        ra = r.headers.get("Retry-After")
        if ra and ra.strip().isdigit():
            delay = float(ra)
        else:
            delay = min(60.0, 0.5 * 2 ** attempt) * random.random()
        print(f"retry {attempt}: status={r.status_code} delay={delay:.2f}s")
        time.sleep(delay)
```

Implementasi `getRetryDelay()` (TypeScript) yang dipakai produksi:

```
function getRetryDelay(
  response: Response,
  attempt: number,
  maxDelayMs = 60_000
): number {
  // Prefer upstream hints
  const retryAfter = response.headers.get("Retry-After");
  if (retryAfter) {
    const seconds = Number(retryAfter);
    if (Number.isFinite(seconds) && seconds >= 0) {
      return seconds * 1000;
    }
    // HTTP-date format
    const date = new Date(retryAfter).getTime();
    if (Number.isFinite(date)) {
      return Math.max(0, date - Date.now());
    }
  }

  // GitHub documents x-ratelimit-reset as Unix epoch seconds.
  const resetHeader = response.headers.get("x-ratelimit-reset");
  const githubReset = resetHeader === null || resetHeader.trim() === "" ? NaN : Number(resetHeader);
  if (Number.isFinite(githubReset)) {
    return Math.max(0, githubReset * 1000 - Date.now());
  }

  // Fallback: capped exponential backoff with full jitter.
  const cap = Math.min(1000 * 2 ** attempt, maxDelayMs);
  return Math.floor(Math.random() * cap);
}
```

Token bucket sisi klien (antrean + refill):

```
class TokenBucket {
  private tokens: number;
  private lastRefill: number;
  private queue: Promise<void> = Promise.resolve();

  constructor(
    private maxTokens: number,
    private refillRate: number // tokens per second
  ) {
    this.tokens = maxTokens;
    this.lastRefill = Date.now();
  }

  async acquire(): Promise<void> {
    const ticket = this.queue.then(() => this.acquireOnce());
    this.queue = ticket.catch(() => undefined);
    return ticket;
  }

  private async acquireOnce(): Promise<void> {
    this.refill();
    if (this.tokens < 1) {
      const waitMs = ((1 - this.tokens) / this.refillRate) * 1000;
      await new Promise(resolve => setTimeout(resolve, waitMs));
      this.refill();
    }
    this.tokens -= 1;
  }

  private refill(): void {
    const now = Date.now();
    const elapsed = (now - this.lastRefill) / 1000;
    this.tokens = Math.min(this.maxTokens, this.tokens + elapsed * this.refillRate);
    this.lastRefill = now;
  }
}

// Usage: limit to 60 requests/minute
const limiter = new TokenBucket(60, 1);

async function rateLimitedFetch(url: string, options: RequestInit) {
  await limiter.acquire();
  return fetchWithRetry(url, options);
}
```

Pemakaian:

```
const response = await fetchWithRetry(
  "https://api.github.com/repos/OWNER/REPO",
  {
    method: "GET",
    headers: {
      "Accept": "application/vnd.github+json",
      "Authorization": `Bearer ${githubToken}`,
    },
  },
  3
);
```

Aturan kerja yang sudah terbukti:

- ✅ Always respect `Retry-After` headers — they come from the provider who knows their limits
- ✅ Add jitter to backoff to prevent thundering herd when multiple clients retry simultaneously
- ✅ Log every retry with status code, delay, and attempt number for debugging
- ✅ Use a client-side rate limiter proactively rather than only reacting to 429s
- ✅ Retry state-changing requests only with a provider-documented idempotency mechanism and a stable key

## Jebakan

- **GEJALA**: retry agresif saat outage memperparah beban. **OBAT**: cap percobaan + jitter + total timeout.
- **GEJALA**: semua instance retry bersamaan (thundering herd). **OBAT**: full jitter, bukan fixed delay.
- **GEJALA**: `Retry-After` berisi HTTP-date (`Wed, 21 Oct 2026 07:28:00 GMT`) karena diparse `Number()`. **OBAT**: cek `Number.isFinite` dulu, lalu `new Date(v).getTime() - Date.now()`.
- **GEJALA**: limiter tidak menghitung request yang sedang in-flight. **OBAT**: reserve token sebelum `fetch`, kembalikan bila gagal.
- **GEJALA**: `X-RateLimit-Reset` GitHub (epoch detik) dianggap milidetik. **OBAT**: kalikan 1000.
- Token bucket is approximate for distributed systems — use Redis-backed rate limiting for multi-instance deployments (for example the `upstash-ratelimit` skill, or any shared-store limiter).
- Some APIs use non-standard rate limit headers; check provider documentation.
- The elapsed-time cap shown here bounds retry waits, not a single hung network call; combine it with an `AbortSignal` or client timeout.
- ❌ Don't retry 4xx client errors (except 408 and 429) — fix the request instead
- ❌ Don't use fixed delays — exponential backoff distributes load more evenly
- ❌ Don't retry without a cap — unbounded retries can amplify outages
- ❌ Don't ignore per-endpoint limits — some APIs have different quotas per route

## Guardrail

- Jangan pernah me-retry request mutasi tanpa idempotency key; duplikat transaksi lebih buruk daripada 429.
- Batas keras: maksimum percobaan dan total timeout wajib ada; tanpa itu loop bisa menggantung.
- Jangan menelan error terakhir secara diam-diam — kembalikan status dan body ke pemanggil.
- Jangan memakai ulang `Retry-After` dari satu endpoint untuk endpoint lain.

## Kriteria selesai

- [ ] Respons 429/408/5xx ditangani dengan header bila ada; 4xx lain langsung gagal.
- [ ] Backoff punya cap, jitter, batas percobaan, dan log per retry.
- [ ] Request mutasi memakai idempotency key stabil.
- [ ] Uji dengan server 429 palsu menunjukkan delay dan jumlah percobaan sesuai harapan (`--help` / test lokal).

## Sumber

- https://datatracker.ietf.org/doc/html/rfc9110#name-429-too-many-requests
- https://datatracker.ietf.org/doc/html/draft-ietf-httpapi-ratelimit-headers
- https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
- https://platform.openai.com/docs/guides/rate-limits
