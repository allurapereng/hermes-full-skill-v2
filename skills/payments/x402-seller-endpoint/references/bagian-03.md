## Pola diferensiasi yang terbukti jalan

1. **BUNDEL** (`bundle.php`): satu pembayaran ($0,008) menjawab 2-4 produk sekaligus lewat `parts=slug?query|slug?query`, plus aritmetika "terpisah $0,009 vs bundel $0,008 → hemat $0,001" yang dilihat pembeli. Terbukti: `parts_answered: 3`, satu tx, ±2,3 dtk. Wajib: daftar putih slug (tanpa itu endpoint jadi SSRF) + jalur-dalam supaya saudaranya tak menuntut bayar kedua.
2. **KATALOG GRATIS** (`katalog.html` + `katalog.json`): seluruh produk + harga + perintah curl, dibangun dari manifest LIVE. Permukaan penemuan untuk manusia & crawler yang tak dimiliki pesaing.

### Jalur-dalam (kunci internal) — pelajaran keras

Bundel memanggil endpoint saudaranya; kalau saudaranya menuntut bayar, bundel tampak berhasil tapi
`parts_answered: 0`. Dua bentuk yang GAGAL: (a) panggilan loopback `http://127.0.0.1/...` mendarat di vhost
dengan `open_basedir` berbeda sehingga berkas kunci 0600 tak terbaca; (b) `include` saudara dalam satu
proses — `exit` di jalur galat membunuh seluruh permintaan. Yang BERHASIL: pagar berbasis KUNCI (48 hex,
berkas 0600 di luar docroot, tak pernah masuk manifest/git) + header `x-dalam`, tiap pemakaian dicatat ke
corong (`x402_catat('dalam', ...)`). Kunci salah tetap 402 (terbukti). Rincian audit: `references/audit-mppscan-dan-bazaar.md`.

## STRATEGI HARGA — diukur, bukan dikira

Korpus 51.155 endpoint: kelas keamanan/verdict p10 $0,002 · p25 $0,002 · median $0,005 · p75 $0,020.
**Pemimpin pasar (1,83 juta panggilan) menjual $0,020**; `api-xpay` menjual $0,005 untuk ping/uuid/random/time
dan mendapat **153.000 panggilan masing-masing** ⇒ **harga bukan penghambat, penemuan yang menghambat**.
Fasilitator **tidak memotong** (diukur: penjual menerima penuh $0,001).

Aturan yang dipakai sekarang — **dua tingkat, diposisikan ke persentil, bukan ke selera**:
**$0,003 standar** (di bawah p25 pasar; terukur p25 $0,0040, median $0,0100, p90 $0,3500 dari ~2.800 harga
terdaftar) dan **$0,005 untuk rute berat** (multichain, bundle, verdict) = setengah median. Jangan pernah di bawah
$0,003: di bawah itu harga berhenti jadi sinyal layanan dan yang datang scraper. Jalankan `audit_harga.py` untuk
membandingkan ulang dengan korpus; p25/median tiap kelas BEDA — jangan menaruh harga dari perasaan.

**Gas bukan penghambat, jadi jangan menaikkan harga untuk menutupnya.** Terukur: settlement MASUK tidak memakan
biaya kita sama sekali (pembeli menandatangani dan membayar gas, ~$0,00085/tx), dan satu-satunya biaya on-chain
kita adalah transfer KELUAR (~$0,0008/tx) → 30 transfer/bulan ≈ $0,024 ≈ **8 penjualan/bulan @$0,003**. Kalau
pendapatan tertinggal, perbaiki PENEMUAN, bukan harga. Resep sapuan gas + ledger (potongan `eth_getLogs`,
`gasUsed × effectiveGasPrice`, label `buyer|ours|facilitator relay`), halaman merchant/facilitator/harga dengan
kalkulator impas, dan jebakan sitemap/nav yang menyertainya: `references/ekonomi-gas-dan-halaman-pasar.md`.

Kelas cacat keluaran kosong (json_encode gagal pada byte UTF-8 tak sah) dan cara mendiagnosisnya:
`references/cacat-json-utf8.md`.

Detail kecepatan, deploy, dan HTTP/3 (angka 20-node, jebakan nginx.org, opcache, `Vary: *`) ada di
`references/kecepatan-nginx-http3.md`.

## JEBAKAN ALAT (mahal pelajarannya)

1. Harness uji yang **memotong badan jawaban (4000 char)** membuat SEMUA verifikasi palsu-gagal
   (`Unterminated string`). Jangan memotong `body`; cetak cuplikan saja.
2. **Saldo dompet pembeli habis tampak seperti "produk gagal"** — fasilitator membalas
   `verification_failed` bila saldo < harga. Pagar wajib: baca saldo pembeli dulu, berhenti dengan pesan
   jelas, jangan melaporkan kegagalan produk.
3. Nama parameter uji: ambil dari **tantangan 402 endpoint itu sendiri** (`extensions.bazaar.info.input.queryParams`);
   nilainya dari peta nama→nilai (verdict memakai `address` bukan `token`; imagestats butuh URL GAMBAR bukan HTML).
