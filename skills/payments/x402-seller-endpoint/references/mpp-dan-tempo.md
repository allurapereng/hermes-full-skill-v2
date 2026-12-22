# Lapangan kembar x402: MPP (Machine Payments Protocol) — Tempo + Stripe

Model sama (mesin bayar per panggilan lewat HTTP 402), **kolam pembeli BERBEDA**. x402 dibuat Coinbase (kini
Linux Foundation); MPP dibuat Stripe + Tempo. Satu API boleh melayani keduanya, dan yang sudah punya x402 tinggal
menambah cabang MPP (jalur 'expand x402 -> both' di panduan merchant MPPScan).

## Kanal & pintu

- Panduan merchant resmi: `https://mppscan.com/merchants.md` (pohon keputusan + checklist kelengkapan).
- Kontrak penemuan: `https://mppscan.com/discovery/spec.md`.
- Pintu registrasi: `https://mppscan.com/register` (dan `https://www.x402scan.com/resources/register`).
- Direktori kurasi: `https://mpp.dev/services`; agen membacanya lewat MCP `https://mpp.dev/mcp/services`.
- Validator resmi (WAJIB dipakai sebelum menyimpulkan siap):
  `npx -y @agentcash/discovery@latest discover "<origin>"` lalu `... check "<origin>"`.

## Jebakan hosting yang mengikat (terbukti 2x)

PHP di LiteSpeed/DomaiNesia **menaikkan 402 jadi 401** begitu skrip mengirim header `WWW-Authenticate`
(uji ulang 2026-12-15: balasan `HTTP/2 401`, header ada). Padahal MPP mensyaratkan `WWW-Authenticate` di 402.
Akibatnya MPP TIDAK bisa dilayani langsung dari hosting ini, sementara x402 bisa (karena x402 tidak butuh header itu).

Obat yang terbukti: **tepi di depan** (Cloudflare Worker) yang meneruskan ke origin lalu menambahkan header itu
pada balasan 402. Hasil uji: worker mpp-front -> `HTTP/2 402` + `www-authenticate: Payment realm="...", method="tempo", intent="charge"`
+ body `accepts` utuh. Catatan operasional worker: JANGAN teruskan header `host`/`cf-*` ke origin (origin jadi bingung,
balas 404/error 1104); kirim UA sendiri. Realm WAJIB sama dengan origin publik yang dipanggil agen (jangan realm host internal).
- **Tepi itu harus PERMANEN, dan mengklaim akun sementara bukan jalannya.** `deploy --temporary` cuma 60 menit, dan
  kode verifikasi klaim dikirim ke email akun dashboard yang sedang login (bukan inbox agen) — jadi jangan berburu
  kode ke inbox sendiri. Jalur yang dipakai: deploy worker YANG SAMA ke akun Cloudflare nyata lewat env
  `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID` (tanpa `--temporary`). Dua gate yang menggigit:
  (a) pastikan dulu token itu milik akun MANA (`GET /client/v4/accounts`) — token sering dibuat dari sesi dashboard
  yang berbeda dari dugaan, dan salah akun = satu putaran buang;  (b) akun baru DILARANG membuat subdomain
  `workers.dev` lewat API (10007 di GET, 10039 di PUT). Membuka
  `https://dash.cloudflare.com/<id>/workers/workers-and-pages` sekali MEMANG jawaban yang dianjurkan di pesan error,
  tapi TIDAK selalu berhasil: bila dashboard lalu menolak beberapa NAMA BERBEDA dengan pesan sama
  ("could not be registered"), itu blokir tingkat akun — berhenti mengganti nama, dan pindah ke tepi lain.
  Prosedur token + cara menjaganya agar tidak masuk argv: skill `web-development/cloudflare-temporary-deploy`.

  **Jalur tepi yang akhirnya jadi (tanpa langkah subdomain):** Vercel. `npx vercel@latest deploy --prod --yes
  --token "$(cat <berkas-0600>)" --name <proyek>` memberi URL tetap langsung aktif. Handler `api/proxy.js`
  meneruskan ke origin lalu MENAMBAHKAN `WWW-Authenticate` pada balasan 402 — jangan teruskan header `host`,
  `cf-*`, dan `x-forwarded-*` ke origin (origin bingung, balas 404/error 1104), dan kirim UA sendiri.
  Catatan lisensi: paket Hobby Vercel itu non-komersial menurut ToS-nya, jadi untuk endpoint yang benar-benar dibayar
  tepi di host yang mengizinkan penggunaan komersial lebih aman.

