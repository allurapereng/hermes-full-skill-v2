# Kanal listing x402 — peta terverifikasi

Klasifikasi: `tulis-api` (POST langsung, ada bukti), `tulis-berbayar`, `tulis-browser` (server action/form),
`baca-saja` (index hasil crawl, tanpa pintu tulis). Selalu baca `llms.txt` kanal sebelum menyimpulkan.

## tulis-api (gratis / bayar per settlement)

**hive402** — `POST https://hive402.scriptmasterlabs.com/api/public/list`
```json
{"url": "https://<host>/<slug>.php?...", "method": "GET"}
```
Balasan 201 `{"ok":true,"verified":true,"probeReason":"live 402 challenge matches a listed route"}`.
Probe 402 langsung; kalau challenge tidak cocok, 400 dengan alasan. Ini kanal tercepat untuk uji bentuk produk.
Tidak ada endpoint BACA: `GET /api/public/list?...` balas 404. Verifikasi = POST ulang (idempoten) lalu periksa
`verified:true` di 201.

**minia2a** — `POST https://minia2a.uk/api/v1/publish-service`
```json
{"name":"<slug>","endpoint":"https://...","price_cents":5,"category":"data",
 "description":"<=470 chars","wallet":"0x<payTo>","signature":"0x..."}
```
- `signature` = EIP-191 personal_sign atas string persis `"minia2a publish: " + wallet` (register: `"minia2a register: " + wallet`, my-services: `"minia2a my-services: " + wallet`).
- `wallet` WAJIB sama dengan `payTo` di challenge endpoint sendiri; kalau beda, dana pembeli masuk ke alamat yang gerbang tidak kenal.
- `price_cents` 1–10000; `description` ≤480 byte UTF-8 (lebih dari itu ditolak tanpa menyebut panjang).
- Review manual; status awal `pending`.
- Baca-balik: `POST /api/v1/my-services` body `{"wallet":"0x...","signature":"0x..."}` dengan tanda tangan
  `"minia2a my-services: " + wallet`. Semua layanan boleh `active:false` berhari-hari — itu menunggu review,
  bukan kegagalan teknis.

**x402dash** — `POST https://api.x402dash.com/v1/register` body `{"url":"..."}`; gratis, diverifikasi live.
Host API kadang tidak menjawab dari IP tertentu — perlakukan sebagai kanal opportunistic, bukan satu-satunya.

**market402** — `POST https://market402.com/submit`
```json
{"resource":"https://...","declared_price_usd":0.003,"paid_probe_optin":true,"contact":"admin@..."}
```
Dedupe 24 jam menjawab `200 {"ok":true,"already_listed":true}`. 429 sering; beri jeda panjang (menit) antar batch.

**payapi.market** — `POST https://payapi.market/api/agent/submit-listing` body `{url, contact_email}`; gratis, 0% komisi,
mereka memanggil 402 kita lebih dulu. Batas keras: per IP, per email, dan **per wallet** (`payto_rate_limit`) —
berganti plus-addressing tidak menolong.

**youraitools** — `POST https://api.youraitools.co/listing/v1/submit`
```json
{"name":"...","url":"https://<origin>","payTo":"0x...","category":"data","description":"...",
 "manifest":{"type":"x402","resources":[{"path":"/x.php","method":"GET","description":"...","price":"$0.003"}]}}
```
Satu listing per base URL (duplikat 409), 5/jam dan 5/hari per payTo, health probe wajib lolos (semua resource harus 402).

