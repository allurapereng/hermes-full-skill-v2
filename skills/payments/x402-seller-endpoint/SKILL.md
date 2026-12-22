---
name: x402-seller-endpoint
description: "Jual API per panggilan lewat endpoint x402."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [payments, x402, usdc, base, http-402, seller]
triggers: ["jual API per panggilan", "endpoint x402 sendiri", "pasang gerbang 402", "daftar resource x402"]
dependencies: [php, curl, base-rpc, x402-facilitator]
metadata:
  hermes:
    category: payments
    requires_toolsets: [terminal]
---

# Penjual x402 — endpoint berbayar USDC yang bisa didaftarkan

Sisi PENJUAL: tidak butuh gas (pembeli yang membayar), jadi bisa dijalankan dari hosting murah mana pun yang
punya TLS sah + PHP. Hasil akhir = endpoint yang menjawab `402` + `accepts[]` saat belum dibayar dan menyajikan
data setelah bukti bayar diverifikasi fasilitator.

## When to use

- Menjual API per panggilan lewat x402 (gerbang 402 di PHP, verifikasi + settle).
- Memasang/memperbaiki gerbang pembayaran di endpoint yang sudah hidup, atau mendaftarkan resource
  ke katalog/direktori.
- Endpoint membalas 402 tetapi pembeli valid tetap lolos, atau crawler menyebut resource error.

Bukan untuk: membeli/membayar endpoint berbayar (`x402-client`), mendaftarkan produk ke marketplace
pihak ketiga saja (`x402-marketplace-listing`), atau pembayaran MPP (`mpp-agent`).

## Procedure

1. Pilih satu resource yang datanya nyata dan terupdate (mis. snapshot jaringan/metric), bukan data karangan.
   Simpan sebagai berkas statis yang diunggah rutin; hosting tidak perlu akses DB.
   **Pasang berkas endpoint di ORIGIN VPS (`/var/www/x402/`), bukan di hosting.** Bila `/x402/*` di hosting diarahkan
   `.htaccess` ke `proxy.php?__p=…`, folder itu hanya meneruskan permintaan ke origin; unggahan FTP ke hosting tampak
   sukses (berkas muncul di `ls`) tetapi URL-nya tetap `404`. Gejala ini sudah terukur: 11 endpoint baru 404 semua di
   hosting, lalu langsung `402` begitu disalin ke origin. Periksa `.htaccess` + `proxy.php` SEBELUM menyalahkan kode,
   lalu verifikasi dua tahap: `402` tanpa bayar dan `200` + `"ok":true` dengan header `x-inside` (kunci jalur-dalam).
   Resep lengkap mengubah skill jadi endpoint ada di `references/dari-skill-ke-produk.md`.
2. Tulis gerbang 402 di PHP:
   - tanpa header `X-PAYMENT` → `http_response_code(402)` + `json_encode(['x402Version'=>1,'accepts'=>[$req]])`
     dengan `$req = ['scheme'=>'exact','network'=>'base','maxAmountRequired'=>'2000','resource'=>$url,
     'mimeType'=>'application/json','payTo'=><wallet>,'maxTimeoutSeconds'=>120,'asset'=><USDC Base>,'extra'=>['name'=>'USD Coin','version'=>'2']]`;
   - `asset` USDC Base = `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`, `x402Version` selalu 1;
   - dengan header → base64-decode → verify lalu settle ke **fasilitator MAINNET** (body
     `{x402Version, paymentPayload, paymentRequirements}`); `isValid`/`success` benar → sajikan data + header
     `X-PAYMENT-RESPONSE`; gagal → 402 lagi dengan alasan.
     **`https://x402.org/facilitator` cuma TESTNET** (tidak ada `eip155:8453`; menjawab
     `No facilitator registered for scheme: exact and network: base`) → pakai berantai, tanpa API key:
     payai · ultravioletadao · goplausible · radius · mogami (urutan yang sudah diuji `isValid:true`);
     verify di kandidat pertama yang lolos, settle di kandidat yang sama.
3. Tambahkan `/.well-known/x402.json` berisi `resources[]` + `accepts[]` yang sama.
4. Uji TANPA bayar: harus `402` dengan `accepts[]` lengkap, bukan `200` dan bukan `500`.
5. Daftarkan: `POST https://settled.tools/v1/submit {url}` (gratis, 202 = masuk antrean periksa), lalu
   `POST /v1/claim {wallet,name,website,contact,action:"register"}`. minia2a: `POST /api/v1/register-simple`
   (name, wallet, signature EIP-191 `minia2a publish: <wallet>`) lalu `/api/v1/publish-service` — fee 0%,
   pembeli membayar langsung ke wallet seller.