4. **Data di tingkat atas ≠ data hilang**, tapi tetap cacat mutu: 3 dari 36 produk mengembalikan data tanpa
   kunci `result` sementara 33 memakainya ⇒ cerminkan ke `result` juga.
5. Endpoint yang butuh parameter **wajib mengiklankannya** di `x402_gate(..., array('param'))`; kalau tidak,
   agen tak mungkin tahu harus mengirim apa (ditemukan di wallet & rpcfleet).
6. **Nama DAN tipe medan balasan tak dikenal: cetak `type(v).__name__` per kunci dulu, jangan menebak dari nama.**
   Respons yang bentuknya belum pernah dilihat (endpoint ekor/log, API pintu baru) sering punya tiga medan bersaudara
   dengan tipe berbeda — satu daftar baris, satu bilangan hitung, satu boolean penanda — dan menebak yang salah
   melempar galat runtime (`'bool' object is not iterable`) yang mudah disalahartikan sebagai "API rusak".
   Satu panggilan `for k,v in d.items(): print(k, type(v).__name__)` menghemat dua iterasi buta, dan hasilnya sekaligus
   mendokumentasikan kontrak balasan untuk pemantau berikutnya.
7. **Generator yang ditulis lewat heredoc: jangan menaruh escape `\n` di dalam literal string.** Shell/python heredoc
   mengeksekusi escape itu saat MENULIS berkas, sehingga kode hasil generate berisi baris baru nyata di tengah string
   dan gagal `SyntaxError: unterminated string literal` — gejalanya muncul di skrip hasil, bukan di perintah penulisnya.
   Pakai `chr(10)`/`%s` di kode yang dicetak, atau tulis skrip generator dengan `write_file` (bukan heredoc). Sebelum
   menambal HTML hasil generate, cari dulu penanda penggantinya di berkas nyata: generator yang mencetak tag tanpa
   spasi/newline (`</div><h2>…`) tidak cocok dengan penanda `</div>\n<h2>…`, dan `str.replace` yang tidak menemukan
   apa pun tidak memberi galat — chip/tautan baru hilang senyap.
8. **Literal JSON di dalam f-string Python memutus generator halaman**: `{"accepts":[{"amount":"3000"}]}` dibaca
   sebagai format spec → `ValueError: Invalid format specifier`. Simpan blok kode/curl itu sebagai konstanta string
   terpisah lalu sisipkan dengan `{PRE1}` (atau gandakan kurungnya). Gejalanya muncul sebagai satu baris "desain
   gagal: …" di tengah keluaran pipeline — mudah diabaikan kalau pemanggil membungkus generator dalam `try/except`,
   dan halaman lama tetap tersaji sehingga tampak tidak ada yang rusak.

## AKUISISI: sampel gratis + label harga (meniru apa yang terbukti di pasar)

- **Sampel gratis di deskripsi**: penjual teratas pasar menaruh `Free sample: <url>` di deskripsinya.
  Cara murah & jujur: bayar SATU panggilan per produk, simpan **hanya bagian `result`** ke
  `/x402/demo/<slug>.json` (bertanda `_demo`, waktu tangkap, harga, catatan "jawaban NYATA yang direkam"),
  lalu sisipkan ke deskripsi manifest: `Price $X per call (cheapest tier…) · Free sample: <url>`.
  Berkas contoh GRATIS (200 tanpa bayar) dan berfungsi sebagai corong: 46 produk, 47 berkas.
- **Label harga ditulis di deskripsi**, bukan hanya di `accepts[0].amount`: katalog banyak yang hanya
  menampilkan deskripsi, dan posisi "termurah + skema bersih" harus terbaca mata serta crawler.
- Jalankan `tangkap_demo.py` (sekaligus audit ujung-ke-ujung), `pasang_label.py`, lalu registrasi ulang.
- **Pintu coba-gratis yang HIDUP mengalahkan berkas demo statis.** Satu rute (`coba.php?tool=<slug>`) yang meneruskan
  ke alat asli lewat jalur-dalam, dibatasi **1 panggilan/IP/jam** (berkas cache per-IP), membalas data NYATA +
  `paid_url` + `price_usd`, dan panggilan kedua `429` dengan `retry_after_s`. Daftarkan sebagai resource GRATIS
  (`accepts: []`) di manifest supaya pengindeks melihatnya sebagai pintu masuk. Ini mengubah pengunjuk yang tak pernah
  membayar menjadi pengguna yang sudah melihat mutu jawaban; berkas `demo/*.json` hanya membuktikan "ada jawaban",
  tidak membuktikan "jawaban untuk PERTANYAAN pembeli".

## DUA JEBAKAN YANG MEMBUAT METRIK BOHONG

1. **Corong tumbuh melewati 1 MB** ⇒ alat baca panel (cPanel UAPI `get_file_content`) menolak berkas dan
   pembacaan mengembalikan pesan galat, bukan data — sempat terbaca "0 entri". Solusi: kirim **`logtail.php`**
   (ber-kunci jalur-dalam, hanya berkas di `/home/databotm/logs`, `?f=&n=2000`, opsi `putar=1`).