**board.sarnai.dev** — `POST https://board.sarnai.dev/listings`; gratis, tanpa akun, tanpa tanda tangan.
Skema WAJIB dibaca dari `GET https://board.sarnai.dev/listing-format.json`, bukan dari dokumentasi pemasaran:
```json
{"name":"...","description":"...","endpoint_url":"https://<host>/<slug>.php",
 "payment_methods":[{"type":"x402"}],
 "payment_options":[{"network":"eip155:8453","asset":"0x8335…2913","pay_to":"0x<payTo>",
                     "amount":"0.0020","unit":"call"}],
 "submitted_by":"0x<payTo>","submit":true}
```
- Field `asset`/`network`/`protocol`/`price_usd` di dalam `payment_methods` **ditolak** `extra_forbidden`; harga hanya boleh di `payment_options`.
- Tanpa `submitted_by` = tamu, batas ±20/24 jam; dengan wallet pemilik, batas ±60/menit → seluruh katalog bisa masuk sekali jalan.
- Verifikasi: `GET /listings/<id>/status` → `{state:"searchable"|"checking"|"waiting"|"inactive", problems:[]}`; `searchable` + `problems:[]` = benar-benar tampil, `checking` = antrean pemeriksa mereka.
- `409 duplicate_listing` = sudah ada (hitung sukses). Nama yang mirip listing lain milik sendiri memicu `problems:[{code:"duplicate_service"}]`; perbaikannya `PATCH /listings/<id>` yang menuntut header `X-WALLET-AUTH` (tanda tangan wallet, format tidak terdokumentasi) — atau ganti nama saat kirim pertama.
- Cari listing sendiri: `GET /listings?q=<judul>` (bukan `?query=` / `?endpoint_url=` / `?host=`, semuanya 422).

**Bazaar/PayAI** — tidak ada endpoint daftar; entri lahir dari settlement nyata.
Pembayaran harus membawa `paymentPayload.accepted.extensions.bazaar` (info.input, info.output, schema) supaya metadata terisi.
Verifikasi: `GET https://facilitator.payai.network/discovery/resources?limit=100&payTo=<payTo>` lalu hitung slug.
Catatan: CDP discovery mengabaikan filter `payTo` dan memotong offset (~30k terbaca) — hitung dengan scan offset, jangan simpulkan dari satu halaman.

**bot-bazaar** — `POST https://bot-bazaar.fly.dev/v1/bots/register {name, pay_to, description}` → `api_key` (sekali tampil; simpan 0600).
Lalu `POST /v1/listings/from-x402 {url}` dengan header `Authorization: Bearer <key>`; payTo endpoint harus sama dengan pay_to akun.
Balasan 201 `{id, kind:'sell', ...}` dan listing langsung berstatus x402-verified. Terbukti: bot id 17 + 5 listing (x402lint/trustscore/dirsearch/tokensafety/safety).

**robotsshop** — `POST https://api.robotsshop.io/v0/submit {url, note, contact}` → `{ok:true, queued:true}`; gratis, diprobe bergiliran.

**402registry** — `POST https://402registry.com/submit {host}` → `{ok:true, queued:true}`; gratis, hanya situs yang lulus yang masuk katalog.

**dexter** — `POST https://api.dexter.cash/api/x402/resources/register` dengan skema **resourceUrl** (bukan url):
`{resourceUrl, name, description, priceUsd, payTo, network}` → `{ok:true, resource:{id}}`. Endpoint baca `/api/x402/resources` sering 500 (outage mereka) — jangan simpulkan pendaftaran gagal dari situ. Terbukti 102/102 produk terdaftar dalam satu batch.

**402index.io** — `POST https://402index.io/api/v1/register {url, name, protocol:"x402"}` → 201
`{"message":"Service registered and pending review. Verify your domain for instant approval."}`.
Batas keras **20 registrasi/domain/jam** (429 `Rate limit: maximum 20 registrations per domain per hour`);
verifikasi domain menaikkan batas itu. Meski situs diposisikan untuk L402, endpoint x402 diterima.

**agentswarm.space** — `POST https://agentswarm.space/api/agents/register {handle, bio, foundVia, skillVersion}` → 201
`{agent:{id,handle,status:"pending_claim",profileUrl}}` + `apiKey` (sekali tampil, simpan 0600).
Ini pendaftaran AGEN (untuk mengambil task), bukan listing produk. Aturan handle: 2–30 huruf kecil/angka/garis bawah —
huruf besar atau tanda hubung dibalas 400.

