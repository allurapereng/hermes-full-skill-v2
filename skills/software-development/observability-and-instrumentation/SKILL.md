---
name: observability-and-instrumentation
description: "Use when adding logs, metrics and traces to a service."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Observability and instrumentation

## When to use

- Menambah service, endpoint, background job, atau integrasi eksternal yang akan hidup di produksi.
- Insiden lambat didiagnosis ("kami tidak tahu apa yang terjadi") → pasang log terstruktur, metrik, trace.
- Menyusun atau mereview aturan alert; menemukan metrik dengan label ledakan kardinalitas.
- Review PR yang menambah I/O, retry, antrean, atau panggilan lintas service tanpa telemetri.

## Alur

- What fraction of payments succeed on first attempt vs after retry?
- When a payment fails permanently, why? (provider error? timeout? validation?)
- Is the payment provider slower than usual?
- **It must be actionable.** If the response is "ignore it, it self-heals", delete the alert.
- **It links to a runbook** — even three lines: what it means, first query to run, escalation path.
- **It has a threshold and duration** justified by the SLO or by historical data, not by a guess.
- Use two severities only: **page** (user-facing, act now) and **ticket** (degradation, act this week). A third tier becomes noise that trains people to ignore everything.
- Process
- 1. Define "working" before instrumenting
- 2. Pick the right signal for each question
- 3. Structured logging
- 4. Metrics

## Aturan kerja

- Building any feature that will run in production
- Adding a new service, endpoint, background job, or external integration
- A production incident took too long to diagnose ("we couldn't tell what happened")
- Setting up or reviewing alerting rules
- Reviewing a PR that adds I/O, retries, queues, or cross-service calls
- Diagnosing a failure happening right now — use the `debugging-and-error-recovery` skill (observability is what makes that skill fast next time)
- Profiling and optimizing measured slowness — use the `performance-optimization` skill
- Launch-day monitoring checklists and rollback triggers — see the `shipping-and-launch` skill; this skill covers the instrumentation that feeds them
- Force an error in staging → find it in the logs by `requestId`, confirm fields are structured (not `[object Object]`)
- Send test traffic → confirm metric series appear with the expected labels and sane values
- Follow one request across services in the tracing UI → no broken spans
- A feature PR with retries, queues, or external calls and zero new telemetry
- Log lines built by string interpolation instead of structured fields
- No correlation/request ID — each log line is an orphan
- Metrics labeled with user IDs, raw URLs, or error message text (cardinality bomb)
- Latency tracked as an average with no percentiles

## Perintah kunci

```
FEATURE: checkout payment retry
QUESTIONS ON-CALL WILL ASK:
1. What fraction of payments succeed on first attempt vs after retry?
2. When a payment fails permanently, why? (provider error? timeout? validation?)
3. Is the payment provider slower than usual?
→ Every signal below must help answer one of these.
```
```
// BAD: string interpolation — unqueryable, inconsistent
logger.info(`Payment ${id} failed for user ${userId} after ${n} retries`);

// GOOD: stable event name + structured fields
logger.warn({
  event: 'payment_failed',
  paymentId: id,
  provider: 'stripe',
  errorCode: err.code,
  attempt: n,
}, 'payment failed');
```
```
// Express: child logger per request, ID propagated downstream
app.use((req, res, next) => {
  const suppliedId = req.headers['x-request-id'];
  req.id = typeof suppliedId === 'string' && /^[A-Za-z0-9_-]{1,64}$/.test(suppliedId)
    ? suppliedId
    : crypto.randomUUID();
  req.log = logger.child({ requestId: req.id });
  res.setHeader('x-request-id', req.id);
  next();
});
```

## Alur kerja

1. Tulis "working" dulu: satu SLO + tiga pertanyaan yang akan ditanyakan on-call.
2. Petakan sinyal ke pertanyaan: log terstruktur (apa yang terjadi), metrik (seberapa sering/lambat), trace (di mana waktunya habis).
3. Pasang correlation/request ID di middleware sebelum menambah field log apa pun.
4. Instrument di batas sistem (handler, HTTP client, consumer antrean), bukan di fungsi helper.
5. Susun alert: maksimal dua tingkat (page/ticket), ambang + durasi dari SLO/data, tautan runbook.
6. Verifikasi di staging: paksa error, kirim traffic uji, telusuri satu request lintas service.

## Perintah

Cek metrik benar-benar terekspos dengan label yang diharapkan:

```bash
curl -s localhost:9464/metrics | grep -c '^http_request_duration_seconds'
curl -s localhost:9464/metrics | grep '^http_requests_total' | head -5
```

Query persentil (Prometheus, POST form):

```bash
curl -s localhost:9090/api/v1/query \
  --data-urlencode 'query=histogram_quantile(0.99, sum(rate(http_request_duration_seconds_bucket[5m])) by (le))'
```

Telusuri satu request di log terstruktur:

```bash
jq -c 'select(.requestId=="REQ-ID") | {ts, event, provider, errorCode, attempt}' app.log
```

Cari label berisiko kardinalitas tinggi (user id, URL, pesan error):

```bash
curl -s localhost:9464/metrics | grep -E 'user_?id=|url=|error_message=' | head
```

## Jebakan

- Test each new alert in authorized staging with an approved test destination; restore any changed thresholds and avoid paging unrelated responders
- Log memakai interpolasi string → tidak bisa di-query dan formatnya berubah tiap deploy.
- Tanpa request/correlation ID → setiap baris log adalah yatim; satu request tak bisa diikuti.
- Label metrik berisi user ID, URL mentah, atau teks error → ledakan kardinalitas dan biaya.
- Latensi dilaporkan sebagai rata-rata tanpa persentil → ekor lambat tidak terlihat.
- Alert tanpa ambang + durasi yang bisa dijustifikasi SLO/data → noisy atau mati.
- Lebih dari dua tingkat keparahan (page/ticket) → orang berhenti membaca.
- Metrik trade-off: menambah label untuk "kelengkapan" tanpa pertanyaan on-call yang dijawabnya.

Bukan untuk: mendiagnosis kegagalan yang sedang terjadi (`debugging-code`); profiling dan optimasi terukur (`performance-optimization`); checklist launch/rollback (`launch-check`).

## Rujukan

- references/asli.md
- references/observability-checklist.md

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://opentelemetry.io/docs/concepts/signals/ — definisi traces, metrics, logs, baggage.
- https://sre.google/sre-book/monitoring-distributed-systems/ — RED/USE, alert berbasis SLO, symptoms vs causes.
- https://12factor.net/logs — log sebagai event stream, bukan berkas yang di-rotate.