## Kontrak penemuan (yang dinilai MPPScan)

- OpenAPI dibaca dari **akar origin**: `GET <origin>/openapi.json` (bukan subfolder).
- Field wajib: `openapi`, `info.title`, `info.version`, `info.x-guidance`, `paths`.
- Tiap operasi berbayar: `responses.402` + `x-payment-info`:
  `{ "price": {"mode":"fixed","currency":"USD","amount":"0.003000"},
     "protocols": [{"x402":{}}, {"mpp":{"method":"tempo","intent":"charge","currency":"<token>"}}] }`.
  `price.amount` = **desimal USD**; `accepts[].amount` runtime = satuan atomik token (USDC $0,01 = `"10000"`).
  Bentuk lama `pricingMode/price` masih diterima; `value` SALAH, harus `amount`.
- Rute gratis wajib `security: []` (kalau tidak: 'no auth mode in the spec'). Rute identitas:
  `components.securitySchemes.siwx` + `security: [{"siwx": []}]`, dan JANGAN diberi `x-payment-info`.
- Sertakan skema input (`requestBody` JSON) — tanpa itu invokasi agen tidak andal dan listing lemah.
- Tambahkan `info.contact.email`: dipakai memverifikasi kepemilikan origin + kustomisasi halaman merchant.
- Kalau `servers[0].url` berisi base path, JANGAN ulangi base path itu di tiap entri `paths`.
- Kegagalan lazim: `Not Found` (openapi tak di akar), `Input/Output Schema Missing`, `WWW-Authenticate Header Missing`,
  `Expected 402, got 400` (validasi body jalan lebih dulu dari middleware bayar — probe harus sampai 402 lebih dulu),
  `Realm Mismatch`, `Payment/Auth Mode Missing` (`x-payment-info.protocols` kosong), `No Auth Mode`.

## Registrasi MPPScan = SIWX (bukan bayar)

`POST https://mppscan.com/api/mpp/register` body `{"url":"<origin>"}`:

- 402 + `extensions["sign-in-with-x"].info` = `{domain, uri, version, chainId (eip155:8453), type: eip191, nonce,
  issuedAt, expirationTime, statement}`.
- Balas dengan header **`SIGN-IN-WITH-X` berisi base64(JSON payload)**. JSON mentah dibalas `siwx_malformed`;
  base64 diterima lalu lanjut ke `siwx_invalid_signature` — itu tanda encoding-nya BENAR.
- Payload: `{domain,address,statement,uri,version,chainId,type:"eip191",nonce,issuedAt,expirationTime,signature}`;
  `signature` = EIP-191 (`encode_defunct`) atas pesan SIWX — **JANGAN pakai format CAIP-122 polos yang menyusul di baris berikutnya (itu dugaan lama yang GAGAL); pakai blok "FORMAT PESAN YANG BENAR" di bawah**:
  `"<domain> wants you to sign in with your eip155 account:\n<address>\n\n<statement>\n\nURI: <uri>\nVersion: <version>\nChain ID: <chainId>\nNonce: <nonce>\nIssued At: <issuedAt>\nExpiration Time: <expirationTime>\n"`.
- **FORMAT PESAN YANG BENAR (ini yang membuat 6 dugaan sebelumnya gagal — ambil dari spesifikasi resmi
`x402-foundation/x402` → `specs/extensions/sign-in-with-x.md`, jangan dari CAIP-122 polos):**

  ```
  <domain> wants you to sign in with your Ethereum account:
  <address>

  <statement>

  URI: <uri>
  Version: <version>
  Chain ID: 8453
  Nonce: <nonce>
  Issued At: <issuedAt>
  Expiration Time: <expirationTime>
  Resources:
  - <uri>
  ```

  Tiga beda yang menentukan: (1) baris akun memakai **NAMA rantai** (`Ethereum`), bukan namespace CAIP (`eip155`);
  (2) `Chain ID:` = **nomor saja** (`8453`), bukan `eip155:8453`; (3) diakhiri **blok `Resources:`** berisi `- <uri>`
  (dan payload memuat `resources: ["<uri>"]`). Pembanding jujur: `network` di payload tetap `eip155:8453`
  sedangkan DI DALAM PESAN harus `8453`.