6. Pantau: `GET https://settled.tools/v1/peek?url=<url>` sampai `status`/`quality` terisi sebelum klaim ulang.
7. Sebarkan: publish server MCP ke registry resmi + formulir direktori gratis. Peta lengkap kanal yang
   BERHASIL dan yang GAGAL (beserta sebabnya) ada di `references/distribusi-dan-listing.md`; bentuk payload per pintu,
   kuota harian, dan arti status verifikasinya ada di `references/registrasi-pintu-dan-kuota.md`; kanal marketplace agent
yang BARU ditemukan (YourAITools, agent-tools.cloud, Saylor Agent Bazaar, B402 Binance) beserta payload, batas, dan
status yang sudah diuji ada di `references/pasar-agent-baru.md` — bacanya dulu sebelum
   menghabiskan waktu pada kanal yang tertutup, berbayar, atau memang menuntut field khusus.
   **Daftarkan tiap resource BARU juga sebagai tool di server MCP kita** (tambah entri service + skema, lalu buktikan
   dengan `tools/list`): agen membeli dari toolkit yang sudah ada di tangannya, bukan dari rute termurah yang baru
   ditemukan — resource yang tidak punya tool MCP praktis tidak terlihat.
8. **Pasang pencatat corong di pustaka gerbang BERSAMA** (satu berkas, bukan per endpoint): tiap panggilan menulis
   satu baris `{ts, jenis: 402|bayar, rute, ip, ua, harga, payer}` ke log server, lalu pelapor berkala membaca log itu
   dan mengirim ringkasan per rute: challenge vs settled, pembayar UNIK, UA teratas. Pisahkan **uang luar** dari
   **uji-diri** dengan membandingkan `payer` ke wallet kita sendiri. Tanpa corong ini setiap keputusan produk jadi
   selera; dengan corong, keputusan punya angka. Pasang juga identitas `payer` di log settle (fasilitator sudah
   mengembalikannya di respons settle). **Pembelian pihak luar dikabarkan SEKETIKA ke kanal pribadi operator**
   (bukan menunggu digest berkala) lengkap dengan jumlah dari rantai, rute, alamat, robot/agen, dan tx; yang BUKAN
   pembelian berhenti senyap di berkas ringkasan — operator benci notifikasi berulang, dan satu notifikasi palsu
   membuat seluruh kanal tak dipercaya. Riwayat lama disemai (tandai sudah dilihat) sebelum pemantau hidup supaya
   tidak memuntahkan hujan kabar lama. **Tiga aturan yang membuat notifier tidak merusak dirinya sendiri:** (a) tulis state
dedup (hash tx) SESUDAH tiap kirim, bukan sekali di akhir putaran — satu exception di tengah membuat state hilang dan
putaran berikutnya mengirim ulang seluruh backlog (terukur 175 pesan Telegram beruntun); (b) kalau transaksi baru >12,
kirim SATU ringkasan lalu tandai semuanya, jangan satu pesan per transaksi; (c) sediakan mode `--benih` yang menandai
transaksi lama TANPA mengirim, dipakai setiap kali memindahkan/mengganti notifier. Label pemilik harus memuat SEMUA
dompet kita (penjual, uji, penyemai) — dompet baru yang lupa didaftarkan muncul sebagai "pembeli luar" dan angka
pendapatan naik palsu.

## v1 vs v2 — jangan mencampur amplop (spec per 21 Des 2026)

`specs/transports-v2/http.md`: `PAYMENT-REQUIRED` adalah header kanonik (base64 dari objek
`PaymentRequired`); body contohnya `{}` — klien v2 membaca header. Bentuk v2:

```json
{"x402Version": 2, "error": "PAYMENT-SIGNATURE header is required",
 "resource": {"url": "...", "description": "...", "mimeType": "application/json"},
 "accepts": [{"scheme": "exact", "network": "eip155:8453", "amount": "10000",
   "asset": "0x8335...2913", "payTo": "0x...", "maxTimeoutSeconds": 60,
   "extra": {"name": "USDC", "version": "2"}}]}
```

- v2 memakai `amount` (bukan `maxAmountRequired`) dan CAIP-2 (`eip155:8453`), plus objek `resource`.
- v1 tetap dilayani untuk klien lama: body `{x402Version:1, accepts:[{...,maxAmountRequired,...}]}`.
  Negosiasi: minta v2 (header `X-X402-Version: 2` atau UA crawler) dapat v2; selain itu v1.
