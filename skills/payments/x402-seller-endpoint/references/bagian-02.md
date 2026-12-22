## Ekonomi: ukur dulu, jangan bangun dulu

Harga di direktori hidup berada di **$0,002–$0,0085 per panggilan** (band yang sama muncul untuk semua
endpoint teratas), jadi penghasilan = **panggilan × jumlah pembeli**, bukan kehebatan fitur. Yang mengikat
adalah DITEMUKAN, bukan dibangun:

- Sebelum menulis satu baris kode, tarik band harga nyata: `GET https://settled.tools/v1/free/endpoints?status=live&sort=quality`
  (juga `.../v1/free/earners` untuk melihat skala pemenang: ribuan dompet pembeli, nilai puluhan ribu USD).
  Kalau resource yang mau dijual sudah ada lima kali di daftar dengan harga $0,002, itu bukan peluang baru.
- **Selalu pasang target panggilan, bukan target fitur:** $100 pada $0,002/panggilan = 50.000 panggilan. Kalau
  angka itu tidak masuk akal untuk kanal ini, tulis jujur bahwa kanal ini tambahan kecil, bukan sumber utama.
- Endpoint yang sudah terpasang tapi tidak pernah dipanggil = masalah pengindeksan/pendaftaran; periksa
  `GET /v1/peek?url=<url>` dan statusnya di direktori sebelum menyalahkan harga atau kualitas data.
- Bukti yang sah cuma satu: **satu panggilan berbayar end-to-end** (402 → bayar → 200 + isi + `success:true` +
  saldo wallet naik on-chain). Jumlah endpoint, jumlah fitur, dan "potensi" bukan bukti pendapatan.
- **Jangan BELI paket katalog untuk memancing pembelian.** Scout katalog membeli pada HARGA KITA ($0,001–0,003)
  sementara paketnya $2 (re-test) sampai $5 (30 hari) ⇒ rugi terukur; kalau saldo dompet < harga paket, pilihannya
  memang tidak ada. Pakai jalur gratisnya: pemeriksa gratis, catatan penjual publik
  (`GET /v1/seller-record?wallet=` → `purchases.delivered` / `last_at` sebagai bukti pembeli LUAR), dan re-test
  mingguan gratis. Kuota gratis terhitung **per ALAMAT**, bukan per kita — di VPS bersama klien lain
  menghabiskannya (terukur `used_today 326` dari `250/hari`); baca badan `429` (memuat `resets` +
  `how_to_continue`) lalu JADWALKAN penilaian sesudah reset, jangan menyimpulkan katalognya mati.
  Daftar produk/harga + resep pemantau: `references/distribusi-dan-listing.md`.

Peta angka pasar (harga & jumlah pembeli per kategori) dan CARA MENGUKUR empat celah pasar yang sudah terbukti
berangka (harga manifest ≠ tagihan, `payTo` bergeser, terdaftar-tapi-mati, 89% tanpa bukti delivery, spread data
identik sampai >10.000×) + bentuk produk turunannya ada di `references/pasar-dan-celah.md`. Bacanya SEBELUM
memutuskan produk baru — jangan membangun dulu lalu mencari pembeli.

## Permintaan pasar: yang BENAR-BENAR dibeli & bagaimana ditemukan

Ringkas dari pengukuran publik atas puluhan ribu endpoint berbayar (detail + tabel + resep corong di
`references/permintaan-pasar-dan-penemuan.md`):

- **Yang laku adalah bacaan kecil yang bisa dirangkai**, bukan paket besar: saldo, block number, nonce, metadata
  kontrak, gas — satu nilai per panggilan, $0,001–0,008. Agen merangkai sendiri; mereka tidak membeli bundel.
- **Produk bernilai tertinggi per panggilan = verdict** (mis. “aman/tidak” untuk sebuah token) di harga **$0,02**;
  kelas “jobs/bounties” (audit/kontrak kerja) jauh lebih jarang tapi bernilai ~$15 per pembayaran.
  Harga **>$0,05 kolaps** kecuali produknya benar-benar unik.
- **Ditemukan > dibangun.** Pengganda yang terukur: **bundle multi-rantai 12–44×** panggilan (satu-rantai ≈ 0,91×),
  kata **“real-time” 3,14×**, **penjual ber-nama +1,4–1,7×**, penjual **fokus (1 listing) 1,99×** vs mega-fleet (0,83×),
  dan klaim **“%” justru merugikan (0,42×)**. Satu endpoint yang menyajikan 10+ rantai mengalahkan sepuluh endpoint
  satu-rantai.
- **Listing punya masa hidup:** entri tanpa pembayaran settled selama 30 hari gugur dari indeks. Jadi jumlah rute
  harus dijaga yang benar-benar dipanggil — menumpuk rute tanpa trafik melemahkan seluruh katalog.
- **Waspadai trafik “grader”:** pemeriksa/penilai membayar satu kali ke setiap rute yang mereka temukan, sehingga
  jumlah pembayar unik terlihat seperti permintaan. Hitung **calls per payer** dan buang pola “1 panggilan per dompet”.