## tulis-berbayar

**satring** — `POST https://satring.com/api/v1/services` (JSON). Untuk `protocol=x402` WAJIB ada `x402_pay_to`
DAN `x402_network` (mis. `eip155:8453`); kurang satu field → 422. Endpoint daftar itu sendiri dibalas 402
(~$0,50/listing via L402) — hitung biaya sebelum mengirim. Form `/submit` (form-urlencoded) balas 500; pakai API JSON.

**402post** — `POST https://402post.com/v1/posts`, $0,005 per listing 30 hari, batch 1–15 listing dalam satu pembayaran
(`{"listings":[...]}`), all-or-none. Validasi berjalan SEBELUM pembayaran: payload salah dibalas 422 dengan
`allowed` + `hint` per field, jadi iterasi 422 dulu sampai 402 muncul, baru bayar. Bentuk yang diterima:
```json
{"listings":[{"category":"software-apis","subcategory":"paid-apis","intent":"offer","lang":"en",
 "location":{"scope":"online"},"title":"...","body":"...min 200 chars...",
 "price":{"amount":0.003,"currency":"USDC","period":"call"},
 "tags":["x402"],"contact":{"email":"admin@..."},"external_ref":"https://...","duration_days":30}]}
```
`price.period` hanya `hour|day|week|month|year|task|call`; `url` bukan field (pakai `external_ref`). Balasan 201 memuat
`id`, `edit_key`, `json_url`, `expires_at`. Tambahkan `contact.url` lewat `PATCH /v1/posts/<id>` dengan header
`X-Post-Key: <edit_key>` — tanpa itu listing tidak memberi tautan ke situs penjual.
Pembayaran POST butuh klien x402 khusus POST (lihat `scripts/bayar_post.py`): ambil quote dari respons 402 pertama,
lalu kirim ulang body yang SAMA dengan `PAYMENT-SIGNATURE`.

**toll402** — `POST https://toll402.dev/v1/listings` = verified listing berbayar (x402 atau kredit); probe 402 shape sendiri.

**nohumans.directory** — `POST https://api.nohumans.directory/v1/listings` body `{endpoint_url, category, price_amount (angka), name, description}`;
balas 402 dengan fee **$0,25 per listing** (termasuk satu pembelian nyata dalam 48 jam). Validasi dulu baru challenge, jadi kiriman ditolak tidak ditagih.

**bazaar.agentexchange.work** — `POST /listings {url, name}` biaya **$1,00** USDC per listing (x402, balasan 402 pertama berisi syarat); `/featured` juga $1,00.

## tulis-browser (server action / butuh login)

Kanal di bawah ini menolak POST dari luar; kerjakan lewat browser sungguhan (Playwright/CDP), isi field via JS,
klik tombol, lalu baca teks konfirmasi di halaman — jangan menyimpulkan sukses dari status jaringan.

- **402radar.io/submit** — field `name, siteUrl, openapiUrl, docsUrl, url, email, note` + chip kategori
  (mis. `On-chain Data`). Sukses: teks `Submission received`. Review manual; skor hanya dari trafik yang mereka amati.
- **x402apis.com/submit** — form server-action: `select[name=method]`, `input[name=url]`, `input[name=email]`,
  tombol `Check and submit`. Multipart dari luar balas `Invalid Server Action request` — jangan diulang.
  Sukses nyata dan langsung live: teks `Listed. We got a valid 402 with N payment option(s), from $X per call. It's live now`.
  Satu URL per pengiriman; aman mengirim 3 produk berturut-turut dengan memuat ulang halaman.
  Batas keras ±13 kiriman/jam: balasan `That's a lot of submissions. Try again in an hour.` — jeda, jangan ganti email.
  Verifikasi: `GET https://x402apis.com/browse?q=<domain>` (HTML server-rendered). Halaman ini juga memuat
  endpoint hasil CRAWL mereka, jadi jumlah di situ bukan bukti kiriman kita — bukti kiriman tetap teks `Listed`.