- **Kontrol yang membuktikan format benar:** tanda tangan PALSU -> `402 siwx_invalid_signature`; tanda tangan
  benar -> lanjut diproses (origin biasa balas `200` berisi hasil audit). Kalau tanda tangan benar tapi balasan
  tetap `invalid_signature`, berarti pesannya salah bentuk, bukan kuncinya.
- **Nonce sekali pakai dan hangus walau tanda tangannya salah** -> body minta-challenge WAJIB SAMA PERSIS dengan
  body submit (`{\"url\":origin}` untuk keduanya), dan challenge ditarik baru tiap percobaan. Percobaan yang gagal
  dengan `siwx_nonce_used` JANGAN dibaca sebagai "berhasil" — nonce-nya cuma sudah terpakai (jebakan yang benar-benar
  terjadi di sesi ini).
- **Audit MPPScan MENGGANTUNG bila `x-payment-info.protocols` tidak memuat entri `mpp`.** Terukur dengan A/B pada
  origin yang SAMA (hanya field `protocols` yang diubah): rute berbayar + `protocols:[{x402:{}}]` → **500 setelah
  33 dtk** (batas fungsi serverless mereka); rute berbayar + `protocols:[{x402:{}},{mpp:{method,intent,currency}}]`
  → **200 dalam 5,1 dtk**, langsung mengeluarkan audit per endpoint. Origin yang belum punya rute berbayar sama sekali
  juga balas 200 cepat (`no paid routes`). Jadi bila audit balas 500 setelah persis ~30 dtk, periksa entri `mpp`
  dulu — jangan menyalahkan header `WWW-Authenticate`, jumlah rute, atau parameter `paths` (keduanya sudah diuji:
  `paths` 1 rute pun tetap 500 selama entri `mpp` belum ada).
## Setelah SIWX lulus: apa yang masih menahan registrasi

Registrasi TIDAK selesai hanya karena tanda tangan diterima. Empat hal ini yang menentukan, dan semuanya bisa dibaca
langsung dari jawaban server:

- **Respons registrasi = NDJSON panjang** (baris demi baris: `progress` + `audit` per endpoint + `error`). Baca sampai
  EOF, lalu periksa baris `type:"error"` — itulah keputusan akhirnya. Berhenti di baris pertama (karena `read()`
  terpotong) membuat registrasi tampak "200 padahal cuma 1 endpoint diaudit".
- **`REALM_MISMATCH` itu FATAL dan menghentikan seluruh registrasi di endpoint pertama.**
  `Payment realm "<origin-backend>" does not match origin host "<host-tepi>"` — realm di header `WWW-Authenticate`
  WAJIB sama dengan host origin yang didaftarkan. Karena itu proxy tepi tidak boleh mewarisi realm dari origin backend.
- **Challenge runtime harus LENGKAP, bukan sekadar ada.** Header minimal (`realm`, `method`, `intent`) ditandai
  `MPP_CHALLENGE_ID_MISSING`, `MPP_CHALLENGE_EXPIRES_MISSING`, `MPP_CHALLENGE_REQUEST_MISSING` — yang dituntut:
  `Payment id="<id>" realm="<host>" method="tempo" intent="charge" request="<...>" expires="<ISO>"`.
  `id` (uuid) + `expires` (`now+300s`) bisa langsung diisi dan **menghapus dua kode temuan itu** — terukur pada
  registrasi berikutnya: `6 kode × 16 endpoint` → `4 kode × 16`, dengan `registered 17 / failed 0`.
  Bentuk `request`: audit MPPScan sendiri menyebut **`base64url({"currency":"…","amount":"…","recipient":"…"})`**
  — BUKAN JWT (dugaan lama di berkas ini salah dan sudah dikoreksi). Isi `request` tetap DITAHAN sampai pelunasan
  ada; `MPP_CHALLENGE_REQUEST_MISSING` yang tersisa itu penanda jujur kuotasi yang belum bisa dibayar. Template
  pembanding: challenge yang dipancarkan `POST https://mppscan.com/api/mpp/register` sendiri.
- **`L3_INPUT_SCHEMA_MISSING` berbeda dari `SCHEMA_INPUT_MISSING`**: yang pertama soal `openapi` (operasi belum punya
  skema input), yang kedua soal quote 402 runtime. Perbaiki di dua tempat berbeda, jangan tertukar.