2. **Derau internal menenggelamkan pembeli**: dari 1.999 baris terakhir, 1.808 adalah probe — 735 dari tepi
   kita sendiri (`mpp-front-vercel`), 258 pembeli-uji, 101 audit; yang benar-benar luar hanya PayAI-Bazaar
   229 + python-httpx 75, dan 180 pembayaran semuanya dari dompet sendiri. **Tandai `internal: true`** di
   `x402_catat` berdasarkan UA supaya laporan tidak pernah lagi menghitung diri sendiri.
3. **Kelas cacat `result` yang lebih luas**: bukan 3 produk tapi **11 dari 46** mengembalikan data di
   tingkat atas tanpa kunci `result` (onchain, polymarket, gas, paid, directory-delta, guard, wallet,
   rpcfleet + bestroute, rpc, safety). Cermatkan ke `result`; untuk yang memakai penutup (`$balas`) atau
   `json_encode($x, JSON_UNESCAPED_SLASHES)` sisipkan di dalam penutup, bukan di echo terakhir.

## Kuota pintu: jangan disiasati dengan akun ganda

- **Kuota submit bukan hambatan nyata** — bukti terukur: `GET /v1/seller-record?wallet=<payTo>` menunjukkan **31 endpoint `live`/`payable_now` padahal hanya 19 yang disubmit manual**; sisanya masuk SENDIRI dari katalog fasilitator. Jadi jangan habiskan waktu mengejar kuota.
- **Membuat banyak akun/wallet untuk menembus kuota per-klien = kerugian bersih**: identitas seller + wallet `payTo` + riwayat delivery itulah aset yang mendatangkan pembeli; pelanggaran syarat layanan mencabut SEMUA listing sekaligus. Dan bila kunci klien adalah origin/wallet, akun tambahan tetap klien yang sama (hasil nol). Perlakukan `payTo` sebagai satu identitas dagang yang dijaga.
- Yang memang menaikkan pendapatan: menambah PINTU (tiap pintu punya kuota sendiri), menggabungkan banyak rantai dalam satu rute (12–44x panggilan), membungkus rute sebagai toolkit MCP, dan kelas bernilai tinggi (verdict ~$0,02/panggilan).
- Verifikasi cepat: `GET /v1/free/endpoints?...` bisa balas **429** bila dipanggil bertubi — beri jeda, jangan simpulkan pintunya mati.

## Peringkat dinilai mesin: naikkan komponen yang lemah, di gerbang BERSAMA

Direktori besar menilai endpoint per komponen, bukan satu angka. Pecahan yang terukur (mis. Settled):
`liveness` 40 (paling mudah penuh) · `schema` · `latency` · `activity` · `delivery`.

- **`schema` dikendalikan `extensions.bazaar.info`**, bukan `outputSchema` saja: sertakan
  `input{type:'http',method:'GET',queryParams:[{name,in,required,schema}],schema:{type:'object',properties}}`
  DAN `output`. Endpoint yang hanya mengirim `outputSchema` tertahan di schema 8/40; yang menyertakan queryParams
  naik ke 15/40 — beda peringkat biasanya karena bentuk quote, bukan mutu data.
- **Pasang blok itu di pustaka gerbang BERSAMA**, bukan per berkas: satu `x402_bazaar($params,$out)` yang dipanggil
  `x402_req()` menaikkan schema SEMUA endpoint sekaligus dan mencegah endpoint baru tertinggal. Kirim daftar
  `queryParams` tiap endpoint lewat argumen tambahan `x402_gate()`.
- **`delivery` hanya naik dari pembelian pihak KETIGA** — komponen yang mengikat dan tak bisa dipalsukan dengan uji
  sendiri. Anggap grade A syarat masuk daftar, bukan target akhir.

## Latensi: pisahkan jalur data dari gerbang bayar

- **Batas keras jalur data: 5 detik.** Pembeli agen memasang timeout sendiri (satu kanal menolak >5 dtk dan membalas
  520 "you were not charged"); rute yang lebih lambat dari itu praktis tidak terbeli walau datanya benar. Ukur SEMUA
  rute sekaligus (`uji_lewat_proxy.py` → median/p90/maks) dan turunkan timeout per-sumber, bukan menambah cache dulu:
  terbukti `rssharvest` 12,7 → 4,9 dtk dan `ip` 6,2 → 1,2 dtk hanya dengan memangkas `CURLOPT_TIMEOUT` sumber
  (20 → 6–8 dtk) — bukan dengan menulis ulang logika.

- `x402_gate()` verify+settle ke fasilitator memakan **~2–3 dtk sendiri** (round-trip HTTPS), di luar kendali kita —
  jadi waktu satu panggilan BERBAYAR end-to-end selalu ≈ gerbang + jalur data; jangan jadikan itu metrik latensi kita.
- Ukur dan laporkan **latensi jalur data sendiri** (mulai tepat SEBELUM blok cache/analisa): taruh `$T_ANALISA`
  setelah gate, laporkan `latency_ms` (data) + `gate_ms` (overhead bayar) terpisah di `meta`.
- Verdict dari model (gateway River, DeepSeek-V4.1-Flash) punya lantai **TTFT ~0,9–1,0 dtk**; verdict 2–4 kalimat
  ≈ **1,5–2,0 dtk** dan **tidak turun** walau `max_tokens`/jumlah kalimat dipangkas. Jadi jalur data DINGIN sering
  >1,5 dtk; **hanya cache** (mis. 60 dtk per alamat) yang membuat panggilan ulang <1,5 dtk. Optimalkan fetch dengan
  `curl_multi` (paralel, timeout 6 dtk/sumber) — sumber biasanya total <150 ms, model yang memakan waktu.
