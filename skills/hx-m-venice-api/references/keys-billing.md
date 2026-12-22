# Kunci API & billing

## Tipe kunci

| Tipe | Boleh memanggil |
|---|---|
| `INFERENCE` | semua rute inferensi & utilitas: `/chat/completions`, `/responses`, `/decisions`, `/systemone`, `/image/*`, `/images/generations`, `/audio/*`, `/video/*`, `/embeddings`, `/augment/*`, `/crypto/rpc/*`, `/characters*`, `/models*`, `GET /api_keys/rate_limits` |
| `ADMIN` | semua di atas + `GET/POST/PATCH/DELETE /api_keys`, `GET /api_keys/{id}`, `/api_keys/rate_limits/log`, seluruh `/billing/*` |

Rute admin dengan kunci `INFERENCE` → `401 "Admin API key required"`. Aplikasi daun pakai `INFERENCE` per-app/per-user dengan `consumptionLimits`.

Field kunci: `apiKeyType`, `description` (≤64), `expiresAt`, `consumptionLimits` (`usd`/`diem` per `limitPeriod`), `modelPrivacy` (`ALL`/`PRIVATE_TEXT`/`PRIVATE_ONLY`), `ipAllowlist` (IPv4/IPv6/CIDR; kosong = semua IP). Maks 500 kunci aktif.

## Siklus kunci

```bash
# buat
curl -sS -X POST https://api.venice.ai/api/v1/api_keys -H "Authorization: Bearer $ADMIN" \
 -H 'Content-Type: application/json' \
 -d '{"apiKeyType":"INFERENCE","description":"app-x","consumptionLimits":{"usd":5,"limitPeriod":"MONTH"}}'
# detail / ubah / cabut
curl -sS .../api_keys/<uuid> -H "Authorization: Bearer $ADMIN"
curl -sS -X PATCH .../api_keys/<uuid> -H "Authorization: Bearer $ADMIN" -H 'Content-Type: application/json' -d '{"description":"baru"}'
curl -sS -X DELETE ".../api_keys?id=<uuid>" -H "Authorization: Bearer $ADMIN"   # {"success":true}, langsung berlaku
```

`DELETE` menerima id di query atau body. Id tak dikenal → `400 "API key could not be found"`. `PATCH` dengan id body, `POST` mengembalikan `{data:{key, apiKey}}` (kunci penuh hanya sekali).

Wallet tanpa UI: `GET /api_keys/generate_web3_key` → token, wallet (harus stake VVV) menandatangani, `POST /api_keys/generate_web3_key` → kunci. Butuh verifikasi web3 dua langkah.

## Limit

`GET /api_keys/rate_limits` → `accessPermitted`, `balances`, `trailingSevenDays`; gerbang nyata sebelum inferensi (lebih baik dari `billing/balance` yang mengabaikan limit per kunci).

`GET /api_keys/rate_limits/log` (ADMIN) → 50 pelanggaran terakhir, `rateLimitType`: `RPM`/`TPM`/`RPD`, `FAILED_REQUESTS` (>50 4xx non-429 / 30 s), `UNSUPPORTED_FEATURE_REQUESTS` (>200 / 30 s). `modelId` bisa `endpoint:api/v1/...`.

## Billing

Urutan mata uang per request: **DIEM** (stake, reset per epoch UTC) → `EARNED_CREDITS` → `BUNDLED_CREDITS` → `USD`. `VCU` = nama lama DIEM, tak diterima filter `currency`. Limit USD per kunci menutup USD+bundled+earned; limit DIEM menutup DIEM.

`GET /billing/balance`: `canConsume` (≥$0.10), `consumptionCurrency`, `balances{diem,usd,bundledCredits,earnedCredits}`, `diemEpochAllocation`. `canConsume` mengabaikan limit kunci/tier → pakai `accessPermitted`.

```bash
curl -D h.txt ".../billing/usage-history?startTimestamp=2026-04-01T00:00:00Z&endTimestamp=2026-05-01T00:00:00Z&pageSize=1000" \
 -H "Authorization: Bearer $ADMIN" -H 'Accept: text/csv' -o apr.csv
# lanjut dengan ?cursor=<x-next-cursor> sampai header hilang
curl ".../billing/usage-analytics?lookback=30d" -H "Authorization: Bearer $ADMIN"
```

- `usage-history`: `pageSize` 10–1000, cursor tanpa filter lain, timestamp ISO ber-`Z`.
- `usage-analytics`: `lookback`/`startDate`/`endDate` format `YYYY-MM-DD`, rentang ≤90 hari, cache 10 menit, `504` bila timeout.
- `/billing/usage` = **410** (sunset 2026-09-16).
- Satu request bisa jadi beberapa baris ledger (SKU token input/output); jumlahkan `amount`, dedupe `requestId` untuk token.
- `byModelDaily.date` = epoch ms; `byDate.date` = string. Pemakaian dari web app ber-`apiKeyId: null`.
- Saldo x402 bukan di sini → `GET /x402/balance/{wallet}`.

## Jebakan

- Semua rute billing butuh ADMIN (termasuk `usage-analytics` sejak 2026-07-21).
- Kunci `PRIVATE_ONLY` menolak model `anonymized` (`403`), juga di katalog.
- IP di luar `ipAllowlist` → `403` walau kunci valid.
- Klaim "saldo cukup" dari `canConsume` bisa bohong; gerbang di `accessPermitted`.