- `PAYMENT-SIGNATURE` = base64 `PaymentPayload`; `PAYMENT-RESPONSE` dikirim balik setelah settle.
- Paket rujukan: `@x402/core` 2.34.0, `@x402/evm`, `@x402/fetch`, `@x402/extensions` (npm).
- Uji dua arah wajib: klien v2 melihat `amount`+`eip155:8453`, klien lama melihat `maxAmountRequired`+`base`.

## Gerbang bayar: satu baris, satu tempat — bukan di dalam cabang validasi

`$gate = x402_gate(...)` WAJIB dipanggil tepat sesudah `x402_kepala()` dan SEBELUM validasi parameter apa pun.
Menyisipkannya "sebelum `echo json_encode` pertama" membuatnya mendarat di dalam cabang galat (400/parameter
hilang): endpoint yang dipanggil dengan parameter VALID lolos tanpa bayar, tanpa satu galat pun muncul — cacat
ini tidak terlihat dari uji biasa karena permintaan tanpa parameter tetap membalas 402 seperti seharusnya.

Setiap kali gerbang disisipkan atau dipindah, uji TIGA arah dan laporkan ketiganya:

1. tanpa parameter / tanpa header → harus `402` dengan `accepts[]` lengkap;
2. dengan parameter VALID, tanpa header → harus tetap `402` (ini yang menangkap gerbang yang nyasar);
3. dengan `x-inside` + parameter valid → `200` + `"ok":true`.

Rute yang membangun skemanya sendiri (probe/preflight gaya lama) tidak memuat pustaka bersama, jadi tidak punya
jalur `x-inside` dan tidak bisa diuji bayar bersama rute lain: gerbangi ulang berkasnya sendiri, lalu uji seperti
rute baru. Jangan menganggap rute seperti itu "sudah beres" hanya karena ia membalas 402.

## Produk baru: pilih kelas yang dibeli, lalu sinkronkan enam tempat

Baca corong sebelum membangun: pembeli berulang adalah router agen yang membeli utilitas kecil **berbeda** tiap
10–30 menit (konversi HTML/JSON/XML, metadata, data berubah). Tambah varian di kelas itu ($0,001–0,002, <1 ms,
input inline + `url`), bukan snapshot recon baru.

Satu produk belum terlihat sampai enam tempat ikut berubah dalam putaran yang sama: `katalog-final.json`
(+`params_valid` + `sample_call`), `katalog.json` root, `.well-known/x402.json` `resources[]` **dan** `items[]`,
`katalog.html` (katalog_modern.py), `/p/<slug>.html`, lalu validator CDP per slug. `resources` dan `items`
sering tertinggal sendiri-sendiri — hitung keduanya sebelum mengaku selesai.

## Diagnosa direktori: validator milik mereka dulu, bukan tuduhan "tertutup"

Sebelum menyimpulkan sebuah direktori tertutup, cari alat diagnosis yang mereka sediakan sendiri — biasanya
lebih murah dan lebih jujur daripada menebak: validator keyless (CDP: `POST /platform/v2/x402/validate`), endpoint
baca katalog (baca ulang dari katalog mereka, jangan dari state skrip kita), dan endpoint pencarian.

Tiga kesalahan diagnosa yang berulang dan mahal:

- **Menyamakan "uang masuk" dengan "terindeks".** Settle sah membuktikan pembayaran, bukan visibilitas. Angka
  transaksi dan angka entri katalog dilaporkan terpisah, selalu.
- **Menyamakan "saldo penerima naik" dengan "pendapatan".** Penyemaian indeks membayar dari dompet burner ke `payTo`
  — dua-duanya milik kita — jadi saldo naik sementara kekayaan tidak bertambah. Saat operator bertanya kenapa
  penerima "tidak bertambah" atau "kok banyak pembelian", jawab dengan hitungan on-chain yang memisahkan payer
  KITA vs LUAR (log `Transfer` per `from`, potong 5.000 blok, RPC publik yang mendukung `eth_getLogs`), lalu sebut
  nominal LUAR-nya apa adanya — biasanya kecil. Tanpa pemisahan itu laporan selalu menyesatkan ke dua arah.
- **Percaya pada parameter yang ditolak senyap.** Endpoint pencarian yang membalas `resources:[]` untuk `limit` besar
  tetapi 10 hasil untuk `limit=10` bukan bukti ketiadaan; kurangi parameter, ulangi.