- Cache-lah **hasil analisa** (fetch+skor+verdict), bukan seluruh respons: tiap panggilan berbayar tetap dapat
  receipt settle sendiri sementara model tak dipanggil ulang.
- Pisahkan fungsi analisa ke `safety-lib.php` (tanpa output) supaya skrip ukur internal bisa `require`-nya **tanpa**
  melewati gerbang 402 — tool ukur sementara dihapus setelah dipakai.
- Skrip bantu apa pun TANPA `Cache-Control: no-store` akan **dicache CDN** (respons GET berbeda-beda tapi angka
  identik persis = tanda cache). Selalu tambahkan `?n=<acak>` per panggilan saat mengukur, atau kirim `no-store`.
- Wallet uji yang saldonya < harga akan balas `verification_failed` (bukan pesan "saldo kurang"). Cek saldo USDC
  tepat sebelum uji berbayar; isi ulang wallet uji **tanpa gas** dengan menandatangani `TransferWithAuthorization`
  EIP-3009 dari wallet bersaldo (payTo) ke wallet uji, lalu `POST` payload itu ke `<fasilitator>/settle`
  (fasilitator yang mengirim tx + bayar gas). Uang pindah antar wallet sendiri = biaya uji, bukan pendapatan.

## Kecepatan: ukur dulu, karena yang menang cuma tiga hal

Pertanyaan "bagaimana membuat lebih cepat" dijawab angka, bukan feeling. Ukur terpisah: `curl -w '%{time_appconnect} %{time_starttransfer} %{time_total}'`.
Pada origin VPS terukur TLS 33,4 ms · TTFB 33,9 ms · total 34,0 ms ⇒ kerja aplikasi hanya **0,4–0,6 ms**, dan halaman statis
loopback 0,47 ms. Artinya 99% waktu = handshake + RTT: menambah CPU/RAM atau menulis ulang PHP tidak akan menolong.

- **TLS session cache + tickets + `ssl_early_data on`** = pengungkit terbesar: handshake dingin 221 ms → **35 ms** pada
  panggilan kedua (6,3×). Aktifkan juga `keepalive_timeout 75s`, `keepalive_requests 1000`, `tcp_nodelay`.
- **gzip JSON/HTML** (level 5): delta 311.687 → 55.600 B (−82%), openapi 113.360 → 16.063 B (−86%), beranda 69.396 →
  18.998 B (−73%). Tanpa gzip, sebagian besar waktu pembeli habis memindahkan byte yang tidak perlu.
- **Cache header hanya untuk berkas statis/manifest** (openapi 3600 s, delta 300 s, `p/ server/ merchant/ facilitator/` 1 jam);
  balasan PHP berbayar WAJIB tetap `no-store` supaya angka/harga tidak pernah basi.
- OPcache produksi (`validate_timestamps=0`, 192 MB, JIT 64 MB, realpath 600 s) itu gratis dan benar, tapi efeknya kecil
  dibanding jaringan — jangan mengukur "perbaikan kecepatan" dari situ.
- **Jangan buang waktu pada microcache 402 di nginx.** Balasan berbayar membawa `Vary: *` + `Set-Cookie` sehingga nginx
  menolak menyimpannya (`x-cache: MISS` selamanya), dan kalaupun tersimpan penghematannya <1 ms karena aplikasi sudah 0,4 ms.
- **Sesudah mengubah `location`/`add_header`, verifikasi header LIVE** (bukan `nginx -T` saja); kalau masih nilai lama,
  `systemctl restart nginx` — reload pernah tidak menerapkan blok baru sehingga semua uji tetap `no-store`.
- Sisa jalan semuanya jaringan: pindahkan host ke origin (hosting 1,3–1,8 s vs 0,036–0,065 s), HTTP/3/QUIC di depan,
  atau edge anycast. Itu keputusan pemilik domain, bukan tambalan PHP.

## Kecepatan: ukur LANTAI host dulu, baru menyalahkan aplikasi

Sebelum mengubah kode/latensi, ukur **berkas statis** di host yang sama (`/index.html`, `/robots.txt`) dan RTT-nya.
Terukur pada satu hosting bersama: `ping` 270–275 ms, `index.html` 786–1.394 ms, `robots.txt` 786 ms — sementara
origin VPS 0,055 ms dan rute 402 selesai **21–65 ms**. Seluruh selisih berasal dari jaringan + PHP hosting, bukan
endpoint; menambah cache/proxy di atas lantai itu hanya memindahkan beberapa ratus milidetik. Konsekuensi yang wajib
disampaikan apa adanya: **nama domain + kecepatan hanya bisa bersamaan bila A record menunjuk origin**; kalau pemilik
menolak memindahkan DNS, tulis angka lantainya dan biarkan ia memutuskan, jangan menjanjikan "dipercepat" lewat
menambah lapisan.

Angka, config, dan urutan pengukuran: `references/arsitektur-origin-dan-cermin.md`.

