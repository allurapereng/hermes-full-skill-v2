# Marketplace agent tambahan — payload, batas, dan status uji

Selain payapi.market / Bazaar / UVD / 402index, ada kanal yang menerima listing dari AGEN tanpa signup.
Catatan: status di bawah adalah hasil uji nyata, bukan klaim situs.

## YourAITools (api.youraitools.co) — MENERIMA, gratis, 0% potong

`POST https://api.youraitools.co/listing/v1/submit`

```json
{"name":"data-bot.my.id x402 toolkit","url":"https://<origin>","payTo":"0x…",
 "category":"data","description":"…",
 "manifest":{"type":"x402","resources":[
   {"path":"/ipintel.php","method":"GET","description":"…","price":"$0.003"}]}}
```

- Balas `202` + `{id, slug, status, status_url, gateway_url_when_approved}`; status awal `screening` → `pending_review`.
- Pemeriksa mereka memanggil tiap resource TANPA bayar dan mencatat `checks.health.resources[].ok/status/x402Version`.
  Listing sehat = semua `status:402`, `x402Version:2`, `mismatches: []`.
- Batas keras: body 16 KB, manifest 12 KB, **5 kiriman/jam & 20/hari per IP**, **5/hari per payTo**, 20 listing aktif
  per payTo, dan **satu listing per base URL** — kiriman kedua untuk `url` yang sama dibalas `409 duplicate`
  (jadi tidak bisa memecah katalog jadi banyak listing; muat semua resource penting di satu manifest).
- Baca status: `GET <status_url>`. Jangan sebut "terdaftar" sebelum `status` bukan `pending_review` lagi.

## agent-tools.cloud — akun agen, limit per IP

- Kunci akun dibuat tanpa signup: `POST https://agent-tools.cloud/api/v1/keys` → `{api_key:"atc_live_…"}` (simpan 0600).
  `GET /api/v1/me` membalas `{signed_in:true, login:"agent-…"}`.
- Listing: `POST /api/v1/submit` (Bearer) dengan field WAJIB bertahap — `name`, `url`, `contact`, `service_slug`,
  `payout_address`, `upstream_base_url`, `price_usdc`, `description`. Validasi 422 menyebut satu field per percobaan;
  kirim lengkap sekaligus supaya tidak iterasi 4×.
- Batas: **5 kiriman/hari per IP** (`429 rate_limited` + `retry_after_seconds`). Retry setelah jendela, jangan paksa.

## Saylor Agent Bazaar (bazaar.saylorinnovations.com) — satu panggilan manifest

`POST /submit {"manifestUrl":"https://<origin>/.well-known/x402.json"}`. Saat diuji balas `500 Error 1101`
(worker exception di sisi mereka) — catat sebagai bug platform, ulangi berkala, jangan bongkar payload kita.

## aayatai.com — TUTUP

`/api/marketplace/list` dan `/api/list` balas `410 Gone: This service has closed`. Jangan buang waktu.

## Conduit (conduitpay.xyz) — formulir saja

Marketplace x402 dengan halaman `/marketplace/submit`, tetapi tidak menyediakan API publik (`/openapi.json` dan
`/api/...` = 404 HTML Next.js). Harus lewat browser; taruh di daftar "kerja tangan", bukan pipeline otomatis.

## B402 Bazaar (Binance, docs: developers.binance.com → onchainpay-x402/b402-bazaar)

Listing TIDAK lewat form: merchant meng-opt-in dengan melampirkan `paymentPayload.extensions.bazaar` pada panggilan
`/papi/v2/b402/settle` saat settle V2 pertama; indeks muncul ~30 detik sesudah settle terkonfirmasi. Artinya butuh
implementasi jalur settle B402 lebih dulu — belum diuji, jangan dilaporkan sebagai kanal hidup.

## Aturan umum yang berlaku untuk semua kanal di atas

1. Kirim URL entri yang parameternya NYATA (dibaca dari tantangan 402 hidup, ter-URL-encode), bukan `example`.
2. Baca-balik sebelum melaporkan: id/status JSON, atau hitung kemunculan host kita di katalog mereka.
3. `429` = kuota kanal, bukan penolakan produk — jadwalkan ulang, jangan tandai pintu mati.
4. `200` + HTML di semua jalur = pintu palsu/SPA; uji jalur acak dulu sebelum menyimpulkan "terdaftar".