- **Menuduh pihak lain sebelum memvalidasi payload sendiri.** Cacat sekecil array kosong `[]` vs objek `{}` di
  metadata membuat seluruh katalog ditolak, sementara gerbang 402 dan settle tetap tampak normal — jadi tidak pernah
  ketahuan tanpa validator.

**405 pada kandidat `POST` = pintu masih hidup, cuma digerakkan form JavaScript** — bukan alasan menutup kandidat. Kalau `GET /` 200 dan `/api/...` 405, dirinya self-serve: buka dengan browser (Camoufox/Playwright) lalu kirim URL manifest `https://<host>/.well-known/x402.json`; direktori yang menerima cukup manifest cenderung memvalidasi sendiri. Sebaliknya `503` di `/` dan `/backends` = mati; `402` di halaman listing = berbayar, catat harga sebelum kirim.

**Sebelum menyimpulkan sebuah direktori butuh pendaftaran manual**, periksa apakah gerbangnya memang di level akun:
uji setiap jalur tulis yang mungkin (`POST /discovery/register`, `/bazaar/register`, `/resources`, `/seller/listings`)
— bila semuanya `not_found` DAN validator keyless menyatakan `valid+accepted`, maka yang tersisa hanyalah waktu
indeks atau verifikasi domain. Dalam kasus itu jangan berhenti di "tidak bisa": siapkan langkah klik-level untuk
manusia (login portal dari IP rumahan karena signup dari IP VPS dibalas 403, buat kunci, simpan ke berkas 0600)
sebagai `INSTRUKSI-<peran>.md`, lalu tetap jalankan jalur yang bisa diotomasi lebih dulu.

## Lanjutan (references)

Bagian lanjutan dokumen ini ada di berkas terpisah (isi identik, dipisah agar SKILL.md <40 KB):
- `references/bagian-02.md`
- `references/bagian-03.md`

- **Katalog yang dijual ke agen asing ditulis bahasa Inggris penuh, dan nama parameter diekspos dalam Inggris lewat alias — bukan dengan mengganti label saja.** Agen pembeli memilih dari judul, deskripsi, label filter, dan nama parameter; teks Indonesia di salah satunya membuat katalog terbaca sebagai bukan untuk mereka. Ubah: judul halaman/lede/statistik/filter/badge/kategori (`inti`→core, `lain`→other, `riset`→research, `sec`+`security`→security agar chip tidak dobel), dan deskripsi tiap produk. Untuk parameter, JANGAN cuma mengubah tampilan: tambahkan alias di kode (`$_GET['category'] ?? $_GET['kat']`) supaya pemanggil lama tetap jalan, lalu uji ulang tiap endpoint yang parameternya berubah (`?category=spec` harus `200 ok:true`). Sesudahnya buktikan dengan detektor kata Indonesia pada TEKS TAMPIL saja (bukan `class`/`data-*` CSS, yang memang boleh tetap Indonesia), dan ganti nilai contoh placeholder (`nilai`→`value`). Aturan lengkap + daftar alias: `references/audit-katalog-dan-param.md`.

## Detail references
- `references/fasilitator-cdp.md` — pelunasan lewat CDP: bentuk kredensial → algoritma JWT, izin berkas php-fpm, latensi per tahap, **self-send ditolak**, `paymentPayload.resource` wajib, **validator `POST /platform/v2/x402/validate` tanpa API key** sebagai diagnosis discovery, cacat PHP `[]` vs `{}` pada `queryParams`/`properties` yang menahan seluruh katalog dari indeks, v1 gagal untuk resource ber-query (pakai v2), dan `/discovery/search` hanya melayani `limit<=10`
- `references/audit-katalog-dan-param.md` — audit katalog (gerbang luar + jalur-dalam), penurunan parameter dari pesan galat, dua katalog, dan **satu sumber kebenaran: katalog dibangun dari audit 402, buang berkas uji yang membalas 200, judul = fungsi tool**
- `references/dari-skill-ke-produk.md` — skill internal → endpoint berbayar: pemilihan kandidat deterministik, pola gerbang di atas `lib-x402.php`, uji 402 + `x-inside`, pendaftaran manifest/katalog/halaman, dan jebakan deploy origin-vs-proxy
- `references/pitfalls-that-cost-real-money.md` — Pitfalls that cost real money
- `references/when-to-use.md` — When to Use

## Verifikasi

- Jalankan `scripts/audit_pembeli_luar.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan `scripts/cdp_validate.py --katalog /var/www/x402/katalog-final.json` sebelum menyalahkan indeks CDP:
  `valid+accepted` harus 100% untuk resource berbayar; yang gagal berarti metadata `extensions.bazaar` cacat.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
