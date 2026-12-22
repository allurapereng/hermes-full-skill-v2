# Error & retry

## Bentuk body

Kebanyakan error `{ "error": "<pesan>" }`. Varian bertipe:

- Validasi skema `400`: `{error:"Invalid request parameters", details:{_errors:[], <field>:{_errors:[…]}}, issues:[…]}` — `details` pohon bersarang, kadang string biasa pada gambar/video.
- Context overflow chat: objek gaya OpenAI `{error:{message,type:"invalid_request_error",param:"messages",code:"context_length_exceeded"}}`.
- Penolakan provider: pesan provider + `request_id` (chat), atau `ContentViolationError`/`ProviderContentPolicyError` (`422`).
- `402` x402: `code:"PAYMENT_REQUIRED"`, `x402Version`, `suggestedTopUpUsd` + header `PAYMENT-REQUIRED`.
- `409`: `error.code:"needs_consent"` + `consent_flow` (video), atau `PAYMENT_IN_PROGRESS` (x402).

## Peta status

| Status | Arti | Aksi |
|---|---|---|
| 400 | input rusak, `model` hilang, opsi tak didukung, JSON invalid, `Content-Type` salah, `PAYMENT_HEADER_NOT_ACCEPTED` | perbaiki, **jangan** retry |
| 401 | kunci salah/kadaluwarsa, kunci non-ADMIN di rute admin, SIWX cacat (`X402_SIGN_IN_*`), model Pro-only | perbaiki kredensial/plan |
| 402 | tanpa kredensial (discovery), saldo kurang, limit kunci | x402: top-up lalu retry; kunci: isi saldo/naikkan limit |
| 403 | region, `modelPrivacy`, API dimatikan, signer ≠ wallet, IP di luar allowlist | jangan retry |
| 404 | model/slug tak dikenal, media kedaluwarsa | perbaiki id |
| 409 | butuh consent / top-up masih diproses | ikuti `consent_flow` / tunggu |
| 410 | endpoint pensiun (`/billing/usage`, `/video/transcriptions`) | migrasi |
| 413 | body >35 MB atau file >25 MB | perkecil |
| 415 | body multipart kosong / encoding tak didukung | perbaiki header |
| 422 | kebijakan konten / media tak terproses | ubah prompt/media; satu retry `suggested_prompt` |
| 429 | limit request/token, anggaran error, overload, konkurensi x402, limiter per rute | lihat header |
| 500/502/503/504 | gagal internal/upstream, model offline, timeout | backoff, ganti model bila 503 |

## Limit & header

Tiga keluarga, satuan beda — baca per nama persis:

| Header | Dari | Reset |
|---|---|---|
| `x-ratelimit-limit/remaining/reset-requests` (+`-tokens`) | limit model | milidetik |
| `x-ratelimit-remaining`, `x-ratelimit-resets` | anggaran error | milidetik |
| `X-RateLimit-Limit/Remaining/Reset` | hanya 429 `/crypto/rpc` | detik |

Limiter per rute memberi `429` tanpa header: `/x402/top-up` 10/min, `/x402/balance` 30/min, `/x402/transactions` 20/min, `/tee/*` 10/min, endpoint pensiun 60/min. Overload model: `429` + `Retry-After` (default 30) — hormati.

Anggaran error: 50 `4xx` non-429 per 30 s (5xx tak dihitung) → bucket `FAILED_REQUESTS`; 200 permintaan fitur tak didukung per 30 s di chat/responses → `UNSUPPORTED_FEATURE_REQUESTS`. Bucket per kunci (atau IP untuk x402), per `model`, per `user`; habis = semua request `429` sampai reset. Karena itu retry buta pada `400/401/402` mengunci diri.

## Strategi

- **Jangan retry**: 400, 401, 403, 404, 410, 413, 415.
- **Retry dengan modifikasi**: `402 PAYMENT_REQUIRED` (top-up dalam cap, cek saldo dulu), `402` tanpa kredensial (tambah Bearer/SIWX; rute kunci hanya Bearer), `402` kunci (naikkan saldo), `422 suggested_prompt` (sekali).
- **Backoff**: `429` tunggu `Retry-After`/header reset + jitter; 5xx eksponensial 0,5→8 s, cap 30 s, maks 3–5.
- Antrean async sudah ditagih saat `queue`: bila respons hilang, poll `retrieve`, jangan queue ulang. `Idempotency-Key` hanya di `/crypto/rpc`.
- Retry wallet butuh header SIWX **baru** (nonce sekali pakai).

## Stream

Kegagalan setelah header tetap `200`; error datang in-band lalu `[DONE]`:

```
data: {"error":{"message":"…","type":"server_error","code":"model_overloaded","param":null,"retry_after":30}}
data: [DONE]
```

`type:"server_error"`/`code:model_overloaded` (atau `api_error`/`upstream_error`, `e2ee_attestation_stale`). Anggap terminal.

## Korelasi

Sertakan `request_id` (chat) atau `X-Request-ID` (RPC) + `x-venice-version` di tiket; simpan correlation id sendiri untuk rute lain.
