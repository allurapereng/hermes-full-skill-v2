# Pitfalls that cost real money

## Pitfalls that cost real money

### Router yang meng-include endpoint: `require` ganda = fatal 500
Satu rute `?tool=` yang memuat `lib-x402.php` lalu `include` endpoint — sementara endpoint itu juga memuat lib — melahirkan
`Cannot redeclare x402_cors()`. Fatal terjadi di bawah gerbang, jadi challenge 402 rute lain tetap sehat dan hanya HEAD
monitor yang melihatnya. Aturan: semua `require` pustaka di berkas endpoint jadi **`require_once`** (jangan pakai guard
`function_exists` di awal lib — fungsi PHP di-hoist saat kompilasi sehingga guard langsung `return` dan `x402_kepala()`
hilang). Uji `GET` **dan** `HEAD` rute router; monitor uptime memakai HEAD dan 500 di situ menurunkan kesehatan listing.

### Manifest harus menunjuk rute yang benar-benar ada
Entri `/delta.json.php` padahal berkasnya `/delta.json` menghasilkan 404 yang tidak terlihat pada audit produk (slug
`delta.json` dianggap produk). Audit penuh harus melewati resource non-`.php` atau memetakan path apa adanya; manifest
yang 404 membuat crawler berhenti di entri itu.

### Audit penuh: resource tanpa contoh parameter bukan cacat
Manifest memuat endpoint yang tidak ada di katalog kurasi (tanpa `params_valid`). Menjalankan uji data untuknya
menghasilkan ratusan "result kosong" palsu. Aturan: periksa gerbang 402 untuk semua resource, jalankan uji data hanya
bila ada contoh parameter; resource `.json` gratis dilewati dari daftar slug `.php`.

### Upstream mati ≠ produk mati: pasang cadangan, jangan biarkan kosong
`export.arxiv.org` (Fastly) bisa tak terjangkau dari VPS walau DNS normal. Bentuk yang bekerja: satu percobaan singkat
(timeout 6 s), lalu fallback ke **Crossref** (`api.crossref.org/works?query=…&rows=N`) dan petakan hasilnya ke bentuk
produk; retry panjang tanpa fallback membuat pembeli menunggu >15 detik. Endpoint yang menjawab `ok:true` dengan
`count:0` adalah sah — audit tidak boleh menghitungnya sebagai cacat. Terima juga **alias parameter
umum** (`max` ⇄ `limit`): pembeli dan audit memakai nama berbeda, dan endpoint yang hanya menerima
satu nama membalas daftar kosong yang mudah disalahartikan sebagai upstream mati.

### A paid call is the only test that counts
A 402 challenge is emitted *before* the rest of the endpoint runs, so any fatal error below the gate is
invisible to the outside world: every scanner keeps seeing "402" and the endpoint looks healthy, while
every real buyer gets HTTP 500 and nothing for their money. Repairing name-level breakage (a mass
rewrite that turned `x402_settle_ringkas()` into `x402settle_summary()`, `x402_angka_usd()` into
`x402number_usd()`, …) is what turned 122 of 141 files from "looks fine" into actually sellable.

Rules from that incident:
1. After ANY edit to an endpoint or to the shared lib, run a paid call through the internal key and
   require HTTP 200 with data. Never sign off on a 402-only check.
2. Scan every endpoint for calls to functions that exist nowhere (file + libs + PHP built-ins) — a
   mass rewrite of prose will also rewrite identifiers.
3. Keep the repair runnable: `perbaiki_endpoint.py` applies the rename map, lints, uploads, then
   paid-tests each endpoint and writes `HASIL-BAYAR-<stamp>.json`.
4. A structured 200 like `{"ok":false,"error":"parameter_text_required"}` is a HEALTHY endpoint —
   distinguish that from a fatal (HTTP 500 / empty body) before reporting failures.

### Audit dulu, sebar kemudian — dan audit tanpa parameter adalah audit palsu

**Setiap `params_valid` harus diturunkan dari pesan galat endpoint itu sendiri, bukan dikarang.** Endpoint menjawab
`{"ok":false,"error":"parameter_domain_required","example":"domain=example.com"}` — baca nama parameter dari
`error` dan nilai contoh dari `example`, ulangi maksimal 4–5 putaran sampai `ok:true`, lalu simpan ke katalog.
Terukur: dari 91 produk, hanya 52 punya contoh sah setelah percobaan pertama; sesudah nilai contoh diturunkan dari
galat tiap rute naik ke **91/91**. Gerbang kelulusan yang dipakai: `terukur_ok ≥ 85/93` dan angka itu diterbitkan
sebagai `/status.json` (per-produk ms/bytes/http) supaya pembeli melihat bukti, bukan janji.

Gerbang sebelum menyebarkan katalog: audit menghasilkan **0 cacat**, bukan "kelihatan 402 semua".
Dua kesalahan yang terukur di sesi nyata:

1. **Audit tanpa parameter contoh melaporkan SEMUA endpoint butuh-parameter sebagai cacat** (terukur 91/91
   "cacat", padahal 86 sehat). Setiap rute diuji dengan `params_valid` dari katalog; endpoint yang memang
   menuntut argumen akan menjawab `ok:false` bila dikirim kosong — itu perilaku benar, bukan kerusakan.