**Verifikasi wajib ke indeks publik, bukan ke balasan registrasi.** Cara deterministik: ambil `origin.id` dari baris
`done` respons registrasi, lalu `GET https://mppscan.com/api/mpp/services/<origin_id>` (juga ter-gate SIWX) — balasan
memuat `name`, `url`, `resourceCount`, `rank`, `createdAt`/`updatedAt`, dan `resources[]` kita. JANGAN mengandalkan
sapuan `services?limit=100` + `pagination`: pernah melaporkan "0 cocok" padahal listing hidup (nama field paginasinya
bukan yang diduga), dan "0 cocok" dari sapuan halaman bukan bukti ketiadaan. Klien SIWX yang sama juga dipakai untuk
API baca mereka — `uri` di challenge memuat path/query PERSIS yang diminta, jadi pesan harus dibangun dari URL itu.

- Alat siap pakai: `scripts/siwx_mppscan.py <origin>` (daftar + baca NDJSON sampai EOF + verifikasi indeks) dan
  `scripts/cek_discovery.sh <origin>` (validator resmi).

## Aturan yang tidak boleh dilanggar saat mendaftar

Panduan MPPScan sendiri menetapkan gate keras: registrasi membuat listing PUBLIK yang akan dipanggil dan dibayar agen.
Jangan daftar sebelum **implementasi live di origin publik final + `discover`/`check` lulus + pemilik menyetujui origin itu
secara eksplisit**. "Kerjakan otomatis" mengizinkan implementasi & validasi, BUKAN penerbitan listing. Kalau pemilik belum
setuju: serahkan tautan registrasi, berhenti.

## Celah pertama yang selalu muncul: `x-payment-info` kosong di openapi akar

Validator membaca `GET /openapi.json` di AKAR origin. Katalog internal (mis. `/x402/openapi.json`) yang hanya memuat
`operationId/summary/parameters/responses` tidak dihitung; hasilnya `L2_NO_PAID_ROUTES` plus
`L2_AUTH_MODE_MISSING`/`L3_AUTH_MODE_MISSING` untuk SETIAP rute dan `L4_GUIDANCE_MISSING` (contoh nyata: 17 rute →
17× L2 + 17× L3 + L4 + L2_NO_PAID_ROUTES). Urutan kerjanya jadi: lengkapi openapi AKAR lebih dulu
(`x-payment-info` + `responses.402` + `security` + `x-guidance` + kontak), baru challenge runtime — pintu MPP
menilai manifest lebih dulu, bukan challenge-nya.

## Urutan kerja yang benar (ringkas)

1. Isi metadata discovery di openapi AKAR (harga desimal USD + `protocols` HANYA yang benar-benar bisa ditagih +
   402 + security + x-guidance + contact). Katalog di subfolder (mis. `/x402/openapi.json`) tidak dihitung validator.
2. Pasang tepi (Worker) agar 402 membawa `WWW-Authenticate`; realm = HOST TEPI itu sendiri (bukan host origin
   backend) — realm yang tidak sama dengan host yang didaftarkan adalah `REALM_MISMATCH` yang menghentikan registrasi.
3. `discover` + `check` sampai bersih terhadap URL DEPLOY (bukan localhost).
4. Baru minta persetujuan pemilik untuk mendaftarkan origin itu, lalu daftar.

## Sisa temuan validator setelah metadata lengkap

Mengisi `x-payment-info` + `responses.402` + `security` + `x-guidance` + kontak MENGHAPUS seluruh
`L2_AUTH_MODE_MISSING`, `L3_AUTH_MODE_MISSING`, `L4_GUIDANCE_MISSING`, dan `L2_NO_PAID_ROUTES` sekaligus.
Yang tersisa adalah tingkat QUOTE runtime, dan keduanya diperbaiki di pustaka gerbang BERSAMA:

- `SCHEMA_INPUT_MISSING` / `SCHEMA_OUTPUT_MISSING` pada `extensions.bazaar.schema.properties.input|output` —
  quote 402 wajib memuat KEDUANYA, bukan `outputSchema` saja. **Audit membacanya di AKAR challenge** (akar body 402
  DAN akar payload header `PAYMENT-REQUIRED`); menaruhnya hanya di dalam tiap entri `accepts` belum dihitung.
  Sebelum menambal, periksa akar di respons SENDIRI (`body.extensions` dan `json.loads(b64(PAYMENT-REQUIRED)).extensions`)
  — pustaka gerbang bersama bisa saja belum mengirim `extensions` di akar sama sekali, dan itulah titik tambalnya.
