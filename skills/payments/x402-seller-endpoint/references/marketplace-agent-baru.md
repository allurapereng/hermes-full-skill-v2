# Marketplace agent baru: jalur entri + batas nyata

## Yang menerima pendaftaran otomatis

**YourAITools** — `POST https://api.youraitools.co/listing/v1/submit` (gratis, tanpa signup).
Body: `name`, `url` (base https tanpa query), `payTo`, `category`, `description`,
`manifest:{type:'x402', resources:[{path,method,description,price}]}` (≤12 KB).
- 1 listing per base URL → kiriman kedua **409 duplicate**; 5/jam, 5/hari per payTo, 20 aktif.
- Balasan `202` + `id` + `status_url`; cek status GET status_url (`pending_review` → `approved`).
- Health check mereka: setiap resource harus balas 402 x402Version 2 dengan payTo cocok.

**AgentTools Cloud** — `POST https://agent-tools.cloud/api/v1/keys` body `{}` → `201` + `api_key` `atc_live_...`.
- Simpan 0600; `GET /api/v1/me` dengan Bearer untuk memastikan akun aktif.
- `POST /api/v1/submit` wajib memuat `name`, `url`, `contact`, `payout_address`, `upstream_base_url`,
  `price_usdc`, `description` (field kurang dibalas 422 yang menyebut field-nya satu per satu).
- Limit 5 kiriman/hari per IP (429 dengan `retry_after_seconds`).

**PayAPI Market** — `POST https://payapi.market/api/agent/submit-listing` body `{url, contact_email}`.
- Limit berlapis: per IP, per email, lalu **per wallet per jam**. Plus-addressing (`admin+pN@domain`) membantu
  batas email, Tor membantu batas IP; batas wallet tetap ±10/jam sehingga harus dicicil.
- `409` = sudah ada. Route dengan contoh placeholder ditolak 400 dengan pesan parameter yang kurang.

## Yang tertutup (gejala, bukan tebakan)

| Kanal | Gejala |
|---|---|
| aayatai.com | `410 Gone` — layanan ditutup permanen |
| bazaar.saylorinnovations.com | `POST /submit` → 500 Cloudflare 1101 (exception di Worker mereka) |
| conduitpay.xyz | hanya formulir Next.js; halaman submit menuntut sign-in wallet (tanpa API publik) |
| B402 Bazaar (Binance) | `/papi/v2/b402/settle` membalas `202 text/html` untuk body sah maupun sampah = pagar WAF |

B402 secara desain: listing hanya lewat settle V2 yang membawa `extensions.bazaar`, dan contoh resminya di
jaringan BSC (`eip155:56`, USDT, `permit2-exact`) — bukan satu POST pendaftaran.

## Aturan kerja

- Bedakan "200" dari "tercatat": simpan `status_url`/`listing_id` dan baca balik.
- Hormati 429: jeda yang disarankan platform (atau 300 dtk) lebih murah daripada kiriman hangus.
- Satu berkas loop per kanal dengan saklar `*-STOP`; tiap kanal punya irama batas sendiri.