2. **Gerbang 402 saja bukan bukti jual.** Setiap perubahan pada lib bersama wajib ditutup dengan satu
   panggilan BERBAYAR end-to-end (402 → bayar → 200 + data + `transaction`), karena galat di bawah gerbang
   tidak terlihat dari luar.

**Nilai contoh yang dikirim ke pintu harus dibaca dari tantangan 402 LIVE, bukan dari salinan katalog.** Katalog
lokal (`params_valid`) cepat basi: pintu yang memvalidasi contoh ke rute kita (payapi) membalas `400` "The example is
missing inst, bar, limit" walau peta contoh kita sudah benar — karena pendaftar masih membaca katalog lama. Alur yang
bekerja: ambil `extensions.bazaar.info.input.queryParams` dari respons 402 endpoint itu, pakai nilainya apa adanya
(bukan string `example`/`ok`), lalu **URL-encode tiap nilai** — parameter berspasi (`*/5 * * * *`, kalimat panjang)
menghasilkan URL tak sah dan `curl` balas `000`, yang mudah salah dibaca sebagai endpoint mati. **Endpoint yang punya
pembangun skema SENDIRI** (bukan pustaka bersama, mis. probe/preflight) tidak ikut tambalan lib: sisipkan pemetaan
contoh di berkas itu juga, kalau tidak dua rute tetap memalsukan `example` saat 95 rute lain sudah bersih. Sesudah itu
jalankan pemeriksa yang menguji ULANG tiap URL entri (harus 402 + tanpa contoh `example`); skrip acuan: `jaga_katalog.py`
+ `cek_pintu.py` di `/root/ladang-dana/x402-new/`.

Audit yang dipakai sekarang memeriksa dua jalur per rute — gerbang (`accepts` dua entri, `payTo` benar,
`how_to_pay` ADA, `extensions.bazaar.schema.properties.input/output` ADA) dan data (`x-inside` → 200 +
`ok:true` + `result` tidak kosong + tanpa `Fatal/Parse/Warning`). `how_to_pay` pernah HILANG dari seluruh 402
saat lib dipulihkan dari cadangan: bentuk gerbang yang "tadinya sudah beres" bisa mundur tanpa suara, jadi
kehadirannya diperiksa sebagai gerbang, bukan diasumsikan. Prosedur + alat: `references/audit-katalog-dan-param.md`.

### 429 berarti kiriman KITA dibuang — bukan pintu menolak produk

Sebelum menyentuh interval apa pun, **hitung dulu proses yang memanggil**: dua salinan loop yang sama (mis. dua
`loop_uvd.sh` dari dua peluncuran) menggandakan seluruh beban tanpa satu pun galat. Deteksi dengan membaca
`ps -eo pid,etime,args` lalu kelompokkan per nama skrip — bukan dengan `pgrep`/`pkill -f`, yang polanya ikut
cocok dengan shell pemanggilnya sendiri. Setelah yakin hanya satu salinan, baru atur tempo.

Pintu yang membatasi per jam/per hari tidak bisa diisi sapuan borongan: kiriman di atas kuota dibalas `429`
(atau `409` duplikat) dan **tidak mendaftarkan apa pun**, sementara loop tetap berjalan berjam-jam. Hitung dulu
beban per putaran (pintu × endpoint) lalu atur tempo per pintu; `429` tidak boleh dibaca sebagai "pintu gagal"
maupun memicu percobaan ulang rapat. Tiga aturan yang mengikat SETIAP loop pendaftaran: (a) `409`/"already registered"
= SUKSES, karena kalau dicap gagal slug itu dikirim ulang selamanya; (b) `429` memasang cooldown per pintu di berkas
(3 jam; 6 jam untuk pintu berbatas per jam) dan pintu itu DILEWATI sampai cooldown habis; (c) pintu yang sudah tuntas
dilewati otomatis. **Ukur pemborosannya dari log sebelum menambal**: hitung per pintu jumlah baris `already/409` dan `429` pada N kiriman terakhir — di satu sesi terukur 148/1.500 kiriman adalah duplikat dan 124 adalah 429, dan 6 pintu yang sudah 91/91 masih disapu 91× tiap putaran; angka itulah yang menentukan tambalan mana yang layak, bukan perasaan. **Pemantau BACA juga butuh cooldown**: pintu yang gagal beruntun (mis. 500 terus) diberi jeda 6 jam setelah 3 kegagalan berturut, kalau tidak ia dipanggil sia-sia tiap putaran. Angka tempo, arti status, dan cara membaca-balik jumlah yang benar-benar terdaftar:
`references/registrasi-pintu-dan-kuota.md`.

**Penunggu retry setelah `429` dijadwalkan tiap 5 JAM sekali, bukan tiap 10 menit.** Sebelum kirim, baca cooldown per pintu; hanya pintu yang cooldown-nya sudah lewat yang dicoba, lalu tidur 5 jam; kabari Telegram saat semua produk baru sudah masuk penuh dan sediakan saklar STOP. Interval 10 menit hanya menabrak kuota yang sama dan membuang kiriman. **Jangan nyalakan penunggu sebelum memastikan manifest hanya memuat produk berbayar** — entri seperti `coba?tool=…` atau `delta.json` membuat pintu yang sebenarnya lengkap terlihat `114/116` selamanya dan loop mengirim ulang sampah. Sesudah batch baru masuk, satu pintu bisa `0/17` karena `429` pertama; catat `0` sebagai belum terkirim, bukan gagal.