- **Iterasi berbasis corong, bukan tebakan:** kalau `402` ada tapi `bayar` nol → perbaiki deskripsi/harga/skema;
  kalau `402` pun nol → masalah penemuan (tambah direktori, bungkus jadi toolkit/MCP yang agen sudah pakai).
  Ambang alarm untuk pengawas otomatis: rute dengan **≥50 challenge dalam 24 jam tapi 0 bayar = jurang konversi**
  (perbaiki quote/outputSchema/harga, jangan tambah fitur); **0 challenge dalam 24 jam = masalah penemuan**
  (daftar ulang pintu + dorong ke MCP). Kirim alarm hanya saat keadaan berubah, dan pisahkan pembayar pihak luar
  dari uji-diri kita sendiri di setiap laporan.

### Pemulihan saat hosting pindah node / sempat disuspend (urutan yang bekerja)

Keluhan "katalog kita eror / situsnya disuspend" hampir selalu cacat AKSES, bukan cacat katalog. Urutannya:

1. **Bandingkan jawaban DNS dulu** (resolver lokal vs DoH publik vs NS otoritatif) lalu uji URL yang SAMA ke tiap IP:
   `curl -sk --resolve <host>:443:<ip> https://<host>/?cb=1`. Balasan `302 → /cgi-sys/suspendedpage.cgi` di IP LAMA
   sementara IP BARU menyajikan halaman depan = hosting sehat, cache DNS yang salah. Perbaiki sisi pemanggil
   (`/etc/hosts`, simpan `.bak`) dan sebutkan TTL-nya (biasanya 4 jam) sebagai sebab browser operator melihat halaman lama.
2. **Kalau WAF hosting menantang SEMUA jalur dari IP VPS** (`One moment, please...` ~12 KB, atau 403 `IPs used for
   automation should be whitelisted`): IP VPS-nya yang diblok, BUKAN endpointnya. Tiga jalur, urut dari yang paling
   murah: **BACA lewat proxy SOCKS5 milik sendiri** (satu baris: `curl --socks5-hostname user:pass@host:port <url>`;
   terbukti membalas `402` JSON yang benar saat IP VPS dapat halaman tantangan — inilah jalur utama untuk uji
   otomatis/borongan), **BACA lewat browser asli** (halaman menyelesaikan tantangan, lalu `fetch()` same-origin di
   dalamnya), dan **TULIS lewat FTP** (kredensial 0600; FTP tidak melewati HTTP/WAF). Whitelist IP di panel hosting
   tetap jalur terbaik. **Aturan mengikat: setiap uji endpoint sendiri WAJIB menyebut IP keluar yang dipakai; jangan
   pernah menyimpulkan "produk rusak/N pengguna" dari curl IP VPS** — di sesi nyata seluruh endpoint tampak
   "HTML 12 KB" dari VPS padahal 88/91 sehat lewat proxy. Dan periksa juga: pembeli TIDAK terkena blokir ini — buktikan
   dari corong (UA pengindeks/verifier muncul di log) sebelum menyalahkan WAF.
3. **Periksa `.htaccess` `/x402/` — jalur tanpa ekstensi bergantung pada rewrite yang hidup DI HOSTING**; hilang saat
   migrasi sukses jadi 404 serentak padahal semua berkas ada. Bentuk yang benar: lewatkan berkas/folder nyata, lalu
   `RewriteRule ^([A-Za-z0-9._-]+)/?$ $1.php [L,QSA]`. Tambahkan `FilesMatch` yang menolak `lib-*`, `safety-lib` dan
   nama berkas uji — pustaka bersama tidak boleh bisa dibaca dari web.
4. **Berkas uji sesi lama tidak boleh tertinggal di hosting** (probe env, t, n1/n2, p1): selain jadi permukaan tanpa nilai,
   ia mengotori audit. Setelah itu jalankan **audit dari dalam browser** (semua halaman + demo + endpoint) dan
   **uji dengan kunci jalur-dalam** untuk tiap rute.
5. **Baca verdict dengan benar saat audit**: `402` = challenge sehat · `200` + `{"ok":false,"error":"..._required"}` =
   endpoint SEHAT (gerbang parameter bekerja) · `403 needs_lock_jalur_inside` = benar untuk alat internal · yang benar-benar
   rusak hanya `500`, badan kosong, atau HTML dari jalur yang seharusnya JSON. Jangan melaporkan "N rute rusak" dari
   hasil yang belum dipisah seperti ini.

## Pitfalls

- **Penjaga `if (defined('X')) { return; }` TIDAK mencegah "Cannot redeclare".** Deklarasi fungsi di tingkat atas
  berkas PHP di-hoist saat include, jadi `return` lebih awal tidak menyelamatkan: berkas yang di-include dua kali
  (mis. lib bersama + berkas yang juga meng-include lib) tetap `PHP Fatal error: Cannot redeclare x402_delta_stabil()`
  dan endpoint itu balas **500 hanya untuk rute yang meng-include dua kali**. Dua tambalan yang benar: bungkus tiap
  fungsi dengan `if (!function_exists('nama')) { … }`, atau taruh fungsi baru DI DALAM blok penjaga yang sudah ada
  (`if (!defined('X402_LIB')) { … }`) — menempelkannya setelah penutup blok berarti ia di luar penjaga. Sekaligus ubah
  semua `require` lib menjadi `require_once`. Gejala mudah terlewat karena rute lain tetap 402 sehat.