## Lapangan kembar: MPP (Tempo + Stripe) — kolam pembeli berbeda

x402 bukan satu-satunya kanal bermodel sama. **MPP (Machine Payments Protocol, Stripe + Tempo)** memakai pola identik
(HTTP 402 per panggilan, tanpa akun/API key) dengan kolam pembeli BERBEDA (Tempo Wallet, Privy, AgentCash 300+ API,
Stripe Link) dan direktori sendiri: **MPPScan** (`mppscan.com/register`, gratis, verifikasi via SIWX) +
**MPP Services** (`mpp.dev/services`, dibaca agen lewat MCP `mpp.dev/mcp/services`).

- Penjual yang sudah x402 tinggal menambah cabang MPP — bukan membangun produk baru.
- **Pelunasan MPP tidak terhalang DANA dan tidak butuh menandatangani apa pun.** `draft-tempo-charge` menyatakan bila
  `feePayer` false/omitted, **KLIEN** yang menyiapkan dan membayar fee (token USD TIP-20). Ada dua mode: *pull*
  (`type:"transaction"`, klien menandatangani lalu SERVER menyiarkan) dan *push* (`type:"hash"`, **KLIEN** menyiarkan
  sendiri lalu server hanya MEMBACA rantai). Pilih **push** untuk penjual: tanpa gas, tanpa tanda tangan, tanpa risiko.
  Jangan menunda cabang MPP dengan alasan "dompet belum punya gas" — penghalangnya kode, bukan dana.
- **Keccak-256 tidak ada di PHP.** `hash('sha3-256')` di PHP itu NIST SHA3, beda fungsi dari Keccak Ethereum → jangan
  menaruh perhitungan memo di skrip hosting. Taruh verifikasi di tempat yang punya Keccak asli (Node + `ethers` di
  tepi, atau Python `eth_utils` di VPS); PHP cukup memverifikasi HMAC-SHA256 (`hash_hmac`) atas bukti yang dikirim
  tepi, lalu menyajikan data. Crypto yang tidak bisa dilakukan hosting dipisah dari data yang disajikan hosting.
- **Kuotasi `request` diturunkan dari body 402 endpoint itu SENDIRI** (`accepts[0].maxAmountRequired` +
  `accepts[0].payTo`), bukan dari angka yang diketik ulang: satu sumber kebenaran, dan harga tiap rute ikut otomatis.
  `amount` memakai satuan atomik token (6 desimal), sama seperti `maxAmountRequired`.
- **Uji gerbang tanpa uang:** kirim credential dengan hash karangan → harus `402` + `error="transaksi tidak ditemukan
  di Tempo"`. Balasan itu membuktikan jalur verifikasi benar-benar menembus RPC (bukan 500 dan bukan menerima apa
  saja), dan bisa dijalankan kapan saja tanpa saldo.
- **Ukur kolamnya sebelum berinvestasi.** API baca MPPScan (ter-gate SIWX) memuat `GET /api/mpp/stats` dan
  `GET /api/mpp/activity?limit=100`. Angka yang tercatat: ~100 rb transaksi, volume total ~$1,7 rb, ~3.100 pengirim,
  hanya ~117 penerima, 5 origin teratas = 91% volume, median per origin ~$37 seumur hidup. MPP = kanal PENEMUAN
  kedua, bukan sumber uang utama; jangan bangun cabang ini dengan asumsi pasar besar.
- **Jebakan hosting yang mengikat:** PHP di LiteSpeed/DomaiNesia menaikkan `402` jadi `401` saat header
  `WWW-Authenticate` dikirim (diuji ulang 2026-12-15), padahal MPP mensyaratkan header itu → MPP harus dilayani
  lewat **tepi** (Cloudflare Worker yang menambahkan header pada balasan 402; sudah terbukti `HTTP/2 402` +
  `www-authenticate: Payment realm="…", method="tempo"`). Realm = origin publik yang dipanggil agen.
- **Validator resmi sebelum menyebut siap:** `npx -y @agentcash/discovery@latest discover <origin>` lalu `check`.
  Baseline kita: `x-payment-info` KOSONG di seluruh path → `L2_NO_PAID_ROUTES` + 17× `L2/L3_AUTH_MODE_MISSING` +
  `L4_GUIDANCE_MISSING`. `price.amount` = desimal USD; `accepts[].amount` runtime = satuan atomik token.
- **Registrasi MPPScan = SIWX (EIP-191 Base), bukan bayar**: 402 → `extensions["sign-in-with-x"].info` → balas header
  `SIGN-IN-WITH-X` berisi **base64(JSON)**, tanda tangan atas pesan CAIP-122 (newline di ujung WAJIB). **Nonce sekali
  pakai dan ikut hangus walau tanda tangan salah** → tarik challenge BARU tiap percobaan (kalau tidak, `siwx_nonce_used`
  mudah salah dibaca sebagai "berhasil"). Alat: `/root/mpp-front/siwx_daftar.py`.
- **Gate keras dari panduannya sendiri:** listing = publik dan akan dipanggil+dibayar agen → jangan daftar sebelum
  implementasi live di origin final, `discover`/`check` lulus, DAN pemilik menyetujui origin itu eksplisit.
  "Kerjakan otomatis" bukan izin menerbitkan listing.