### Penyemai yang MEMBAYAR wajib punya penjaga uang di dalam loop

Penyemai Bazaar/opt-in membayar tiap slug supaya terindeks. Dua cacat yang sudah memakan uang: penjaga "sudah dibayar"
dibaca sekali saat impor (sedangkan daftar "belum" dibentuk di awal setiap invokasi) sehingga tiap kali skrip dijalankan
semua slug dibayar ulang — terukur 11 pembayaran per paket, $0,275 terbuang; dan slug yang BUKAN produk (`coba?tool=gas`,
`delta.json`) ikut disemai lalu gagal. Aturan: (a) baca jurnal `ok:true` TEPAT SEBELUM membayar tiap slug — memfilter daftar sekali di awal run TIDAK
cukup, karena snapshot itu sudah basi bila slug yang sama dibayar proses lain di antara dua pemanggilan (terukur:
paket yang sama dibayar 11× walau penjaga "sudah dibayar" sudah dipasang); (b) saring daftar BUKAN_PRODUK,
(c) sesudah run, hitung ulang jurnal per slug — jumlah >1 berarti penjaga tidak bekerja.

Hitungan "sudah terindeks" juga bisa menipu dengan arah sebaliknya: katalog fasilitator memotong daftar per `payTo`
(~100 entri) dan masih didominasi host LAMA, jadi mencocokkan nama berkas saja melaporkan "99/99 sudah" padahal entri
origin baru nol. Saring dengan nama host yang berlaku sekarang (`if "<host-baru>" not in resource: continue`) sebelum
menyimpulkan apa pun; angka yang benar sesudah saring itulah yang dilaporkan.

### Pindah origin (hosting → VPS/nama baru): tiga jalur yang mati SENYAP

Memindahkan katalog ke origin baru tidak cukup dengan menyalin berkas: tiga hal di bawah ini tetap "tampak 402 sehat"
sementara pembeli/uji-gratis gagal.

1. **Path absolut milik hosting lama.** Skrip yang masih menulis `/home/<user-hosting>/...` (cache uji-gratis, kunci
   jalur-dalam) berjalan sebagai `www-data` di VPS → `@mkdir`/`fopen` gagal → **HTTP 502**, atau kunci tak terbaca →
   jalur-dalam dianggap tidak ada. Wajib: `grep -rn '/home/[a-z]*/' /var/www/<docroot>` sebelum menyatakan migrasi
   selesai, lalu ganti ke path yang ditulis pemilik web (`/var/cache/x402/...`, `/etc/x402/inside.key`).
2. **Kunci jalur-dalam harus dibaca dari DAFTAR kandidat, bukan satu path.** Pustaka bersama yang hanya mencari satu
   lokasi akan membuat SEMUA uji-diri di host baru palsu (uji `x-inside` balas 402 padahal endpoint sehat, sehingga
   audit "0 cacat" tidak sah). Bentuk yang dipakai: baca `/etc/x402/inside.key` (0640 root:www-data), lalu
   `/home/<user>/…`, lalu `/root/.secrets/…`; berhenti di kandidat pertama yang terbaca dan tidak kosong.
3. **Panggilan loopback butuh header `Host`.** `http://127.0.0.1/<slug>.php` mendarat di vhost default → 404, dan
   `file_get_contents` mengembalikan `false` yang mudah dibaca sebagai "upstream mati" (502). Tambahkan
   `Host: <origin>` di header permintaan internal; buktikan dengan `curl -H 'Host: <origin>' -H 'x-inside: …' http://127.0.0.1/<slug>.php` → 200.

Sesudah menambal, **uji uji-gratis itu sendiri**. `/coba.php` adalah PREVIEW, bukan jawaban penuh:
`200` berisi `{ok, preview:true, price_usd, paid_url, demo_url, endpoint_params, what_you_get}` tanpa `result`, dan
`429 free_quota_used` pada panggilan kedua dalam sejam. Jangan pernah meneruskan `/coba.php` ke alat berbayar lewat
kunci jalur-dalam — itu membocorkan seluruh nilai produk secara gratis (satu-satunya "channel gratis" yang benar-benar
menghasilkan data adalah demo statis terekam di `/x402/demo/<slug>.json`, bukan panggilan hidup). Balasan yang mewarisi
`paid:true` dari panggilan dalam juga membuat pembeli mengira percobaan gratisnya ditagih.

### Penemuan jalan ≠ penjualan jalan: baca log per-vhost sebelum mengubah produk

**Dan jangan membaca lonjakan trafik sebagai "pasar ramai".** Sebelum menyimpulkan tren (naik/turun), buat tabel
per jam yang memisahkan kelas pengunjung (crawler / agen-klien / browser / tanpa-UA) **dan** kolom IP terbanyak; kalau
IP terbanyak adalah VPS kita sendiri, lonjakan itu probe/audit kita. Terukur: satu jam "3.711 permintaan" runtuh ke
531 sejam sesudah pengukuran katalog berhenti — 63% jam ramai itu curl dari IP sendiri, sisanya satu bot pembeli
yang menyapu katalog sekali lalu pergi. Kesimpulan yang benar dari pola itu: penemuan sudah jalan (health-check
crawler tetap 402), konversi yang nol, dan pembeli tidak punya alasan kembali.

