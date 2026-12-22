# Peta endpoint (lengkap, per grup)

Prefix semua path: `https://api.venice.ai/api/v1`. Auth kolom: `B`=Bearer, `X`=SIWX, `A`=ADMIN, `-`=tanpa auth.
Kode status umum: `400` validasi, `401` auth, `402` saldo/limit atau tantangan x402, `403` modelPrivacy/IP/region, `404` model/slug, `413` payload, `415` body kosong multi-edit, `422` kebijakan konten, `429` limit, `500/502/503/504` upstream.

## Katalog & model — B/- , gratis

| Method | Path | Catatan |
|---|---|---|
| GET | `/models` | `?type=text|image|video|music|tts|inpaint|embedding|decision|all`. Tanpa `type` = text. Tiap entri `model_spec` (capabilities, constraints, pricing, privacy, regionRestrictions, offline, deprecation) |
| GET | `/models/traits` | `?type=`; kunci `default`, `default_reasoning`, `most_intelligent`, `highest_quality`, …; hanya ada selama ada pemegang |
| GET | `/models/compatibility_mapping` | `?type=`; alias OpenAI/Anthropic lama → id Venice |
| GET | `/image/styles` | daftar `style_preset` (case-sensitive) |

Harga model ada di `model_spec.pricing` (selalu absen untuk video → `/video/quote`; musik/voice-changer → `/audio/quote`, `/audio/voice-changer/quote`).

## Teks — B/X , per token

| Method | Path | Catatan |
|---|---|---|
| POST | `/chat/completions` | SSE (`stream`), tools, `response_format`, multimodal, `venice_parameters` |
| POST | `/responses` | Alpha, `output[]` bertipe, SSE bertipe, stateless (`previous_response_id` diabaikan), `character_slug` tak dikenal tidak `404` |
| POST | `/decisions`, `/systemone` | Beta; `state` + `questions` bertipe (`noul`, `choice`, `score`); model tunggal `jev-latest`; `PRIVATE_TEXT`/`PRIVATE_ONLY` → `403`; 100 RPM |
| POST | `/embeddings` | string / array string; array token ditolak `400`; batas 2048 item |
| POST | `/tee/*` | 10/min per IP |

## Gambar — B/X , per gambar

| Method | Path | Catatan |
|---|---|---|
| POST | `/image/generate` | skema ketat; `variants` 1–4 hanya bila `return_binary:false`; `seed` hanya untuk gambar pertama |
| POST | `/images/generations` | kompat OpenAI; `response_format:"url"` = data URL |
| POST | `/image/edit` | satu gambar + prompt; field `model` (bukan `modelId`) |
| POST | `/image/multi-edit` | hanya `modelId`; banyak part `images`, base dulu; `quality` ada di sini |
| POST | `/image/upscale` | base64 **mentah** (strip prefix data URI), `scale` 2–4, ≤16 MP |
| POST | `/image/background-remove` | PNG transparan, `bria-bg-remover`; tepat satu dari `image`/`image_url` |

## Video — B/X , async

| Method | Path | Catatan |
|---|---|---|
| POST | `/video/quote` | harga USD, tanpa tagihan/job |
| POST | `/video/queue` | validasi + tagih + antre → `queue_id` |
| POST | `/video/retrieve` | status JSON / byte `video/mp4`; `delete_media_on_completion` |
| POST | `/video/complete` | pembersihan; saat ini menolak id dari `/video/queue` |
| POST | `/video/transcriptions` | **410** → pakai chat `video_url` |

Poll 5–15 s; 429/502/503 transien, kegagalan job diputar ulang (mis. 422 + `credits_refunded`). Status 120/min.

## Audio — B/X

| Method | Path | Catatan |
|---|---|---|
| POST | `/audio/speech` | sinkron, per karakter, `input` ≤4096, `streaming` Venice-only |
| POST | `/audio/voices` | multipart sampel ≤25 MB → handle `vv_…`; tak ada GET |
| POST | `/audio/quote` | tanpa auth; harga USD |
| POST | `/audio/queue` | tagih + antre; 40/min; model voice-changer ditolak ke `/audio/voice-changer/*` |
| POST | `/audio/retrieve` | JSON status / byte audio |
| POST | `/audio/complete` | hapus media |
| POST | `/audio/voice-changer/queue` | multipart `file`/`audio_url`; tagih per menit sumber; `422` bila > batas durasi |
| POST | `/audio/voice-changer/retrieve` | byte audio; `504` bila provider tak menerima |
| POST | `/audio/transcriptions` | multipart `file`, `timestamps`, `response_format=json` |
| POST | `/audio/voice-changer/quote` | harga per tier menit |

## Augment — B/X , 60/min

| Method | Path | Catatan |
|---|---|---|
| POST | `/augment/search` | `query` ≤400, `limit` ≤20, provider `brave`(≤10)/`google`(≤5)/`exa`(≤limit) |
| POST | `/augment/scrape` | URL → markdown; X/Reddit/URL privat ditolak |
| POST | `/augment/text-parser` | PDF/DOCX/XLSX/dll → teks; file ≤25 MB |

## Karakter — B saja

| Method | Path | Catatan |
|---|---|---|
| GET | `/characters` | `search` ≤200, `sortBy`, `isAdult` (eksklusif), `isWebEnabled` |
| GET | `/characters/{slug}` | slug = id publik `venice.ai/c/<slug>`; UUID juga resolve |
| GET | `/characters/{slug}/reviews` | `page`, `pageSize` ≤100 |

## Kunci & billing — A

| Method | Path | Catatan |
|---|---|---|
| GET/POST | `/api_keys` | daftar / buat (`apiKeyType` wajib, `description` ≤64) |
| GET/PATCH/DELETE | `/api_keys/{id}`, `DELETE /api_keys?id=` | detail / ubah / cabut (langsung berlaku) |
| GET | `/api_keys/rate_limits` | `accessPermitted`, `balances`; boleh `INFERENCE` |
| GET | `/api_keys/rate_limits/log` | 50 pelanggaran terakhir |
| GET | `/billing/balance`, `/billing/usage-history`, `/billing/usage-analytics` | ADMIN; history `Accept: text/csv` + `cursor`; analytics cache 10 menit |
| GET | `/billing/usage` | **410** |

## x402 & RPC — X / B

| Method | Path | Catatan |
|---|---|---|
| POST | `/x402/top-up` | discovery (tanpa auth) → `402 PAYMENT-REQUIRED`; settlement dengan `PAYMENT-SIGNATURE`; $5–$10.000; 10/min per IP |
| GET | `/x402/balance/{wallet}` | signer harus = wallet; 30/min |
| GET | `/x402/transactions/{wallet}` | `TOP_UP`/`CHARGE`/`REFUND`; 20/min |
| POST | `/crypto/rpc/{network}` | allowlist metode; filter & subscribe tak didukung; 100/min; batch ≤100; `Idempotency-Key` untuk `eth_sendRawTransaction` |

## Kepala respons yang dipantau

`x-ratelimit-*` (model), `x-ratelimit-remaining`/`-resets` (anggaran error, ms), `X-RateLimit-*` (hanya 429 RPC, detik), `x-venice-balance-usd`/`-diem`, `x-venice-is-content-violation`, `x-venice-is-blurred`, `x-venice-enhanced-prompt`, `x-venice-model-*`, `x-next-cursor`, `x-pagination-*`, `Deprecation`/`Link` (410), `Retry-After` (model overload), `X-Request-ID` (RPC).