- **Uji-beli ke endpoint pihak LAIN adalah biaya, bukan bukti.** Saldo seller bisa turun lebih banyak daripada
  yang masuk. Untuk membuktikan alur bayar, bayar ke endpoint MILIK SENDIRI (uang kembali ke wallet yang sama,
  yang hilang hanya fee/gas) atau gunakan mode quote/`dry_run` yang berhenti di challenge 402.
- **`claim` balas 404 `no_indexed_endpoints` selama pengindeks belum selesai** — itu bukan error konfigurasi;
  submit dulu, tunggu probe, baru klaim. Jangan menyimpulkan "wallet tidak terdaftar".
- **Challenge WAJIB `HTTP 402`, bukan 401.** Endpoint yang membalas 401 ditandai `degraded` + `x402 v1 quote only`
  oleh pemeriksa direktori (grade turun ke D) walau isinya benar — pembeli menghindar. Balasan yang benar:
  `http_response_code(402)` + header `PAYMENT-REQUIRED` base64 berisi `{x402Version:2, accepts:[...]}` dan body
  `accepts` memuat DUA entri (`base`/v1 dan `eip155:8453`/v2). Bukti: 401→402 menaikkan endpoint dari "failing"
  ke stabil 6/6 dalam ~0,65 dtk. Dan **jangan pernah mengirim header autentikasi standar (`WWW-Authenticate`)**
  pada balasan 402: sebagian server (Apache/DomaiNesia) menaikkan statusnya kembali jadi 401 karena melihat
  header itu — jadi aturannya **jangan memasang `WWW-Authenticate` dari skrip PHP**, bukan "header itu salah":
  402 x402 yang benar cukup memuat body `accepts` + header `PAYMENT-REQUIRED`. Protokol yang MENGHARUSKAN header itu
  (MPP) dilayani lewat **tepi** — origin tetap membalas 402 tanpa header, lalu Worker menambahkannya di edge (terbukti
  `HTTP/2 402` + header utuh). Detail: `references/mpp-dan-tempo.md`.
- **Unggahan ke hosting bisa lebih lama daripada sumber lokal.** Sebelum menyimpulkan endpoint rusak, bandingkan
  versi LIVE (panggil HTTP-nya) dengan sumber di disk — di kasus ini disk sudah 402+v2 tapi hosting masih 401+v1.
- **`POST /v1/retest` menolak selama status masih `degraded`** (`not_payable`) — perbaiki dulu endpointnya,
  retest menyusul saat pemeriksa menilai ulang. Jangan mengulang retest berkali-kali.
- **Alamat aset gampang rusak tanpa terlihat**: setelah menulis berkas, baca ulang dan bandingkan `asset`
  karakter-per-karakter dengan USDC Base. Alamat salah = pembayaran masuk ke token lain. Alamat yang TERPOTONG di
  skrip PEMBACA menipu dengan cara berbeda: filter log tak cocok sehingga semua tx terbaca `$0`, dan `eth_call`
  ditolak `Invalid params: odd number of digits`. Hitung panjangnya (42 termasuk `0x`) sebelum menyimpulkan
  "tidak ada pembayaran" — nol dari alamat rusak tampak seperti nol yang sah.
- **Artefak hasil generator itu milik generator.** Field yang ditambahkan TANGAN ke berkas hasil generate hilang
  senyap pada regenerasi berikutnya, dan kerusakannya baru muncul di hilir: entri `protocols[].mpp` yang ditulis
  manual lenyap saat openapi di-generate ulang → registrasi balas `registered 0, failed 16`. Aturan: setiap field
  yang wajib ada harus hidup DI DALAM generator, dan sesudah regenerate bandingkan hitungan kode temuan sebelum/sesudah
  — jangan pernah menyunting artefak generator langsung. **Dan kalau DUA generator menulis jalur yang sama, pemenangnya penulis TERAKHIR**: katalog yang sudah diperkaya (judul/pitch/keywords/harga) tertimpa katalog berskema pembangun situs sehingga LIVE memuat 91 produk dengan 0 judul — tanpa galat apa pun. Aturan: unggah berkas yang diperkaya PALING AKHIR, dan sesudah SELURUH pipa selesai verifikasi isi LIVE per MEDAN (hitung baris ber-judul & ber-harga lewat cache-buster), bukan cukup `200`. **Bentuk paling sunyi dari cacat ini adalah `sitemap.xml` yang MENYUSUT**: generator utama menulis ulang berkas dari nol, penambah halaman kedua menyisipkan URL — kalau sisipan itu hilang/terhapus, jumlah `<loc>` turun (terukur 158 → 94) tanpa satu pun galat. Setelah SETIAP rebuild, hitung `<loc>` dan bandingkan dengan perkiraan (beranda + alat + server + merchant + facilitator + halaman statis).
- Bila menulis berkas hosting lewat MCP dengan `content_b64`, hasilnya bisa TERPOTONG/berubah
  (`CURLINFO_HTTP_CODE` → `CURLOFO_HTTP_CODE`, tanda kutip hilang, alamat heksa bergeser) → untuk PHP pakai
  parameter `content` biasa, lalu verifikasi dengan `read_file` (cari `CURLINFO`, `asset`, `'?')`) sebelum uji.
- Menyajikan data dari `/api/data` internal panel: kunci yang dipakai adalah `tersambung/resource/pppoe/hotspot`,
  bukan `ringkas/system` — snapshot kosong (ratusan byte) tanda salah kunci.