Sebelum menyalahkan harga atau menambah fitur, hitung konversi dari log akses vhost itu sendiri
(`scripts/diagnosa_nginx.py`): jumlah `402`, jumlah `200`, IP luar yang menerima 402, dan berapa `200` berbayar dari
IP di luar daftar milik sendiri. Bacaan yang terukur di satu sesi: 5.983 permintaan / 3.208 balas 402 / 72 IP luar
menerima 2.037 challenge, tetapi **0 pembelian dari IP luar** — artinya penemuan berhasil dan yang rusak adalah
konversi (uji-gratis mati, tak ada contoh keluaran, friksi bayar). Kebalikannya (402 ≈ 0) = masalah penemuan.
Jangan pernah menyimpulkan "katalog tidak diminati" dari jumlah permintaan; pisahkan pengindeks (UA crawler) dari
pembeli, dan buang IP sendiri.

### Internal calls need a key, not an IP check
Loopback requests on shared hosting land in a different vhost (404), so `REMOTE_ADDR==127.0.0.1`
cannot be the gate. Use a key kept outside the docroot (`0600 /home/databotm/x402-inside.key`) checked
with `hash_equals` against the `x-inside` header, and let a bundle of endpoints call each other with it.

### Bundle kelas (satu bayar → 4–5 anggota): empat aturan yang membuatnya benar

1. **Anggota dipanggil ke origin SEKARANG, bukan host lama.** Klaim host di dalam `kelas.php` (basis URL anggota)
hidup terpisah dari katalog: pindah origin tanpa menyuntingnya membuat semua anggota 403/404 sementara gerbang 402
paket tetap terbit — "paket sehat" palsu. Ganti dengan pencocokan baris yang sudah di-`strip()` (penggantian string
biasa sering meleset karena indentasi lalu tidak memberi galat), lalu buktikan tiap paket `ok:true` lewat header
`x-inside`.
2. **Turunkan SUPERSET alias parameter dari target yang dikirim pembeli**, karena anggota satu kelas menamai hal yang
   sama dengan nama berbeda: `token` 0x40hex → juga `address` + `contract`; `url` → juga `urls` + `host` + `domain`;
   `chain` kosong → `base`. Tanpa derivasi ini paket hanya hijau untuk anggota yang kebetulan memakai nama yang sama.
3. **Buang anggota yang menuntut input yang tidak bisa ditebak dari kelasnya** (jwt, potongan JSON, teks bebas, url
   feed tertentu) dan ganti dengan anggota yang lulus dengan target khas kelas itu. Satu anggota merah membuat
   `ok:false` seluruh paket walau empat lainnya menjawab benar.
4. **Harga paket = 2× harga satuan, bukan 5×.** Tujuannya satu 402 menggantikan lima; kalau paket lebih mahal dari
   dua panggilan tunggal,   pembeli agen merangkai sendiri. Terukur: 5 paket $0,005 (anggota $0,003) selesai 55–2.278 ms
   dan semuanya `ok:true` setelah tiga aturan di atas dipenuhi.

### Satu origin di SEMUA artefak — host lama = pembeli diarahkan ke pintu yang diblok

Katalog yang menunjuk host lama bukan cacat kosmetik: agen memanggil host itu, host menjawab halaman
tantangan WAF, dan gerbang 402 kita tidak pernah tersentuh. Ini penyebab "nol pembeli" yang paling sering
terlewat karena semua uji-diri dari VPS tetap 402 sehat.

1. **Hitung kemunculan host lama di SETIAP artefak, bukan hanya manifest**: `katalog.json` (field
   `sample_call` menyimpan URL lengkap — terukur 102 kemunculan), `katalog.html` (93), resource +
   `seller.contact` di manifest. Gerbang lulus = `grep -o '<host-lama>'` menghasilkan 0 di ketiganya.
2. **Deploy bisa TIDAK menyalin katalog**: terukur berkas live 91 produk sementara disk 99 (mtime lama)
   tanpa satu pun galat. Sesudah deploy, baca LIVE dengan cache-buster dan bandingkan JUMLAH produk +
   satu medan yang baru diubah — "selesai" dari skrip deploy bukan bukti.
