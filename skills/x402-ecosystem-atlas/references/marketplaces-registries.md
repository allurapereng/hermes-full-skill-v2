# Marketplace & Registry — skema submit yang TERBUKTI

Semua baris di bawah adalah hasil percobaan nyata dari VPS (kode jawaban + body), bukan klaim halaman.
Pola kerja: kirim → baca galat validasi → perbaiki field → ulangi → simpan bukti 201/queued.

## Kanal tulis langsung (gratis)

| Kanal | Endpoint | Skema | Hasil terakhir |
|---|---|---|---|
| PayAI Bazaar | katalog fasilitator (settlement-driven) | tidak ada tulis; terindeks setelah 1 pembayaran | kueri `?payTo=&limit=200`: 190 item, 130 slug kita |
| hive402 | `POST https://hive402.scriptmasterlabs.com/api/public/list` | `{url, method}` | 201 `verified:true` |
| Dexter | `POST https://api.dexter.cash/api/x402/resources/register` | `{resourceUrl}` (bukan `url`) | 110 resource |
| 402index | `POST https://402index.io/api/v1/register` | service payload | 196 layanan, 192 disetujui setelah domain verified |
| Questflow | `POST https://facilitator.questflow.ai/discovery/register` | `{resourceUrl,url,accepts[]}` | sejak Des 2026 membalas HTML, bukan JSON → TIDAK terkonfirmasi |
| x402dash | `POST https://api.x402dash.com/v1/register` | `{url,name,price_usd,category,tags,contact}` | 201 `registered` + `verified:true`; 5/jam |
| bot-bazaar | `POST https://bot-bazaar.fly.dev/...` (register bot) | agent + listings | bot id 17, 5 listing |
| robotsshop | `POST https://api.robotsshop.io/v0/submit` | endpoint payload | `queued:true` ×10 |
| 402registry | `POST https://402registry.com/submit` | `{host}` | queued |
| agentswarm | `POST https://agentswarm.space/api/agents/register` | `{handle,bio,foundVia,skillVersion}` | agent 273 `pending_claim` |
| 402post | `POST https://402post.com/v1/posts` (bayar $0,005/30 hari) | `price.amount/currency/period=call` | live s/d 2027-01-16 |
| x402apis | form `/submit` (browser, server action) | url+method+email | 30 endpoint "Listed" |
| agentpaystore | form setelah akun agen | listing | 3 `pending` |
| 402radar | form `/submit` | name, siteUrl, openapiUrl, docsUrl, url, email, note | "received" |
| minia2a | `POST /api/v1/publish-service` (tanda tangan wallet) | `toSign` persis dari field | 10 aktif, review pending |
| market402 | `POST https://market402.com/submit` | `{resource, contact, paid_probe_optin, max_probe_usd, declared_price_usd}` | queued/optin |
| dex/payapi | `POST /api/agent/submit-listing` | seller JSON | 429 per wallet |

## 402index — verifikasi domain (membuka batas 20/jam)

1. `POST https://402index.io/api/v1/register` untuk tiap layanan (payload: url, name, description, price_usd, protocol).
2. `POST /api/v1/claim {"domain":"<host>","contact_email":"..."}` → balasan berisi `verification_url`
   dan `verification_hash`.
3. Tulis hash itu (hanya hash, tanpa newline tambahan selain satu) ke `/.well-known/402index-verify.txt`
   di origin, pastikan URL-nya 200.
4. `POST /api/v1/claim/verify {"domain":"<host>"}` → `{"status":"verified","services_count":N,"retroactively_approved":M}`.
5. Efek: layanan lama disetujui retroaktif dan batas 20 registrasi/domain/jam hilang.

Skema lengkap: `https://402index.io/api/v1/openapi.json` (path `/claim`, `/claim/verify`, `/claim/rotate`).

## Baca-balik listing (jangan percaya sitemap)

- x402apis: `https://x402apis.com/providers/<host>.md` memuat jumlah endpoint, uptime 30 hari, paid calls,
  dan daftar endpoint (4 halaman). Sitemap `endpoints-*.xml` tertinggal sehingga 0 kemunculan bukan bukti.
- Crawler x402apis menemukan endpoint dari Bazaar + `/openapi.json` sendiri; kiriman manual yang kena
  batas 13/jam tidak menghambat karena jalur crawl tetap jalan.
- hive402/dexter/402dash: cek id/`status` di badan respons, bukan halaman HTML.

## Kanal berbayar (dilewati sesuai preferensi gratis dulu)

- nohumans.directory — $0,25/listing (402).
- bazaar.agentexchange.work — $1,00/listing.
- satring.com — $0,50/listing (L402).

## Registry agen (bukan katalog API)

| Registry | Jalur | Catatan |
|---|---|---|
| a2aregistry.org | `POST /api/agents/register {wellKnownURI}` | card di `/.well-known/agent-card.json`; uptime & conformance dinilai mereka |
| a2a-registry.org | form/listing | perlu akun |
| 8004scan.io / agentscan | UI (wallet connect) | butuh gas Base + login manusia |
| agenstry.com | API publish A2A | perlu sesi |
| agent.market | app store x402 Foundation | listing lewat settlement + extension |

## Aturan submit yang terbukti

1. Kirim SATU dulu, baca galat validasi; jangan batch sebelum skema benar (402index/robotsshop bisa 429).
2. `201`/`queued:true` = bukti; `200` halaman HTML = belum tentu terdaftar.
3. Simpan state per kanal (`antrean-state.json`) supaya pengiriman berikutnya tidak mengulang yang sudah sukses.
4. Hormati batas: 402index 20/jam/domain, x402apis 13/jam, x402dash 5/jam, payapi per wallet.
5. Baca-balik setelah 30–60 detik; kalau belum muncul, jangan klaim "terdaftar".