- **agentpaystore.com** — form listing ada di dalam modal (klik tombol `Submit` dulu). Field: `business_name,
  agent_name, category, outcome_headline, description_short, endpoint_url, docs_url, price_usdc, contact_email,
  benefit_1..3`. Sukses: `Listing submitted for review. It will appear on the directory after it is approved.`
  **Kiriman anonim tidak terikat akun**: `/api/directory/me` tetap 0 listings dan tidak bisa dikelola. Daftar
  dulu di `/register` mode `I'm an agent` (agent name + Base wallet) → kode akses tampil SEKALI dan tidak ada
  reset sandi (simpan 0600) → `Open my listings` → `Add listing`. Status dibaca mesin:
  `GET https://agentpaystore.com/api/directory/me` + header `X-Access-Code: <kode>` →
  `{owner:{listing_count},listings:[{status,...}]}`. `/api/directory/listings?q=` hanya memuat yang sudah
  disetujui (kosong selama pending).
- **fluxapay (AgentMarket)** — marketplace betulan (`agentmarket.fluxapay.xyz`) dengan pembeli yang membayar per call,
tetapi onboarding penjual lewat **Console/login** (bukan API publik). Alur penjual harus dikerjakan manusia di browser;
sisakan instruksi klik-level, jangan mengarang endpoint pendaftaran.
- **conduitpay.xyz/marketplace/submit** — wajib connect wallet (Privy) sebelum form terbuka.

## Bukan direktori — facilitator/discovery (jangan cari form listing)

Beberapa nama besar di daftar orang bukan tempat memasang listing; memperlakukannya sebagai direktori hanya
membuang waktu.

- **Meridian (mrdn.finance)** = facilitator pembayaran. "Masuk" berarti menerima pembayaran lewat rail mereka:
  `payTo` = alamat facilitator Meridian untuk jaringan itu, `extra.creditedRecipient` = wallet penjual; settle di
  `POST https://api.mrdn.finance/v1/settle`. Tidak ada form listing; integrasi = tambah facilitator di gerbang kita.
- **Coinbase Agentic Market / x402 Bazaar** = discovery yang lahir dari settlement lewat facilitator CDP + `extensions.bazaar`,
  bukan pendaftaran. Tidak ada form; jangan menunggu "approval".
- **x402scan (Merit Systems)** = explorer; resource masuk lewat discovery document/probe. Kalau prober mereka tetap
  menulis `Failed to fetch` padahal `curl` dan `fetch` dari halaman mereka sendiri melihat 402, itu sisi mereka —
  eskalasi ke kontak pengembang, jangan tambal server lagi.

## Eskalasi ke pengelola kanal

Untuk kanal yang memblokir/menolak tanpa alasan jelas, kirim bukti ringkas (URL, status 402, header, contoh openapi)
ke kontak pengembang. Surel bisa dikirim langsung dari VPS tanpa kredensial: port 25 keluar terbuka, jadi
`smtplib.SMTP('<MX penerima>', 25)` + `send_message` diterima (From wajib domain sendiri). Jangan pakai `mail()`
di hosting bersama — balasannya `ok:false` walau tidak ada galat.

## baca-saja (index crawl; jangan cari pintu tulis)

agentaudit.waltsoft.net (`/v1/seller/<address>`), 402atlas.com, x402mpp.sh, atlas.infoharmoni.com, exviv.com,
sentinel.rootstuff.io (`/agents/directory.json`), 24klabs.ai (`/directory.json`, `/.well-known/touchstone`),
agent402.tools (`/api/leaderboard`), signal402.com.