3. **Entri di katalog fasilitator tidak bisa disunting**; yang bisa dilakukan adalah mengalihkan host lama.
   Dua bentuk, pilih menurut apakah klien mengikuti redirect pada panggilan berbayar:
   (a) `301` — `.htaccess` di direktori lama: `RewriteRule ^(.*)$ https://<origin-baru>/$1 [R=301,L]`.
   (b) **proxy transparan** (lebih aman untuk alur 402→bayar→ulang): satu `proxy.php` di host lama yang
   meneruskan method, body POST, dan header `X-PAYMENT` ke origin baru, lalu mengembalikan **status + body
   apa adanya**; gagal menghubungi origin → `502` berisi pesan, jangan pernah mengarang data.
   Berkas siap pakai: `scripts/proxy_host_lama.php` (isi `$origin`, unggah, lalu pasang `.htaccess` di komentarnya).
   Jebakan proxy yang terukur: rewrite mengubah `REQUEST_URI`, jadi membaca `REQUEST_URI` di dalam proxy
   menghasilkan `proxy.php`, bukan path asli — kirim path lewat query (`RewriteRule ^(.*)$ /x402/proxy.php?__p=$1 [L,QSA]`)
   dan pakai `$_GET['__p']`; **jangan memotong prefiks dengan regex longgar** — `preg_replace('#^/x402#','')`
   memakan `/x402calc.php` jadi `calc.php` sehingga tujuan menjadi `https://host.iocalc.php` (502
   `Could not resolve host`); pakai `^/x402(/|$)` atau pakai `__p` apa adanya. Escape `%` di `.htaccess` harus
   tunggal (`%%` dari `printf` menghasilkan 500). Kalau proxy dipasang di AKAR host lama, `.htaccess` akar juga
   harus memetakan jalur non-`/x402/` (`.php`, `katalog.html`, `katalog.json`, `status.json`, `robots.txt`,
   `sitemap.xml`, `.well-known/x402.json`, `p/`, `demo/`) — tanpa itu halaman yang diiklankan 404 padahal endpoint 402 sehat.
   Sesudah itu audit BORONGAN seluruh slug lewat host lama dan tuntut **semuanya 402**: `301` = aturan rewrite lama
   yang masih dilayani (uji `?cb=`), `502` = path/origin salah; hanya `402` yang sah.
   Verifikasi WAJIB dari IP yang tidak diblok WAF (pembaca pihak ketiga seperti `https://r.jina.ai/<url>`):
   untuk 301 tuntut `Final URL: <origin-baru>`; untuk proxy tuntut `HTTP 402` + body `accepts` dengan
   `resource` menunjuk origin baru — kalau hanya dicek dari VPS sendiri, halaman tantangan WAF mudah dibaca
   sebagai "masih 200, berarti belum pindah".

5. **Klaim operator "DNS sudah saya ubah" dibuktikan dari zona OTORATIF, bukan resolver.** Kueri UDP
   langsung ke `ns1`/`ns2` domain lalu baca A **dan serial SOA**: serial yang tidak berubah = zona belum
   tersunting. Resolver publik boleh masih menyajikan IP lama sampai TTL sebelumnya habis — itu bukan kegagalan.
   **Pemindahan A record BISA dikerjakan agen bila kredensial panel hosting dipegang**: cPanel menerima
   `POST /login/?login_only=1 {user,pass}` (wajib cookie jar; header `Authorization: cpanel` saja ditolak 403),
   lalu `json-api/cpanel?cpanel_jsonapi_module=ZoneEdit&cpanel_jsonapi_func=fetchzone|edit_zone_record`
   menyunting zona yang SAMA dengan NS registrar (serial naik, mis. …707 → …708). Urutan: fetchzone → catat baris
   `A` apex → edit_zone_record `{line,type:A,address:<ip-baru>,ttl:300}` → buktikan lewat kueri UDP ke ns1/ns2
   SEBELUM menjalankan certbot. Subdomain lain (mis. `mcp.`) jangan diikutkan bila layanannya memang harus tetap
   di hosting. Resep + verifikasi: `references/arsitektur-origin-dan-cermin.md`.
   Selama DNS belum pindah, jalur (a)/(b) di atas sudah cukup untuk melayani pembeli; jangan menunda perbaikan
   menunggu DNS.

### Menambah produk baru: tiga artefak, tiga jalur deploy berbeda

Builder yang berbeda menulis ke tempat yang berbeda; menyamakan semuanya adalah sumber "produk tidak pernah tampil". Sebelum deploy, petakan dulu ALAT mana yang menjadi sumber tiap artefak:

1. **Halaman produk & katalog situs**: `situs.py` menulis halaman ke `gen/p/<slug>.html` (bukan webroot) dan `katalog_build2.py` membaca salinan katalog di direktori BUILDER (`x402-new/katalog.json`), bukan berkas live. Jadi: tambahkan slug ke katalog di SEMUA salinan (live + builder + gen), jalankan builder, lalu **salin** `gen/p/*.html` + `katalog.html` ke webroot dan `chown www-data`. Tanpa langkah salin, halaman 404 walau builder melaporkan "dibangun".
2. **Manifest live bukan hasil builder kecil**: `/var/www/x402/.well-known/x402.json` bisa berisi ratusan resource sementara `build_manifest2.py` hanya memancarkan isi katalog yang lebih kecil — menjalankan ulang builder lalu menimpanya MEMANGKAS entri yang tidak ada di katalog. Untuk produk baru, lebih aman menyisipkan entri langsung ke manifest live dengan bentuk `resource/mimeType/description/accepts` yang sama, lalu verifikasi jumlah naik, bukan turun.
3. **Kartu beranda**: beranda memakai artikel per-kategori, bukan satu kartu per produk; produk baru menempel sebagai tautan di dalam kartu kategori yang relevan. Menambah kategori baru = satu blok `<article>` penuh; verifikasi dengan `grep -c <slug> index.html` LIVE.
4. **Tahap unggah `situs.py` bisa gagal borongan sementara build lokal sukses** (puluhan `GAGAL /home/...` karena MCP/Imunify) — jangan baca itu sebagai "situs rusak". Origin yang melayani pembeli adalah webroot VPS: setelah builder jalan, salin sendiri `gen/p/*.html`, `katalog.html`, `robots/sitemap/llms`, dan `.well-known/ai.txt` ke webroot + `chown www-data`, lalu buktikan halaman `/p/<slug>.html` balas 200 dari publik. Halaman yang hanya ada di `gen/` = 404.