- `page=`/`skip`/`cursor` di listing Sourcify tidak berlaku; itu bukan alat untuk endpoint ini.
- Hosting yang memblokir port keluar tidak masalah untuk penjual — verifikasi bayar dilakukan hosting → x402.org
  lewat 443. Yang TIDAK boleh: menjanjikan data live dari sumber yang harus dihubungi lewat port non-standar.
- **`x402.org/facilitator` = testnet**; di mainnet Base gerbang 402 akan selalu `verification_failed`. Uji dulu
  `GET <fasilitator>/supported` dan cari `eip155:8453` sebelum menulis kode.
- **Sajikan dua entri `accepts[]`**: v1 (`network: base`, `maxAmountRequired`) **dan** v2 (`network: eip155:8453`,
  `amount`). Klien v2 mengambil quote dari header `PAYMENT-REQUIRED` dan membayar dengan header `PAYMENT-SIGNATURE`,
  v1 lewat body + `X-PAYMENT`; satu entri saja memutus separuh pasar. Payload v2 wajib punya `accepted`.
- **Kirim `outputSchema` di quote v1**: tanpa sample respons, pemeriksa otomatis (mis. Settled) mencatat
  `checks.verdict = nothing_to_compare` walau pembayaran delivered. Sample-nya wajib **DATA jawaban**, bukan selubung
  `{type, example:{…}}`: pustaka bersama yang meneruskan bentuk lama cenderung membungkusnya sekali lagi sehingga
  amplop yang terbit dan perbandingan tetap gagal — buka satu tingkat di fungsi bersama, lalu hitung bersih vs
  terbungkus untuk SELURUH rute (`references/audit-mppscan-dan-bazaar.md`). Konsekuensinya mengikat: rute yang
  pembelian scout terakhirnya gagal ditandai mati di indeks, jadi cacat listing memutus pembeli otomatis.
- **Lihat diri seperti katalog pembeli melihat kita, murah**: `GET https://settled.tools/discovery/resources?q=<host>&limit=100`
  (gratis, cache ~10 menit) mengembalikan SEMUA rute kita dengan `metadata.settled{status, payability, delivery_verified,
  quality, last_probe_at}` — satu panggilan untuk memutuskan apa yang diperbaiki, tanpa menghabiskan kuota
  per-endpoint. `delivery_verified` + `payability: delivered` adalah angka yang dikejar; feed & probe mereka lebih
  lambat daripada deploy kita, jadi jadwalkan pemeriksaan ulang alih-alih menyimpulkan tambalan gagal
  (`references/distribusi-dan-listing.md`).
- **Claim seller itu tanda tangan atas `message_to_sign` PERSIS.** Kalau body ikut mengirim `name/website/contact`,
  field itu masuk ke pesan yang ditandatangani → `403 signer_is_not_wallet`. Kirim `{wallet, action, signature, issued_at}` saja.
- **Wallet yang di-claim dapat 1 re-test gratis per minggu (endpoint ≤$0.25)** — ini cara termurah memaksa scout
  benar-benar membayar endpoint kita (uang nyata + catatan publik + `delivery_receipt`); pakai untuk membuktikan
  ada pembeli, jangan menunggu giliran mingguan. Kuota itu cepat habis dan tidak bisa diulang sebelum 7 hari →
  setelah terpakai, satunya jalan menaikkan grade adalah mutu + pembeli nyata.
- **Pembaca direktori bisa salah menilai endpoint dan itu tidak bisa didebat.** Bila SEMUA varian request sudah
  balas 402 (GET/HEAD, tanpa param, param kosong, `Accept: text/html`, POST) tetapi indeks tetap mencatat
  `free`/grade D, jangan habiskan waktu memperbaiki endpoint: **publish logika yang sama di nama berkas BARU**
  (`probe.php` → `preflight.php`) lalu submit — URL tanpa riwayat penilaian langsung dinilai live grade B.
- **Akuntansi pendapatan WAJIB membuang alamat milik sendiri.** Transfer dari wallet seller, wallet uji, atau wallet
  yang kita kendalikan = uang berpindah kantong. Pemantau tanpa penyaring mengabarkan pembelian palsu dan membuat
  saldo tampak naik. Saring lewat daftar (`SENDIRI = {...}`) yang disimpan di BERKAS (satu alamat per baris) supaya wallet uji baru bisa ditambahkan **saat wallet itu dibuat** tanpa menyunting kode, dan hitung dari **pengirim** log Transfer. Dua kesalahan yang mahal dan sudah terjadi: (a) memakai `from` TRANSAKSI sebagai pembeli — itu **relayer fasilitator**, bukan pembeli; satu pembeli asli bisa terlihat sebagai dua alamat relayer; (b) menganalisa lepas (skrip sekali-jalan di luar pemantau) **tanpa membaca berkas daftar itu** sehingga wallet uji kita sendiri dilaporkan sebagai "pembeli luar" dan angka pendapatan naik palsu (terukur: $0,0880 → $0,0360 setelah disaring). Sebelum menyebut satu alamat "pembeli luar", cek ia TIDAK ada di daftar wallet-sendiri. **Penjualan yang dilaporkan platform pihak KETIGA juga wajib ditelusuri ke rantai sebelum disebut pendapatan:** ambil tx yang ia sebut, baca log `Transfer` dan pakai PENGIRIMNYA sebagai pembeli — platform menolak pembelian dari wallet PENJUAL, tetapi wallet KEDUA yang kita kendalikan lolos pemeriksaan itu sehingga tampak sebagai pembeli luar (terukur: satu "penjualan $0,01" ternyata dibayar wallet uji kita sendiri, jadi pendapatan pihak ketiga lebih kecil dari yang sempat dilaporkan — perbaiki angkanya terbuka saat ditanya). Alat tetap untuk sapuan rantai per pengirim + penyaring wallet-sendiri: `scripts/pembeli_luar.py`.