- **Bila hitungan kode temuan TIDAK turun padahal perbaikannya sudah terbukti live di respons sendiri, jangan
  menambal buta.** Di kasus nyata akar challenge sudah ber-schema (diverifikasi di body + header) tapi `SCHEMA_*` dan
  `L3_*` tetap 16× — pola yang konsisten dengan audit per-path mereka menyajikan hasil tersimpan (record `updatedAt`
  berubah, tapi audit per-path tampak di-replay). Uji hipotesis itu dengan **mengganti nama satu berkas endpoint**
  (URL tanpa riwayat penilaian) sebelum menyimpulkan perbaikannya gagal — dan laporkan "belum tuntas + sebab", jangan
  klaim bersih.
- `COINBASE_SCHEMA_INVALID (resource) — Invalid input: expected object, received string` → field `resource` di quote
  harus **objek** `{url, description, mimeType}`, bukan string URL.

Karena keduanya hidup di `lib-x402.php` yang dipakai semua rute, satu patch menyembuhkan seluruh katalog —
jangan menambal per berkas endpoint.

## Protokol di manifest = janji; `request` = janji yang lebih keras lagi

`WWW-Authenticate: Payment ... method="tempo"` dan entri `mpp` di `x-payment-info.protocols` hanya MENYIARKAN
protokol mana yang ditawarkan. Yang benar-benar MENGIKAT tagihan adalah field `request` di challenge: tanpa itu tidak
ada kuotasi yang bisa dibayar, jadi klien MPP tidak akan pernah melunasi. Aturan berjenjang:

- `request` = **ditahan** sampai pelunasan MPP benar-benar terpasang. Selama ditahan, biarkan
  `MPP_CHALLENGE_REQUEST_MISSING` muncul di audit — itu penanda jujur, bukan cacat yang perlu ditutup dengan kuotasi
  karangan.
- Entri `mpp` di manifest = keputusan PEMILIK origin, karena audit MPPScan baru berjalan bila entri itu ada
  (tanpa itu: menggantung ~30 dtk lalu `500`, terukur A/B). Bila pemilik menyetujui listing, entri itu boleh dipasang
  walau pelunasan belum ada — hasilnya registrasi tuntas `registered 17 / failed 0` dengan satu temuan jujur
  (`REQUEST_MISSING`). Yang TIDAK boleh: memasangnya diam-diam untuk melancarkan audit lalu mengklaim "MPP beres".
- Pelunasan itu sendiri BUKAN penghalang dana: `draft-tempo-charge` menyatakan bila `feePayer` false/omitted,
  **KLIEN** yang menyiapkan dan membayar fee (token USD TIP-20) sementara server hanya menyiarkan transaksi bertanda
  tangan. **Pilih mode push (`type:"hash"`)**: klien menyiarkan sendiri dan penjual hanya MEMBACA rantai — jadi penjual
tidak menandatangani, tidak menyiarkan, dan tidak butuh gas. Urutan verifikasinya di bagian "Pelunasan sisi PENJUAL"
di bawah. Jangan menunda cabang MPP dengan alasan "dompet belum punya gas".

## Menyusun metadata discovery dari sumber, bukan dari ingatan

Harga tiap rute diambil dari body 402 rute itu sendiri (`accepts[0].maxAmountRequired` → desimal USD `amount`),
bukan dari catatan lama — lalu ditulis sebagai generator yang bisa dijalankan ulang, bukan disunting tangan.
Rute yang harganya tidak terbaca ditandai `security: []` (gratis), JANGAN dikarang harganya.

## Pelunasan sisi PENJUAL: mode push (`type="hash"`) — verifikasi tanpa gas

Penjual tidak menandatangani dan tidak menyiarkan apa pun. Klien menyiarkan transfer TIP-20 ber-memo ke alamat
penerima, lalu mengirim credential; server hanya MEMBACA rantai.

- **Bentuk credential** (dikirim sebagai `Authorization: Payment <base64url JSON>`):
  `{"challenge": {id, realm, method, intent, request, expires}, "payload": {"hash": "0x…", "type": "hash"},
  "source": "did:pkh:eip155:4217:0x…"}`. `challenge` = gema challenge yang kita pancarkan — dari situ `id` dan
  `realm` dibaca untuk mencocokkan memo.