- **Uji dari host alternatif kena `301` kanonik.** Memanggil `https://<host-sslip>` untuk cek 402 mengembalikan `301` ke host kanonik; `curl` tanpa `-L` tampak "gagal" padahal endpoint sehat. Untuk uji BACA pakai `-L`, tetapi untuk uji BAYAR tetap pakai host kanonik langsung (klien yang tidak mengikuti redirect menggugurkan `X-PAYMENT`).

Katalog JSON kini punya pemakai ganda (halaman, manifest, alat pendaftaran); setelah menyunting katalog selalu jalankan `json.load` pada hasilnya dan bandingkan jumlah produk sebelum/sesudah — kerusakan di sini tidak berbunyi.

### Host kanonik TANPA redirect — satu-satunya bentuk yang tidak menggagalkan pembeli

`301` pada rute berbayar berisiko: klien yang tidak mengikuti redirect saat mengulang dengan header `X-PAYMENT`
gagal bayar walau challenge-nya benar. Bentuk yang dipakai sekarang: **setiap host tetap MELAYANI permintaan**
(402 diterbitkan di host yang dipanggil) dan hanya *penyebutan* host yang dipaksa kanonik.

1. Pusatkan di satu fungsi: `x402_self_url()` mengembalikan `https://<host-kanonik>` + path (mengabaikan
   `HTTP_HOST`), dan `how_to_pay.manifest` / `catalogue` juga memakai host kanonik. Semua rute ikut otomatis
   karena memakai fungsi itu.
2. Bukti wajib DUA host, bukan satu: `curl --resolve <host>:443:<ip>` ke tiap host → `402` dengan
   `accepts[0].resource` = host kanonik, lalu **satu pembayaran NYATA di masing-masing host** (402 → bayar → 200 +
   `transaction`). Tanpa transaksi di host lama, klaim "tidak akan gagal" hanya teori.
3. Buktikan tidak ada redirect: `curl -sI <host>/<slug>.php` harus `HTTP/2 402` dan **tanpa** header `Location`.
4. Fungsi baru wajib `require_once` di semua include dan diletakkan DI DALAM guard lib; kalau tidak rute yang
   meng-include dua kali balas 500 (hanya rute itu, rute lain tetap 402 — mudah terlewat).
5. `/etc/hosts` untuk pengukuran harus DIPISAH: apex + `www` → IP origin (supaya uji lokal mengukur origin),
   subdomain layanan (`mcp.`, `push.`) tetap ke hosting. Tanpa pemisahan ini pengukur membaca hosting (~1,5–2 s)
   dan paket yang memanggil anggotanya timeout (terukur anggota 0/5, 9 dtk). **Efek samping yang mudah dilupakan:
   setelah apex menunjuk origin, alat NON-HTTP yang memakai nama domain ikut pindah** — klien FTP ke `data-bot.my.id`
   mendarat di origin dan gagal `Connection refused`. Beri alat itu host eksplisit (mis. `FTPHOST=<ip-hosting>`) dan
   jangan menyimpulkan hosting mati dari kegagalan yang sebenarnya salah tujuan.
6. Menyisipkan `location =` dua kali membuat `nginx -t` GAGAL tetapi worker LAMA tetap melayani sehingga
   permintaan tampak "sudah benar"; selalu `nginx -t` → `reload` → uji `?cb=<epoch>`.
7. Sesudah domain ber-TLS, pengukur yang memakai `http://127.0.0.1` dapat `301`; pakai
   `https://127.0.0.1 -k -H 'Host: <domain>'` dan anggap sukses hanya bila `json.loads(...)['ok'] is True`.
4. Saat menghitung "sudah terdaftar", saring dengan host yang BERLAKU sekarang; daftar `?payTo=` dipotong
   ~100 entri dan bisa jenuh oleh host lama sehingga origin baru tampak nol padahal semua terkirim.

### Audit total sebelum menyatakan "tidak ada cacat": lima gerbang, bukan satu

Penutup setiap migrasi/penambahan produk = satu skrip audit yang MENGUJI, bukan membaca laporan. Lima gerbang yang
wajib hijau bersamaan (implementasi: `scripts/audit_total.py <domain> <ip-origin>`):

1. **Paritas harga katalog vs tagihan.** Untuk SETIAP slug, `accepts[0].maxAmountRequired` harus sama dengan
   `price_usdc × 1e6` dari katalog/manifest. Selisih lahir karena gate endpoint dan katalog disunting terpisah
   (terukur 7 rute melenceng: 3000 vs 10000, 1000 vs 3000, 2000 vs 5000) — pembeli melihat satu harga dan ditagih
   harga lain. Perbaiki gate ATAU katalog, lalu ulangi sampai 0 beda; jangan "kira-kira sama".