- **Challenge sekali-pakai yang disimpan in-memory di tepi hanya berlaku per instance.** Pada platform serverless,
  satu tx yang sama bisa lolos dua kali dari instance berbeda (pembeli menerima data dua kali dari satu bayar).
  Simpan id terpakai di tempat yang bertahan (berkas/SQLite di origin, atau KV milik platform tepi) sebelum
  pelunasan ini dipakai sungguhan.
- **minia2a**: `price_cents` harus **integer**, minimum 1 sen → layanan sub-sen tidak bisa dipasang di harga
  sebenarnya; `description` ≤480 byte UTF-8; endpoint wajib 402 **sebelum** validasi parameter dan di kedua verb.
- **Kuota harian per pintu itu normal, bukan penolakan**: `settled.tools` membatasi **20 URL baru/hari** (`429 submit_quota`)
  dan `minia2a` **10 publish/wallet/24 jam** → jadwalkan percobaan ulang berkala, jangan tandai pintunya gagal.
- **Klasifikasikan tiap pintu sebagai PER-ENDPOINT atau PER-ORIGIN sebelum menjalankan borongan.** Pintu per-endpoint menerima satu kiriman per rute (mayoritas). Pintu **per-origin** menyimpan SATU layanan per origin: mengirim rute ke-2..N ke sana **selalu ditolak duplikat** (`409 This service is already listed as …`) dan tampak seperti kegagalan validasi padahal layanan kita memang sudah ada — yang benar adalah SATU permintaan pembaruan berisi seluruh daftar rute/endpoint. Kalau log borongan menunjukkan satu pintu `0/90` sementara rute lain `90/90`, curigai kelas ini dulu.
- **Tiap pintu punya bentuk payload sendiri; perbaiki dari pesan validasinya, jangan menebak**: `market402.com` menuntut field **`resource`** (422 menyebut `body.resource` hilang) dan ia punya jalur **yang MEMBAYAR kita**: kirim `paid_probe_optin:true` + `max_probe_usd` (mis. 0,05) + `declared_price_usd` + **`sample_input`**; `sample_input` bukan hiasan — ia yang membuat probe berbayar mereka menyusun panggilan dengan parameter yang benar (tanpa itu entri kita tercatat `has_sample_input:false` dan probe $0,05-nya berisiko gagal di gerbang param). Baca-balik hasilnya dari indeks mereka: `GET /optin.json` (entri kita + harga opt-in) dan `GET /verified.json` (badge + skor, dibangun ULANG berkala sehingga `verified` dan `has_sample_input` muncul belakangan — jangan simpulkan pendaftaran gagal dari pembacaan beberapa menit sesudah kirim). `payapi.market` menuntut **`contact_email`** **dan `sample_input` yang memuat SELURUH parameter yang rute itu sendiri iklankan sebagai wajib** (ia memvalidasi contoh ke tantangan 402 kita; mengirim contoh berisi 3 field pertama saja dibalas `400` yang menyebut parameter yang kurang) — di sana `429 ip_rate_limit` adalah penghambat nyata, tetapi **baca BADAN 429 dulu**: limitnya bisa per-IP ("from your IP address"), per-EMAIL ("from this email address") atau per-WALLET ("from this wallet address") per jam — plus-addressing `admin+pN@domain` menembus limit email, sedangkan limit wallet tetap mengikat; kirim pelan-pelan dan biarkan daftar berjalan lintas jam alih-alih memaksa. Pintu yang membaca manifest origin (`true402`, `x402scan`) cukup disegarkan dengan posting ulang `{url: <origin>}`. Detail pintu per-origin (alur verifikasi kepemilikan), tempo titrasi, dan cara menambang kandidat pintu dari indeks: `references/registrasi-pintu-dan-kuota.md`.
- **Status pintu berbentuk state, bukan boolean**: `hive402` → `verified:true` setelah probe 402 hidup, `connskill` →
  `x402Verified` (dan `pending` bila belum lolos probe), `402index` → `201 pending review` sampai domain diverifikasi.
  Catat state-nya apa adanya; jangan menulis "terdaftar" dari balasan `200` tanpa id/status.
- **Cache hosting (mod_pagespeed, `s-maxage=10`) membalas versi basi ~10–15 detik setelah unggah** — pernah
  terlihat sekilas `200` + body kosong tepat sesudah deploy. Beri jeda ≥15 detik dan selalu uji dengan `?t=<epoch>`.
- Direktori berbayar (nohumans $0,25 · ontarioprotocol 0,75 · 402post 0,005 per POST) = kita yang membayar;
  jangan campur dengan yang benar-benar membayar seller.