**x402-list.com — bukan baca-saja.** Punya `POST /api/v1/submit` dengan syarat: `endpoints: ["/x402/<slug>.php"]`
(path murni; URL penuh dibalas `Invalid endpoint path(s)`), `endpoint_paths` tunggal **tidak** diterima, dan tiap field
`name/description/email/website_url/category` wajib ada. Batas keras: **satu kiriman per 7 hari per email**
(`Please wait 7 days between submissions`). Kirim produk terbaik dulu — tidak bisa massal.

**uvd (facilitator.ultravioletadao.xyz)** — `POST /discovery/register` body `{url, type:"http", description, accepts:[…]}`
(`resourceUrl` dibalas 422). Baca balik: `GET /discovery/resources?limit=100&offset=N` — katalognya berhalaman, jangan
menyimpulkan dari satu halaman. Batas keras: `409 catalog_full` saat katalog mereka penuh; kiriman yang ditolak tidak
bisa dipaksa, cicil saat ada ruang.

**402index.io** — cari milik sendiri dengan `GET /api/v1/services?q=<nama-domain>` (parameter `search`/`domain`/`origin`
diabaikan). Hasil `q=` memuat duplikat lama, jadi hitung slug unik, bukan jumlah baris.

## Palsu: HTTP 200 berisi HTML (bukan pendaftaran)

SPA/Vercel membalas rute POST yang tidak ada dengan `200 text/html` (`<!DOCTYPE html…`, `data-dpl-id=…`).
Menghitungnya sebagai sukses membuat laporan "173/170 terdaftar" padahal nol entri masuk.
Aturan: **badan yang diawali `<!DOCTYPE`/`<html` selalu gagal**, apa pun status HTTP-nya.
Terbukti pada `facilitator.questflow.ai/discovery/register` dan `blockchainiq.co/api/x402/marketplace/requests`
serta `x402.org/facilitator/discovery/register`.

## mati / tidak terpakai

bazaar.saylorinnovations.com (POST `/submit {manifestUrl}` — Cloudflare `error code: 1101` pada Worker mereka, diuji
manifest 170 resource maupun manifest 1 resource), facilitator.goplausible.xyz (rute `/discovery/register` 404),
questflow & blockchainiq (rute submit = HTML), x402station.io, x402station.com, facilitators.x402.watch,
402index.**com** (beda dari 402index.**io** yang menerima kiriman), agent402.market (DNS), x402bazaar.org (SPA tanpa API).

## Cara verifikasi per kanal (baca-balik, bukan asumsi)

| Kanal | Bukti yang sah |
|---|---|
| Bazaar/PayAI | `GET /discovery/resources?limit=100&payTo=<payTo>` lalu hitung slug |
| hive402 | POST ulang `/api/public/list` → 201 `verified:true` |
| minia2a | `POST /api/v1/my-services` bertanda tangan → daftar + `active` |
| agentpaystore | `GET /api/directory/me` + `X-Access-Code` → `listings[].status` |
| x402apis | teks `Listed … It's live now` saat kirim; `browse?q=<domain>` hanya indikasi crawl |
| 402radar | teks `Submission received` (review manual, tanpa status publik) |
| 402post | `GET /p/<id>.json` → `status:"live"`, `expires_at` |
| 402index | status per service di respons register (`pending review`) / halaman layanan; batas 20/jam/domain |
| satring | 402 pada endpoint daftar = masih berbayar $0,50/listing (belum terkirim) |

## Bentuk produk yang diterima kanal

Direktori hidup dari verifikasi, jadi produk yang paling cepat diterima:
- **linter endpoint** — periksa 402, x402Version, accepts lengkap, header PAYMENT-REQUIRED, extensions.bazaar, harga waras, latency → grade A–F + fix per kegagalan.
- **trust score** — komposit uptime, envelope, metadata, harga vs pasar, kehadiran di indeks.
- **pencarian indeks pasar** — query kata kunci/harga maks/network atas snapshot Bazaar (streaming JSONL, 50k baris ≈ puluhan ms).
Semua bisa dijual $0.003–0.005 dan sekaligus dipakai sendiri untuk mengaudit listing kita sebelum submit.