2. **Gerbang 402 untuk semua produk.** Kecualikan rute gratis dari daftar slug: `coba?tool=…` dan `delta.json`
   BUKAN `<slug>.php`, jadi menagih `/<slug>.php` untuk keduanya menghasilkan 404 yang mudah salah dibaca
   sebagai "katalog rusak".
3. **Permukaan statis** (`/`, `/katalog.html`, `/llms.txt`, `/llms-full.txt`, `/robots.txt`, `/sitemap.xml`,
   `/baru.json`, `/status.json`, `/.well-known/ai.txt`, `/favicon.ico`) + SEMUA `/p/<slug>.html` → 200.
4. **Jalur data** (`x-inside`) untuk beberapa rute → 200 + `ok:true`; ini yang membedakan "gerbang sehat" dari
   "data keluar".
5. **Log bersih**: `grep -E '\[error\]|\[crit\]' /var/log/nginx/error.log` sejak deploy harus kosong. Fatal PHP
   seperti `Cannot redeclare …()` hanya muncul di sini walau endpoint lain tampak normal.

Uji harus melewati cache resolver: koneksi ke IP origin dengan SNI + `Host: <domain>` (atau `curl --resolve`),
BUKAN `https://<domain>/…` polos — resolver publik bisa masih menyajikan IP lama sampai TTL habis.

### Sebaran di katalog pihak ketiga: uji SETIAP URL terdaftar, jangan percaya hitungan slug

Setelah origin berpindah (atau harga berubah), yang menentukan pembeli menemukan kita adalah URL yang TERSIMPAN di
katalog lain. Langkah yang bekerja: tarik katalog (`?payTo=` Bazaar, `?q=<host>` UVD, `/optin.json` market402),
regex semua URL milik kita, dedupe, lalu uji tiap URL dan tuntut `402` (produk) / `200` (rute gratis).
Klasifikasi hasilnya dengan benar: `429` pada rute coba-gratis = kuota per-IP (bukan error), `404` = entri lama
berbentuk salah yang harus DIALIASkan di origin (mis. `/x402/delta.json.php`, `/x402/coba?tool=gas.php` → 301 ke
rute yang benar), `5xx`/HTML = cacat nyata. Terukur: 294 URL terdaftar → 291×402 + 2×200 + 1×429, nol cacat setelah
alias dipasang. Alat: `scripts/audit_sebaran.py <domain> <ip-origin> <payTo>` (menarik payai/UVD/market402,
dedupe, uji tiap URL lewat `--resolve`, keluar 1 bila ada yang bukan 200/402/429). Ingat bahwa yang bisa
dihapus hanya milik kita: entri lama di UVD tidak bisa di-DELETE (405) dan `POST {action:delete}` dibalas 422,
jadi "seragam satu host" dicapai dengan membuat host lama tetap MELAYANI (challenge menunjuk host kanonik),
bukan dengan berharap katalog menghapus entri lama.

### Produk berulang `since=` (delta) — tiga hal yang membuatnya benar

Snapshot sekali-pakai tidak punya alasan dibeli dua kali. Bentuk `since=<ts>` (balas `changed:false` bila
hash jawaban sama) memberi pembeli alasan kembali, tapi tiga cacat membuatnya bohong:

1. **Hash wajib membuang medan yang berubah sendiri** (`umur_seconds`, `probe_ms`, `elapsed_ms`, `now`).
   Tanpa itu jawaban identik selalu dianggap berubah. Terapkan pada salinan rekursif sebelum `hash('sha256')`.
2. **Direktori cache harus bisa ditulis user PHP.** `mkdir` oleh root menghasilkan `$lama = null` setiap
   panggilan → selalu `changed:true` TANPA galat. Bentuk yang bekerja: `mkdir -p /var/lib/x402 && chown
   www-data:www-data && chmod 750`.
3. **Buktikan dua arah dengan masukan yang tepat**: masukan tetap (blok tertentu, bukan `latest`) harus
   `changed:false` + `data` kosong; masukan yang memang bergerak (`latest`, harga live) harus tetap
   `changed:true` — memalsukan `false` di situ = pembeli kehilangan data. Iklankan `since` di `params_valid`
   supaya agen tahu parameternya ada.

### Kebocoran gratis, katalog kegemukan, dan klaim yang tidak cocok dengan isinya

**Periksa setiap pintu "gratis" dengan memanggilnya, bukan membaca komentarnya.** Dua bentuk yang lolos sampai
sekarang: (a) `/coba.php` meneruskan panggilan ke endpoint berbayar dengan kunci `x-inside` (jawaban penuh keluar
1×/IP/jam — nilai $0,003+ gratis); (b) MCP `/x402/mcp.php` — ini AMAN bila `tools/call` tanpa `payment` hanya
mengembalikan tantangan `402 http_status: 402 paid:false` (bukan data), jadi audit `tools/call dry_run` dan lihat
apakah ada `result` produk yang ikut keluar sebelum memutuskan menutup atau membiarkannya. Setelah `coba.php` diubah
menjadi preview, alat itu tidak boleh lagi memanggil upstream sama sekali; cukup baca `katalog-full.json` untuk
deskripsi/harga. Uji: panggil pertama 200 `preview:true` tanpa data, panggilan kedua 429.