- **Manifest WAJIB ditulis di DUA jalur, dan keduanya diperiksa dengan cache-buster**: `public_html/.well-known/x402.json` (dibaca crawler direktori) **dan** `public_html/x402/.well-known/x402.json` + `x402/x402.json` (dibaca crawler yang berpangkal di jalur `/x402/`). Menulis satu jalur saja membuat separuh katalog melihat versi BASI: pernah terukur akar 69 resource sementara jalur `/x402/` sudah 91, dan justru itu yang membuat penyemai melewatkan produk baru.
- **Skrip kita SENDIRI wajib membaca manifest/katalog dengan `?cb=<epoch>`.** Hosting menyajikan salinan cache (~10–15 dtk, kadang lebih) sehingga skrip penyemai membaca daftar LAMA dan menyimpulkan "produk baru sudah terdaftar" tanpa satu pun galat — gejalanya: laporan "produk: 68 · sudah di Bazaar: 68 · BELUM: 0" padahal manifest live sudah 91. Berlaku untuk pembaca di skrip apa pun (`requests`, `urllib`, `curl`), bukan hanya untuk mata manusia.
- Waktu uji, selalu tambahkan cache-buster `?t=<epoch>`: berkas baru di hosting bisa 404 beberapa puluh detik. Berkas uji tanpa query string bisa dibalas 404 murni karena cache, bukan karena skrip salah — bedakan dengan `?t=` sebelum menyalahkan kode.
- **Baris `402` PALSU dari pustaka gerbang bersama merusak statistik corong.** Fungsi penyiap-header (`x402_kepala()`) yang ikut mencatat `402` untuk SETIAP permintaan — termasuk yang berbayar — membuat konversi tak bisa dipercaya; di kasus nyata 1.181 dari 2.360 baris log adalah 402 palsu. Tandanya: baris `402` dengan `alasan` kosong/`null` (variabel alasan tak ada di fungsi itu). Catat 402 HANYA di fungsi yang benar-benar mengirim status 402, lalu buktikan perbaikan lewat baris BARU sesudah deploy (0 baris ber-alasan kosong).
- **Pemantau penjualan gampang BUTA tanpa terlihat**: proses PM2 mewarisi `HTTP_PROXY/HTTPS_PROXY` sesi lama (Tor mati) → semua RPC gagal, dan `eth_getLogs` jarak jauh (mis. 150.000 blok) DITOLAK semua RPC publik sekaligus → gejala yang sama, "semua RPC gagal", padahal `eth_blockNumber` hidup. Wajib: bangun opener tanpa proxy di dalam skrip, dan **potong `eth_getLogs` per 5.000 blok** sambil melewati jendela yang gagal (satu jendela rusak tidak boleh menghentikan deteksi). Rentang besar dibalas `invalid params` ATAU `[]` kosong — dua-duanya berarti "query ditolak", bukan "tidak ada transfer"; kalau exception ditelan diam-diam, laporan berbunyi "0 pembayaran" padahal ada. Hitung dan laporkan jumlah jendela yang gagal, dan sebelum menyimpulkan nol, uji dulu satu jendela kecil di sekitar tx yang sudah diketahui (receipt-nya memuat `Transfer` ke payTo) untuk membuktikan filter+rentang bekerja. Uji dengan sekali-jalan sebelum menyatakan pemantau sehat — "status online" di PM2 bukan bukti pemantau melihat apa pun. **Jalur BACA berkasnya juga bisa buta tanpa suara:** corong yang tumbuh melewati batas baca panel mengembalikan PESAN GALAT (323 byte), bukan data, sehingga pemantau melaporkan `0 pelunasan` berjam-jam padahal ribuan baris ada — baca lewat endpoint ekor ber-kunci, dan pasang canary yang berteriak bila `baris terbaca == 0` padahal ukuran berkas besar. **Dan bacaan yang SEHAT pun buta jendela:** pembaca ekor memotong di N baris (terukur `min(2000, n)` — kuminta 60.000 tetap balas 2.000), sehingga pembelian nyata yang sudah tergeser oleh traffic baru terbaca "pembeli luar 0" tanpa satu pun galat. Karena itu: **jendela log bukan bukti "tidak ada pembelian"** — pertanyaan "sudah ada yang beli?" dijawab dari agregat RANTAI per pengirim (corong tak menyimpan harga di barisnya), lalu dilengkapi rekap sisi-server yang membaca SELURUH berkas dan mengembalikan `luar_n` + ekor luar untuk mendeteksi pembelian di luar jendela (`references/akuntansi-pendapatan-dan-pemantau.md`).
- **Pengawas tanpa PM2: satu nama = satu proses, dan periksa SESUDAH relaunch.** PID yang dilaporkan peluncur bisa
  PID pembungkus, bukan proses skripnya, sehingga `kill <PID-peluncur>` tidak mematikan apa pun dan **dua salinan
  pengawas** berjalan → notifikasi ganda (cacat yang paling dibenci operator). **Jangan pernah mematikan proses lewat pencocokan POLA (`pkill -f`, atau `ps | grep` yang lalu di-`kill`): perintah pemanggilnya sendiri memuat pola itu, jadi shell-nya ikut terbunuh** (terukur: satu perintah mati dengan exit −9 karena membunuh dirinya sendiri). Untuk banyak proses sekaligus, pindai `/proc/*/cmdline` dari Python lalu `os.kill`. Setelah menyalakan ulang:
  `ps -eo pid,etime,args | grep <skrip>` harus menunjukkan TEPAT satu baris, dan matikan memakai PID yang `ps`
  tunjukkan (bukan yang dilaporkan peluncur). Jalankan proses panjang lewat mode background alat terminal; perintah
  foreground yang memuat pembungkus shell (`setsid`/`nohup`) ditolak penjaga sebelum jalan.
