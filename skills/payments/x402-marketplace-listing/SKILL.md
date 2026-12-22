---
name: x402-marketplace-listing
description: "Daftarkan produk x402 ke marketplace pihak ketiga."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [payments, x402, marketplace, listing, discovery, usdc]
triggers: ["daftar produk x402", "listing marketplace x402", "x402scan market402", "katalog pihak ketiga"]
dependencies: [python3, curl, x402-endpoint]
metadata:
  hermes:
    category: payments
    requires_toolsets: [terminal]
---

# Distribusi produk x402 ke marketplace pihak lain

Sisi PENJUAL yang sering diabaikan: katalog sendiri tidak mendatangkan pembeli. Pembeli (agen/router) menemukan
lewat direktori & marketplace orang lain. Skill ini mengatur cara menemukan kanal yang benar-benar menerima listing,
membedakan kanal tulis vs baca-saja, dan mengirim dengan bukti.

## When to Use

Use when a paid x402 product is live and must be listed on third-party marketplaces, or when asked "can we sell here?"
for a list of directories.

Bukan untuk: membangun/memperbaiki endpoint 402 sendiri (`x402-seller-endpoint`), membayar resource
(`x402-client`), atau protokol MPP (`mpp-agent`).

## Angka indeks 402 (terukur 21 Des 2026)

Market402 (`https://market402.com/`) memublikasikan `operators.json` (generated 2026-12-21T03:36Z):
**191.725 endpoint diprobe · 3.561 operator · 63.310 spec-compliant · 81 operator terverifikasi**.
Dump penuh berubah ~1× sehari: pakai `If-None-Match` dengan ETag (304 = tidak berubah) atau
`/changes.json` (diff mingguan) daripada mengunduh ulang. Filter `?min_score=&tag=&badge=&fields=&limit=`
bisa digabung; lisensi data CC BY 4.0. Halaman juga menyediakan `/llms.txt`, `/index.json`,
`/methodology`, dan `POST /submit`.

Artinya: 63.310/191.725 (≈33%) endpoint lolos spec — dua dari tiga kandidat gagal pada pemeriksaan
dasar. Kalau listing kita ditolak, periksa amplop v2, CORS, dan `openapi.json` sebelum menuduh kanal.

## Menemukan kanal baru secara sistematis (bukan menebak domain)

Daftar direktori manusia selalu tertinggal. Sumber kandidat yang terbukti padat: dump operator dari agregator,
`GET https://market402.com/operators.json` — tiap baris memuat `operator` dan `host_summary[].host`. Alur yang dipakai:

1. Kumpulkan host unik, saring nama yang berbau direktori/katalog/marketplace/registry/index (buang CDN, wallet, RPC publik).
2. Untuk tiap host, probe lima jalur sekaligus: `/llms.txt`, `/openapi.json`, `/.well-known/x402.json`,
   `/api/v1/services`, `/submit` — plus satu jalur ACAK sebagai baseline; halaman 200 pada jalur acak berarti SPA
   catch-all dan hasil "ada pintu" palsu.
3. Klasifikasi ke `tulis-api` / `tulis-berbayar` / `tulis-browser` / `baca-saja` / `mati`, lalu kirim hanya ke dua kelas pertama.
   Terukur: ~180 host kandidat → 26 pintu tulis nyata (14%). Rasio itu normal; jangan berhenti di 2-3 kanal.
4. Sebelum menyusun produk baru untuk sebuah kanal, baca skema validasinya lewat respons galat (422 `allowed`/`hint`),
   bukan dari dokumentasi pemasaran.

Kanal berbasis npm yang ditemukan 21 Des 2026: `@dexterai/x402-discovery` (OpenDexter — search, inspect,
pay API x402). Paket `dual402` juga muncul; belum diuji, jangan dihitung kanal sampai lolos aturan bukti.

Setelah kanal baru masuk, daftarkan ke `scripts/pantau_kanal.py` supaya statusnya terbaca ulang otomatis.

## Kesiapan yang diperiksa CRAWLER sebelum listing

Direktori besar (x402scan, market402, x402apis, dexter, robotsshop) tidak menilai daftar kita — mereka **memprobe**
setiap rute. Tiga hal di sisi server menentukan apakah rute dihitung sebagai resource valid atau error:

1. **Body 402 harus v2 bila diminta.** Header `PAYMENT-REQUIRED` v2 tidak menolong kalau body tetap v1
   (`x402Version:1`, `network:"base"`, `maxAmountRequired`): crawler yang membaca body melihat envelope salah.
   Negosiasi di gerbang pembayaran — UA/header v2 (`X-X402-Version: 2`, atau UA berisi `x402scan|market402|x402apis|dexter|agentic|bazaar|…`)
   dapat `{x402Version:2, accepts:[{network:"eip155:8453", amount, …}], resource:{…}}`; klien lama tetap dapat v1.
   Uji dua arah + satu pembayaran nyata sebelum menyimpan.
2. **CORS pada respons 402 dan pada dokumen discovery.** Prober berbasis browser melaporkan `Failed to fetch`
   untuk SEMUA rute bila `Access-Control-Allow-Origin` tidak ada — walau `curl` melihat 402 sehat. Kirim ACAO `*`,
   allow `GET/POST/OPTIONS`, expose `PAYMENT-REQUIRED, X-PAYMENT-RESPONSE`, dan jawab `OPTIONS` dengan 204.
   Dokumen `openapi.json`, `.well-known/x402.json`, `katalog.json`, `llms.txt`, `status.json` juga butuh CORS;
   blok nginx harus dipasang di server 443, bukan hanya port 80 (blok 80 tidak berlaku untuk trafik TLS).
3. **openapi.json harus bisa diprobe tanpa menebak.** Tiap operasi berbayar: `x-payment-info`
   (`price {mode:fixed, amount, currency:USD}` + `protocols:[{x402:{network, asset}}]`), `responses.402`, dan
   `parameters[].schema.example` berisi **nilai nyata** (ambil dari `extensions.bazaar.info.input.queryParams`
   challenge 402 tiap endpoint) + `required:true`. Tanpa contoh, crawler memanggil URL kosong dan menandainya error.

Konsekuensi praktis: setelah patch, buktikan dengan memanggil endpoint memakai UA crawler (body v2) dan satu
pembayaran sungguhan — jangan mengklaim "sudah kompatibel" dari `php -l` saja.

## Aturan bukti (berlaku di semua kanal)

Status jaringan **bukan** bukti terdaftar. Tiga penjaga yang wajib dipasang sebelum menyebut angka:

1. **`200` berbadan HTML = gagal.** SPA/Vercel membalas rute POST yang tidak ada dengan `200 text/html`
   (`<!DOCTYPE html…`). Tolak badan yang diawali `<!DOCTYPE`/`<html` sebelum menghitung sukses.
2. **Baca balik, selalu.** Per kanal ada endpoint status/katalog (tabel di `references/marketplace-channels.md`);
   hitung slug unik milik sendiri, bukan jumlah entri. Angka state > jumlah produk = tanda duplikat, bukan prestasi.
3. **Bedakan "terkirim" dari "tampil".** `queued`, `pending review`, `checking`, `waiting` bukan `searchable`.
   Laporkan ketiganya terpisah; jangan gabungkan jadi satu angka.

## Menyemai Bazaar/PayAI lewat pembayaran sendiri

Katalog Bazaar (CDP maupun payai) tidak punya rute tulis: `POST …/discovery/resources` → 405, `…/discovery/register` → 404.
Entri hanya lahir dari settlement. Yang bekerja: bayar endpoint sendiri dari dompet seller ke `payTo` yang sama
(net biaya ≈ 0, gas dibayar fasilitator). Dua syarat yang menentukan berhasil/gagal:

- **Endpoint yang butuh parameter harus diberi contoh nilai lebih dulu.** Tanpa `?b64=…` / `?signal=…` endpoint
  membalas 400, fasilitator tidak pernah settle, dan resource tidak terindeks walau skrip melaporkan "diproses".
  Bangun tabel contoh parameter (dari `katalog.json` → `params`) dan tempelkan sebagai query sebelum memanggil pembayaran.
- **Hitung kemajuan dari katalog mereka**, bukan dari log bayar: `GET /discovery/resources?limit=100&payTo=<payTo>`
  lalu hitung slug. CDP discovery mengabaikan filter `payTo` dan memotong offset — pakai payai sebagai pengukur.

**CDP bukan payai: penyemaiannya butuh dompet lain dan field tambahan.** Dua syarat ini membuat hasil keduanya
berbeda walau sama-sama "bayar sendiri":

1. CDP menolak `from == to` (`self-send not allowed: from and to addresses cannot be the same`). Pembayaran pemicu
   harus berasal dari dompet burner terpisah, bukan wallet penjual; payai tetap menerima self-pay.
2. Payload ke CDP wajib memuat `paymentPayload.resource` (Bazaar memakainya untuk mengaitkan settle ke resource).