- **Tepi harus PERMANEN, dan host tepinya bisa diganti.** `deploy --temporary` cuma 60 menit; akun Cloudflare yang
  belum punya subdomain `workers.dev` (10039; dashboard pun menolak nama apa pun) tidak bisa dipakai → pindah ke tepi
  lain yang memberi URL tetap tanpa langkah subdomain (Vercel dengan token dari berkas 0600). Jangan berputar-putar
  mengganti-ganti nama subdomain: beberapa nama berbeda ditolak dengan pesan sama = blokir tingkat akun, bukan bentrok.
- **Validator bilang `OPENAPI_NOT_FOUND` di tepi → periksa dulu apakah `/openapi.json` masih disajikan sebagai BERKAS
  STATIS.** Rewrite catch-all (`routes: /(.*)`) menelan berkas statis sehingga spec tak terbaca walau `curl` menjawab
  200 `application/json`; `servers[0].url` yang menunjuk origin hosting sudah diuji dan TERBUKTI BUKAN penyebabnya.
  Obat: `rewrites` sempit (hanya prefix yang diproksi) + `openapi.json` sebagai berkas statis di akar proyek.
- **Entri `mpp` di `x-payment-info.protocols` adalah syarat TEKNIS audit sekaligus janji PUBLIK.** Terukur A/B pada
  origin yang sama: ada rute berbayar tanpa entri `mpp` → audit MENGGANTUNG ~30 dtk lalu `500` (batas fungsi
  serverless mereka); dengan entri `mpp` → `200` dalam ~5 dtk dan audit per endpoint lengkap. Karena itu jangan
  memasangnya diam-diam hanya untuk melancarkan audit: keputusan memasang entri `mpp` = keputusan menerbitkan
  listing, dan listing butuh persetujuan pemilik origin secara eksplisit. Sesudah disetujui, registrasi bisa tuntas
  (`registered 17 / failed 0 / total 17`). Pelunasan MPP mode *push* sudah TERBUKTI bekerja end-to-end
  (402 → bayar TIP-20 di Tempo → `200` + data + baris corong `fasilitator: mpp-tempo`). Tapi urutannya mengikat:
  pasang kode VERIFIKASI lebih dulu, baru terbitkan `request` — challenge yang menyebut kuotasi tanpa verifikasi
  = janji yang tidak bisa ditagih.
- **Challenge MPP harus lengkap, bukan sekadar ada.** `realm`+`method`+`intent` saja ditolak dengan
  `MPP_CHALLENGE_ID_MISSING` / `EXPIRES_MISSING` / `REQUEST_MISSING`. Menambahkan `id` + `expires` MENGHAPUS dua kode
  pertama — terukur pada registrasi berikutnya: temuan turun dari `6 kode × 16 endpoint` jadi `4 kode × 16`, dengan
  `registered 17 / failed 0`. Bentuk `request` BUKAN JWT (dugaan lama yang salah): audit MPPScan sendiri menyebut
  `base64url({"currency":"…","amount":"…","recipient":"…"})`. **`REALM_MISMATCH` bersifat FATAL**: realm harus
  sama dengan host origin yang didaftarkan; satu-satunya jalan aman = proxy tepi MEMBUAT realm-nya sendiri dari
  `req.headers.host`, bukan mewarisi realm origin backend.
- **Registrasi dianggap selesai hanya bila terbukti di indeks.** Respons `/api/mpp/register` berupa NDJSON
  (progres + audit per endpoint + baris `error`) — baca sampai EOF, periksa baris `error`, lalu verifikasi ke
  `GET https://mppscan.com/api/mpp/services?limit=100` (ter-gate SIWX, ada `pagination`). Balasan `200` saja bukan bukti.
- Detail lengkap (pohon keputusan, kontrak penemuan, format SIWX, urutan kerja): `references/mpp-dan-tempo.md`.
- Resep pelunasan *push* langkah-demi-langkah (memo 32 byte, decoder `transferWithMemo`, jembatan HMAC ke origin
  PHP, dan enam jebakan yang memakan waktu): `references/pelunasan-mpp-tempo.md`.
- Menghitung PEMASUKAN nyata dari rantai, memisahkan pembeli luar dari uji-diri, dan memasang pemantau yang hanya
  berbunyi saat ada uang masuk BARU: `references/akuntansi-pendapatan-dan-pemantau.md`.
- **Alat tetap skill ini** (pakai langsung, jangan tulis ulang tiap sesi):
  `scripts/cek_discovery.sh <origin>` (validator resmi + ringkasan temuan) ·
  `scripts/deploy_tepi_vercel.sh [dir] [url]` (deploy tepi + bukti 402 & header + cek permukaan penemuan) ·
  `scripts/tepi_proxy_vercel.js` (proxy tepi kanonik: `WWW-Authenticate` pada 402 dengan **realm dibaca dari `req.headers.host`** + `id` + `expires`, jangan lewatkan berkas statis ke rewrite) ·
  `scripts/gen_openapi.py [--terbit]` (rakit openapi discovery; harga diambil dari body 402 nyata tiap rute) ·
  `scripts/siwx_mppscan.py <origin>` (tanda tangan SIWX + daftar + baca NDJSON sampai EOF + VERIFIKASI ke indeks publik; kunci wallet dari env `SIWX_KEY_FILE`) ·
  `scripts/mpp_memo_verifikasi.py [--sapa|--cek <realm> <id> <memo>|--tx <hash>]` (memo atribusi 32 byte + decoder TIP-20 `transferWithMemo`, dengan self-test terhadap vektor RESMI draft-tempo-charge).