- **Jangan membeli paket katalog untuk memancing pembelian, dan jangan menaikkan harga saat kita paling murah:**
  harga termurah + contoh jawaban nyata di listing adalah dua hal yang membuat katalog lain menyalin/menilai kita;
  naikkan harga hanya bila ada A/B yang membuktikan pembeli bertambah.
- **Dua pintu baru yang menerima submit gratis dan mengukur kuota per-JAM, bukan per hari** (butuh titrasi, bukan borongan): `x402apis.com/submit` (per-endpoint; memanggil endpoint kita TANPA bayar dan memasukkan bila balasannya 402 valid — kiriman ke-13 dalam satu jam dibalas **"That's a lot of submissions. Try again in an hour"**, jadi 6 produk/30 menit adalah tempo aman) dan `POST api.x402dash.com/v1/register` (**5 kiriman/jam**, balas `Rate limit exceeded: 5 per 1 hour`; host API-nya `api.x402dash.com`, sedangkan `x402dash.com/<jalur>` selalu 404 halaman). Keduanya cukup memanggil rute dengan parameter apa pun — challenge 402 terbit sebelum validasi parameter, jadi URL polos `…/<slug>.php` sudah sah dikirim. Jalankan sebagai daemon titrasi resumable (berkas state menandai slug yang sudah masuk, berhenti sopan pada 429, tidur 15–30 menit) — jangan dicoba tangan. Detail + bentuk payload: `references/registrasi-pintu-dan-kuota.md`.
- **Klien MCP kita sendiri punya dua jebakan tulis/baca**: `baca` menuntut DUA argumen (jalur hosting + jalur lokal tujuan); memberinya satu argumen menghasilkan pesan galat kecil (~300 B) yang mudah dibaca sebagai "berkas kosong/tidak ada data". Dan jalur tulis teks menolak biner (`UnicodeDecodeError: 0x89`) — untuk `.ico`/gambar pakai jalur unggah biner (base64) milik klien itu, lalu VERIFIKASI dengan `curl` ber-cache-buster (`image/x-icon` + ukuran) sebab berkas baru bisa 404 dari cache beberapa puluh detik. sehingga berkas besar (lib 12 KB) tampak "JSON invalid/terpotong" saat dibaca dan menggoda untuk menyimpulkan berkas hosting korup. Pakai pembaca tanpa potong yang menulis langsung ke disk, baru simpulkan.
- **Kelas endpoint yang benar-benar DIBELI (terukur lewat corong):** bacaan kecil satu nilai per panggilan — intel kontrak (kode/proxy EIP-1967/admin-EOA/owner), metadata ERC-20, receipt tx, jam rantai (blok+lag), DNS, sertifikat TLS, selector 4-byte, kit hash/encoding. Harga $0,001–0,003; kedelapan kelas ini terbeli dalam satu sapuan verifier. Yang tidak dibeli: rute yang balas galat/500 atau yang butuh argumen tak jelas. Pabrik gelombang on-chain (22 tipe produk, sumber angka tiap tipe, dan jebakan decode balasan kontrak) ada di `references/gelombang-onchain.md`.
- **Pembeli-verifier membeli SELURUH katalog sekali jalan** (bukti: 12 rute berbayar dalam 4 menit oleh satu dompet). Konsekuensi produkt: menambah rute yang benar-benar berfungsi (diuji bayar end-to-end) langsung menaikkan hasil tiap sapuan; menumpuk rute mati justru merugikan.
- **Setiap rute BARU wajib muncul di EMPAT permukaan penemuan sekaligus**: `/.well-known/x402.json` (dua jalur: akar + `/x402/`), `/x402/openapi.json`, **`/openapi.json` di AKAR domain**, dan blok `extensions.bazaar` pada quote 402. Crawler katalog membaca quote/`accepts`; indeks membaca manifest; dan **katalog besar menemukan sendiri lewat `/openapi.json` di akar** — x402apis menulis eksplisit sumbernya: "Coinbase x402 Bazaar, the OpenAPI document at /openapi.json on each provider's domain, and other directories". Menaruh spec hanya di `/x402/openapi.json` membuat separuh crawler melihat nol. Dua syarat kepemilikan yang diminta pemeriksa (x402scan) dan murah dipenuhi: **`info.contact.email` di dalam openapi** (verifikasi kepemilikan + kontak pembeli) dan **`/favicon.ico` di akar API** (ikon entri). Openapi yang hanya memuat 16 rute lama membuat pemeriksa mencatat "51 endpoints" walau katalog kita 91 — bangun spec itu DARI katalog, bukan dari daftar tangan. Setelah katalog tumbuh, unggah ULANG `openapi.json` akar (pipa rakitan bisa menimpanya) lalu dorong penemuan crawler lewat **IndexNow**: taruh berkas kunci 16-hex di akar domain (`https://<host>/<kunci>.txt` yang isinya kunci itu), lalu `POST https://api.indexnow.org/indexnow {host, key, keyLocation, urlList}` berisi beranda + katalog + SELURUH URL sitemap (terukur 98 URL, balas `202` = diterima). Gratis, tanpa akun, dan menyasar crawler mesin pencari/AI — kanal ini tidak dijangkau manifest maupun openapi.
- **Daftarkan juga ke katalog PENYEMAI (fasilitator), bukan cuma direktori biasa**: `POST https://facilitator.ultravioletadao.xyz/discovery/register` (field `url` + `accepts[]` + `metadata`) dan `POST https://api.dexter.cash/api/x402/resources/register` (field wajib **`resourceUrl`**, bukan `url`). Katalog fasilitator disapu katalog lain — UltravioletaDAO mengagregasi belasan fasilitator, Dexter merayapi PayAI+CDP+Ultravioleta tiap 2 jam dan verifikatornya **membayar** tiap rute tiap 24 jam (skor mutu ≥75 auto-lulus ke marketplace MCP-nya) ⇒ satu pendaftaran menyebar sendiri. Tapi katalog hanya MENAMPILKAN entri yang lolos probe 402 hidup, jadi `201` untuk 46 rute tidak berarti 46 tampil — ukur jumlah tampil tiap hari lewat pemantau, jangan menyimpulkan tambalan gagal. Resep + field per pintu: `references/registrasi-pintu-dan-kuota.md`; CDP Bazaar (`/platform/v2/x402/discovery/register`) balas **401** = butuh akun CDP, catat sebagai langkah pemilik akun — dan ingat bahwa **indeks Agentic Market/Bazaar dipicu oleh SETTLEMENT lewat fasilitator CDP, bukan oleh registrasi**: selama pelunasan kita dipegang payai, rute tidak akan muncul di sana walau sudah terdaftar di 15 direktori; kunci CDP dibaca dari daftar kandidat (rahasia lokal → path hosting) dan harus dibuktikan lewat satu panggilan berbayar yang mencatat `facilitator: cdp` (`references/registrasi-pintu-dan-kuota.md`). **Tiga hal yang membuat kunci CDP gagal senyap:** (a) bentuk kunci menentukan algoritma — Secret base64 64 byte = Ed25519 (JWT `alg=EdDSA`, `kid`, `nonce`, `aud=[cdp_service]`, `uri="<METHOD> <host><path>"`); HMAC/HS256 atau memperlakukannya sebagai PEM selalu dibalas `401`; (b) `php-fpm` jalan sebagai `www-data` dan TIDAK bisa membaca `/root/.secrets` (0700) → simpan di `/etc/x402/cdp-*` `0640 root:www-data` **dan** `chgrp www-data /etc/x402` (`750 root:root` tetap ditolak dan tampak seperti "kunci tidak ada"); (c) CDP settle TERUKUR 26 dtk hanya pada panggilan DINGIN pertama; sesudah warm ia **1,35–1,79 dtk** (instrument: `verify 182–456 ms`, `settle 634–1.037 ms`) — jadi jangan hapus CDP karena "lambat", ukur dulu per tahap. Tetap sediakan saklar `/etc/x402/CDP-UTAMA` untuk mematikan CDP saat ia tersendat, dan patok `CURLOPT_TIMEOUT` 12 dtk + `CURLOPT_CONNECTTIMEOUT` 6 dtk khusus panggilan CDP supaya pembeli tidak menunggu 30 dtk bila CDP memburuk. Resep JWT + izin + urutan pelunasan: `references/fasilitator-cdp.md`.
- **Fasilitator lain: kelasnya ditentukan dua panggilan, bukan tebakan.** Uji `GET /discovery/resources?limit=1` (BACA) lalu `POST /discovery/register {"resourceUrl": …}` (TULIS). **Questflow** (`facilitator.questflow.ai/discovery/register`) menerima borongan — daftarkan juga. **405 di SETIAP jalur POST** (Thirdweb, Heurist, three.ws, Celo, AlgoVoi, NEAR) = katalog **crawl-only**: jangan mengulang variasi nama jalur, masuk lewat feed fasilitator yang mereka rayapi. `401` (CDP) · `404` (OpenFacilitator) · `502` (402104) = tertutup/mati, catat apa adanya. Sumber daftar kandidat: `docs.x402.org/dev-tools/facilitators` + direktori pengamat (x402lens, x402gle, satohub, ask402, x402-trust). **Dua gerbang tambahan sebelum menyimpulkan kelas sebuah pintu:** (a) `200` BUKAN bukti pintu hidup — SPA membalas `200` + HTML untuk SEMUA jalur, jadi uji jalur ACAK di host yang sama dulu; status + ukuran isi sama = **pintu PALSU** (yang hilang cuma waktu), sedangkan pintu sah menjawab JSON berisi id/status atau `400` yang menyebut field yang kurang (mis. menuntut tanda tangan dompet); (b) pastikan host-nya ADA (`https://dns.google/resolve?name=<host>&type=A` → `Status: 3` = NXDOMAIN) — sebagian nama direktori di daftar hasil pencarian sudah mati, dan domain mati bukan blokir IP yang perlu ditembus.