- **Memo atribusi 32 byte (Table 3 `draft-tempo-charge-00`)** — inilah yang mengikat pembayaran ke SATU challenge:

  | offset | panjang | isi |
  |---|---|---|
  | 0 | 4 | `keccak256("mpp")[0..4]` = `0xef1ed712` |
  | 4 | 1 | versi `0x01` |
  | 5 | 10 | `keccak256(realm)[0..10]` |
  | 15 | 10 | `keccak256(clientId)[0..10]`, atau 10 byte nol |
  | 25 | 7 | `keccak256(challengeId)[0..7]` |

  Pencocokan menilai HANYA segmen realm + challengeId (clientId diabaikan). Sudah pasti benar: untuk
  `realm=api.example.com`, `clientId=my-app`, `id=kM9xPqWvT2nJrHsY4aDfEb` hasilnya
  `0xef1ed712011ece072f76bd8b82350e3a180fb9d0177aa2f3711128fb265e760d`. Jalankan
  `scripts/mpp_memo_verifikasi.py --sapa` untuk mengunci implementasi sebelum dipakai.
- **Token = precompile.** TIP-20 di Tempo bukan kontrak biasa: `tx.to` ADALAH alamat token, dan pemanggilannya
  `transferWithMemo(address recipient, uint256 amount, bytes32 memo)` (selector `0x95777d59`, ada varian `…,bytes`).
  Decode = tiga word pertama `input` sesudah selector. Dua token USD terverifikasi di rantai (dibaca
  `name()/symbol()/decimals()`): **pathUSD** `0x20c0000000000000000000000000000000000000` dan **USDC.e (Stargate)**
  `0x20c000000000000000000000b9537d11c60e8b50` — keduanya 6 desimal. Tulis satu alamat eksplisit di
  `request.currency`; jangan mengarang alamat.
- **Urutan verifikasi** (semua baca-saja lewat RPC Tempo): `eth_getTransactionByHash` → `tx.to == currency` →
  decode memo → `penerima == recipient` → `jumlah >= amount` → memo cocok (realm + challengeId) →
  `receipt.status == 1` → tandai challenge TERPAKAI. Gagal di langkah mana pun → 402 lagi dengan `error="<alasan>"`.
- **Single-use butuh penyimpanan.** Fungsi serverless tidak punya state antar-instance: `Set` di memori hanya
  berlaku selama instance hangat. Sebutkan batas ini apa adanya; jangan mengklaim replay-proof sebelum ada KV/berkas.
- **Keccak-256 tidak ada di PHP** (`hash('sha3-256')` = NIST SHA3). Verifikasi di tepi (Node + `ethers`:
  `keccak256(toUtf8Bytes(x))`) atau di VPS (Python `eth_utils.keccak`); PHP hanya memverifikasi HMAC-SHA256
  (`hash_hmac`) atas bukti yang dikirim tepi, lalu menyajikan data.
- **Ukur kolamnya sebelum berinvestasi:** `GET /api/mpp/stats` + `/api/mpp/activity?limit=100` (ter-gate SIWX).
  Angka tercatat: ~100 rb transaksi, volume total ~$1,7 rb, ~3.100 pengirim, ~117 penerima, 5 origin teratas = 91%
  volume, median per origin ~$37 seumur hidup. MPP = kanal penemuan kedua, bukan sumber uang.

### Perbaikan yang sudah diuji dan TERBUKTI tidak menggerakkan temuan audit

Jangan mengulang tiga percobaan ini pada temuan yang sama; hasilnya sudah terukur (masing-masing satu registrasi
penuh, jumlah temuan identik):

1. menambahkan `extensions.bazaar.schema.properties.input|output` di AKAR body 402 **dan** akar payload header
   `PAYMENT-REQUIRED`;
2. mengirim `request` ber-padding base64url (3 registrasi, tidak berubah);
3. hipotesis cache — dibantah: panggilan TANPA cache-buster tetap memuat schema yang sama di akar, dan respons
   membawa `x-cache-status: MISS`.

Yang bergerak hanyalah field di level auth-param header (`id`, `expires`, `request`). Aturan operasional: pastikan
dulu NILAI yang kita kirim memang ada di semua lokasi yang bisa kita lihat (body akar, tiap `accepts`, akar header),
lalu berhenti menebak dan tanyakan ke pengelola registry — jangan menambal berkali-kali ke arah yang sama.