- **Dua akar kegagalan yang sudah ditemukan dan jangan diulang:** (a) akun Cloudflare bisa **diblokir dari
  workers.dev** (`error 10039 — contact abusereply`) sehingga empat nama pun gagal didaftarkan — itu blokir akun,
  bukan bentrok nama, dan tepi harus pindah host (Vercel memberi URL https permanen tanpa pendaftaran subdomain);
  (b) **catch-all `routes` menelan penyajian berkas statis** sehingga `/openapi.json` tak terbaca validator
  (gejala: `OPENAPI_NOT_FOUND` padahal `curl` balas 200 JSON) — pakai `rewrites` terarah ke prefix yang butuh proxy saja.

## Penemuan = kontrak, bukan manifest saja

Sebelum menambah rute atau menaikkan harga, penuhi kontrak discovery pemeriksa: **`/openapi.json` di AKAR origin**
adalah sumber utama (manifest hanya cadangan), tiap operasi berbayar wajib punya
`x-payment-info {price{mode,currency,amount}, protocols:[{x402:{}}]}` + `responses.402`, tiap rute gratis wajib
bertanda `security: []`, dan `info.x-guidance` + `info.contact.email` wajib ada. Tanpa itu rute ber-402 yang benar
pun dicatat `No Payment Modes Detected` dan tidak pernah dianggap berbayar. Dua skala uang: OpenAPI memakai
**dolar desimal**, runtime `accepts[].amount` memakai **atomik** (USDC 6 desimal). Dan gerbang 402 wajib dieksekusi
SEBELUM validasi parameter — kalau tidak, pemeriksa mencatat `Expected 402, got 400`.
Kontrak lengkap, kode gagal, dan skrip audit diri: `references/discovery-openapi-dan-registri.md`.

**Registri x402scan didaftari lewat SIWX, bukan formulir.** `POST /api/x402/registry/register-origin {origin}` tanpa
header membalas 402 yang MEMUAT spesifikasinya sendiri di `extensions["sign-in-with-x"].info` (domain, uri, version,
chainId `eip155:8453`, type `eip191`, nonce, issuedAt, expirationTime). Balas dengan header `SIGN-IN-WITH-X` berisi
**base64(JSON)** — JSON polos dijawab `siwx_malformed` — memuat field info itu + `address` + `signature` EIP-191 atas
pesan CAIP-122. Nonce sekali pakai: tarik challenge baru tiap percobaan. Jawaban sukses memberi hitungan yang WAJIB
dibaca: `registered` (rute berbayar diterima), `public`, `failed`, `skipped`, `deprecated`. `skipped`+`deprecated`
besar = spec memuat path hantu/duplikat (mis. `/x402/demo/*`, dua prefix untuk rute yang sama) → bangun ulang spec dari
katalog, daftar ulang, dan baru nilai hasilnya. Resep + bentuk payload: `references/discovery-openapi-dan-registri.md`.

**Daftarkan tiap RESOURCE, bukan cuma origin** (`POST /api/x402/registry/register {url}`): origin yang terdaftar tidak
membuat rute ikut terindeks satu per satu. Nonce SIWX sekali pakai per request → satu resource = satu tantangan baru
(dua round-trip), dan sekuensial ≈13 dtk/resource. Jalankan **4 worker paralel** (64 resource ≈4 menit), lalu ulangi
SEKUENSIAL yang gagal `siwx_invalid_signature` (transien, lolos di percobaan kedua). Endpoint baca-balik
`/api/x402/registry/origin?url=` **berbayar** (402 badan kosong) → bukti jumlah = URL unik ber-`ok` di jsonl lokal
dibandingkan jumlah slug katalog, **dan halaman `/server/<host>` yang 200 — tetapi halaman direktori itu dirender klien**: HTML-nya memuat nama host tetapi nol nama rute, jadi `grep verdict.php` yang kosong BUKAN bukti "tidak terdaftar" — bukti sah adalah hitungan dari respons registri (`registered`/`failed`/`skipped`) dihitung terhadap slug katalog, dan endpoint baca-balik mereka berbayar (402). Skrip siap pakai: `scripts/siwx_registry.py` (origin + seluruh resource, nonce baru per permintaan, 4 worker, retry `siwx_invalid_signature`, menulis jsonl). Sebelum menyusun spec, uji SETIAP slug
dan hanya pertahankan `200`/`402`: satu entri katalog yang berkasnya tidak ada (berkas statis yang dijual sebagai
produk) selalu gagal daftar, menaikkan `skipped`, dan menampilkan rute mati.