**Deskripsi yang menyebut harga berbeda dari tantangan 402 adalah kebocoran kepercayaan.** Satu produk bisa
menyalin teks "$0.002 per call" padahal `price_usdc` = 0.003 — terukur 75 kemunculan di satu katalog. Karena harga
deterministik dari `price_usdc`, perbaiki massal: untuk tiap produk, ganti setiap `$x.xxx` di `description` yang
≠ harga aslinya; lalu periksa juga `name`/judul yang tidak cocok dengan isi (contoh nyata: `bestroute` berjudul "Best
Swap Route & Price Impact" padahal endpoint & deskripsinya x402 Price Router) di SEMUA salinan: katalog utama,
katalog-full, beranda (kartu), `/p/<slug>.html`, `llms.txt`.

**Katalog obesitas: 25 kurasi + 99 lengkap, jangan 110 kartu tanpa duplikat yang dijelaskan.** Bentuk yang diterima:
`/katalog.json` berisi 25 produk kurasi (5 jangkar: `gas, probe, ip, onchain, bestroute` + 20 inti; `kurasi:true`,
`full_catalog:"/katalog-full.json"`), `/katalog-full.json` menyimpan seluruh 99, dan beranda + `/katalog.html` +
`llms.txt` menampilkan 25 yang sama. Jangan lupa: builder `katalog_build2.py` membaca `/root/.../katalog.json` (salinan
sumber) dan menulis ke webroot — sunting DUA salinan (root + gen + live) lalu jalankan builder; memangkas kartu beranda
bisa dilakukan regex `<a class="tool" ... data-n="<slug>" ...>...</a>` dan sisakan yang ada di kurasi. Setelah itu
samakan SEMUA teks jumlah: `<title>`, `<h1>`, `id="s1"`, `<span id="count">`, og:description, heading katalog,
tautan "see all N" — angka lama ("110 endpoints", "97/110 self-tested") akan kontradiksi dengan 25 kartu yang tampil.

**Tanpa ekstensi `mbstring` di PHP hosting, `mb_substr()` = fatal 500 body kosong.** Pakai `substr()`; cek dengan
`php -r 'var_dump(function_exists("mb_substr"));'` sebelum memakainya. Usai ubah berkas, selalu `php -l` lalu `curl -i`
(tidak cukup `curl -s` yang menyembunyikan 500 kosong).

**Promosi yang bisa dijalankan tanpa akun:** kirim ulang URL yang berubah ke IndexNow setelah katalog/beranda/llms
diubah — berkas kunci `indexnow-key.txt` HARUS ada di webroot LIVE (`/var/www/<docroot>/<key>.txt`, 404 di origin
membuat IndexNow menolak), bukan cuma diunggah ke hosting. Klaim penghematan harus angka terukur dari alat sendiri
(`pricebench.php?class=security&price=0.003` lewat `x-inside` → persentil 25, median $0.008) — jangan menulis
"termurah" tanpa pengukuran. Funnel yang dilihat dari log: ribuan 402 dari crawler ≠ pembeli; 200 gratis MCP/spam
kunci konversi nol. Perbaiki friksi (preview field, harga sama di semua teks, katalog 25) sebelum menyalahkan harga.

### Permukaan yang dibaca crawler agen (murah, sering terlewat)

Selain manifest/openapi/`llms.txt`: terbitkan `llms-full.txt` (daftar semua produk + harga + satu URL
panggilan per produk, ~22 KB untuk 97 produk) dan `baru.json` (produk urut `mtime` terbaru) — keduanya
dibaca crawler AI tanpa akun, dan `baru.json` memberi agen alasan memeriksa ulang katalog. Masukkan
keduanya ke pipeline deploy + IndexNow; berkas yang tidak ada di pipeline akan hilang pada rebuild berikutnya.

### Teach the buyer inside the 402 body
Most unpaid traffic is agents that cannot parse `extensions.bazaar`: they see "402", find no price they
recognise and leave. Put a plain `how_to_pay` block in the challenge body — `price_usd`, `pay_to`,
`asset`, the scheme (`v1 base` + `v2 eip155:8453`), three steps, and the manifest URL. It costs a few
hundred bytes and converts readers that would otherwise bounce.

### A curated catalogue is review-gated, not self-serve
Some paying marketplaces (minia2a and friends) accept a submission and then hold it:
`reviewStatus: "pending"`, `active: false`, `live: false`, invisible in the public list while your own
`my-services` view happily shows a count. A daily publish cap (10 per wallet per 24h) then locks you
out of adding more. Do not report "published" from the POST status — verify the record's `active`/
`live` fields and whether the public list mentions your domain at all. When it is stuck in review, the
only lever is their review queue: one polite email from YOUR OWN domain (never a found/hosted mail
credential) naming the pending items, offering a curated shortlist, and asking which field blocks.

A category bundle (one payment → a whole class: sec, web, crypto, dev, agent) raises the ticket size
and gives a buyer a reason to choose you over a neighbour selling one call at the same price. Return
every member answer plus `summary.failed_members`, so a partially failing class still delivers value.


- Mau kanal penghasilan pasif per panggilan (bukan bounty).
- Ingin mendaftar ke direktori x402 (settled.tools, minia2a) yang membayar seller langsung ke wallet.
- Data kita sudah rutin diperbarui dan layak dijual per panggilan.