dua-duanya adalah prasyarat, dan **settle sukses tetap bukan bukti terindeks**: baca `/discovery/resources`
DAN `/discovery/search?query=…`. Bila keduanya 0 sesudah 15 menit dan beberapa jam, penyebabnya pendaftaran
lewat akun CDP, bukan API publik — laporkan sebagai kanal tertutup, jangan sebagai produk gagal.
Rincian kredensial, JWT, dan pengukuran per tahap ada di skill `payments/x402-seller-endpoint`
(berkas `references/fasilitator-cdp.md`).

## Ketika kanal membatasi keras

Batas yang tidak bisa dilanggar dengan retry: `409 catalog_full` (uvd), 1 kiriman/7 hari (x402-list), 20/jam/domain
(402index), 429 per-IP/per-email/per-wallet (payapi, settled, scriptmaster). Jangan mencicil 170 produk ke kanal
seperti itu — pilih kanal yang membolehkan batch (board.sarnai.dev 60/menit dengan wallet pemilik), lalu cicil sisanya
lewat penjadwal dengan cooldown 20–30 menit, dan laporkan kanal yang mentok sebagai mentok, bukan "sedang diproses".

Sesudah satu gelombang kirim, **pecah sisanya jadi tiga keranjang sebelum mengulang** (pengiriman idempoten per state,
jadi yang sudah `ok` tak dikirim lagi):

1. `400/422` — payload ditolak kanal → perbaiki bentuk kiriman; mengulang tanpa perubahan hanya membuang kuota.
2. `200` berbadan HTML / SPA → tidak ada penerimaan; kanal itu ditutup untuk kita, bukan "sedang diproses".
3. `429` / `limit` → satu-satunya yang pantas dijadwalkan ulang, tepat saat cooldown habis (cron sekali jalan per
gelombang: yang cooldown-nya 15–20 menit lebih dulu, yang 90 menit terpisah).

**`409 already live` = TERDAFTAR, bukan gagal.** Beberapa kanal (payapi) membalas `409 {"ok":false,"error":"This paid
route is already live on your wallet: …"}`. Kalau klasifikasi state menganggapnya gagal, state selamanya bolong: produk
dikirim ulang tiap putaran, kena 409 lagi, dan angka "belum terdaftar" salah. Masukkan frasa `already live` ke daftar
sukses (sama seperti `already registered/listed/indexed`).

Pengiriman massal memegang kunci `flock` (`/tmp/daftar69.lock`): dua proses sekaligus saling menimpa state — jangan
menjalankan kiriman manual saat loop pencicil hidup.

## Berkas pendukung

- `references/discovery-doc-conformance.md` — bentuk persis body/header v2, blok CORS nginx, dan skrip pengayaan
  openapi (`x-payment-info`, contoh parameter, `responses.402`).
- `references/marketplace-channels.md` — tabel kanal terverifikasi (tulis-api, berbayar, browser, baca-saja, mati),
  payload/signature persis per kanal, dan cara memverifikasi listing.
- `scripts/entri_sarnai.py` — penyemai seluruh katalog ke board.sarnai.dev dengan skema yang benar
  (`payment_methods:[{type:"x402"}]` + `payment_options`), idempoten (409 = sudah ada), plus pembaca status listing.
- `scripts/bayar_post.py` — klien bayar x402 untuk permintaan POST (EIP-3009 + `PAYMENT-SIGNATURE`), dipakai kanal
  berbayar seperti 402post yang memvalidasi body sebelum meminta bayaran.
- `scripts/pantau_kanal.py` — pemeriksa status lintas kanal (agentpaystore via `X-Access-Code`, x402apis
  `browse?q=`, minia2a my-services bertanda tangan, 402post `/p/<id>.json`, hive402 probe ulang); state JSON +
  notifikasi Telegram hanya saat berubah.
- `scripts/tx_solana.py` — pembangun transaksi USDC Solana (v0, bertanda tangan) untuk fasilitator yang hanya
  menerima jaringan SVM; keluarannya mengisi `paymentPayload.payload.transaction`.
- Produk yang paling mudah diterima kanal: linter/validator pihak ketiga, trust score, pencarian indeks pasar —
  lihat bagian "Bentuk produk yang diterima" di reference yang sama.

## Verifikasi

- Jalankan `scripts/bayar_post.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/aturan-yang-mengikat-pitfall.md` — Aturan yang mengikat (pitfall)
- `references/audit-fasilitator-katalog-bukan-direktori.md` — Audit fasilitator (katalog, bukan direktori)
- `references/prosedur.md` — Prosedur