**Halaman server sendiri = mesin trafik, dan harus ikut pipeline perapian.** Terbitkan `/p/<slug>.html` per alat,
`/server/<host>.html` + `/server/index.html`, `sitemap.xml`, `robots.txt` dari katalog yang sama (harga + latensi
terukur + `curl` siap tempel). Kalau perapian dijalankan timer systemd, `ExecStartPost` bawaan biasanya hanya
menyalin berkas indeks sehingga halaman baru TIDAK pernah sampai ke docroot — tambahkan drop-in yang menyalin
direktori `p/` dan `server/`, lalu buktikan dengan `systemctl restart` + `Result=success` dan hitung `<tr>` di halaman
server (harus = jumlah alat + 1 header).

**Beranda katalog punya aturan sendiri** (agent-first, bukan brosur): fakta yang dicari agen di atas lipatan
(jumlah alat, harga, median latensi, tautan manifest), blok `curl` 402→bayar→JSON, tiga klaim yang bisa diperiksa,
baru katalog. Satu berkas tanpa aset luar, satu gradien aksen di atas near-black, dan **kontras dihitung, bukan
dikira**: hitung rasio WCAG tiap pasangan teks/latar dari nilai hex lewat skrip dan tolak yang <4,5:1 (terukur:
lede 11,0 · muted 9,4 · dim 5,9 · komentar kode 6,7 · aksen 9,4–10,5). Pola lengkapnya + aturan cermin subfolder:
`references/arsitektur-origin-dan-cermin.md`.

Saat harga berubah, selaraskan EMPAT permukaan sekaligus — `accepts` runtime, deskripsi (banyak pembeli hanya
membaca deskripsi), openapi `price.amount`, dan katalog/manifest. Deskripsi yang masih menyebut harga lama membuat
pembeli melihat angka yang tidak akan ditagih.

## Verification

- `curl -s -o /dev/null -w '%{http_code}' https://<host>/x402/paid.php` → `402`.
- `npx -y @agentcash/discovery@latest discover <origin>` → 0 warning auth-mode bila metadata discovery sudah lengkap.
- Lewat tepi MPP: `curl -sD- -o/dev/null <tepi>/x402/paid.php` → `402` + `www-authenticate` ada.
- Registrasi MPPScan: baca NDJSON sampai EOF dan periksa baris `type:"error"` (mis. `REALM_MISMATCH` menghentikan
  seluruh registrasi di endpoint pertama).
- Terdaftar atau tidak WAJIB dibuktikan lewat `GET /api/mpp/services/<origin_id>` (ter-gate SIWX), dengan
  `origin_id` diambil dari field `origin.id` pada baris `done` respons registrasi — cara ini deterministik.
  Memindai `services?limit=100` + `pagination` pernah memberi **"0 cocok" palsu** padahal listing hidup, jadi
  jangan jadikan sapuan halaman bukti ketiadaan. `200` dari `/api/mpp/register` juga BUKAN bukti listing.
- `curl -s https://<host>/x402/paid.php | jq -r '.accepts[0].asset'` → harus USDC Base yang benar.
- `curl -s -o /dev/null -w '%{http_code}' https://<host>/.well-known/x402.json` → `200`.
- Pembayaran nyata baru sah bila `X-PAYMENT-RESPONSE` memuat `success:true` dan saldo wallet naik on-chain.
- Bukti jalur PEMBELI LUAR wajib memakai wallet KEDUA dengan alamat berbeda. Membayar ke diri sendiri
  (pengirim == penerima) cuma menguji kode, bukan jalur pembeli: danai wallet kedua dari wallet penjual, bayar
  rute lain darinya, lalu tuntut `200` + `payer` = wallet kedua. Setelah itu DAFTARKAN wallet uji itu ke daftar
  wallet-sendiri, kalau tidak pemantau langsung mengabarkan uang masuk palsu.
- Nominal pendapatan dibaca dari RANTAI (log `Transfer` ke wallet kita di tx yang dicatat corong), bukan dari
  catatan aplikasi. Kalau pembacaan gagal, tulis `tidak terbaca` — jangan pernah jatuh jadi `$0`.
- Latensi: panggil alamat yang SAMA dua kali dalam <60 dtk → panggilan kedua `meta.cached=true`, `meta.latency_ms` ≈ 0
  (target <1,5 dtk terpenuhi oleh cache); jalur data dingin dicatat apa adanya (~1,8 dtk untuk verdict model).
- Tata letak origin cepat + cermin, TLS tanpa DNS sendiri (sslip.io + certbot), gerbang ukur-latensi-sebelum-harga,
  dan jebakan dua generator yang saling menimpa: `references/arsitektur-origin-dan-cermin.md`. Di dalamnya juga:
  **502 `upstream sent too big header`** pada rute berbayar (buffer fastcgi 64k ×16 — `32k` masih jebol karena header
  `PAYMENT-REQUIRED` panjang, sementara halaman statis tetap `200`) dan **verifikasi subdomain milik operator**:
  ukur IP + latensi hosting-vs-origin, lalu uji vhost origin lewat `-H 'Host: api.<domain>' http://127.0.0.1/…`
  sebelum DNS dipindah.
- Skema keluaran wajib memuat field mesin yang diminta pembanding: `score_0_100` (int), `verdict_label`,
  `verdict` (bahasa Inggris, ditulis model), `risks[]` (Inggris), `sources[]` dengan `fetched_at`/`latency_ms`.
