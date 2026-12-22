# Origin cepat + cermin: arsitektur, TLS, dan gerbang mutu sebelum dipasarkan

Pola yang terbukti: **API primer di VPS (nginx + php-fpm, TLS sah, tanpa WAF hosting)**, hosting lama
menjadi **cermin** data. Alasan terukur: halaman 402 turun dari ~1,2 s (hosting + Imunify) menjadi 36–65 ms,
dan prober/verifikator dari datacenter tidak lagi ditantang WAF.

## 1. Origin di VPS

```bash
apt-get install -y php8.1-fpm certbot
# hostname tanpa DNS sendiri: sslip.io memetakan IP ke nama
hostname -I | awk '{print $1}'      # mis. 50.6.21.132 → 50-6-21-132.sslip.io
certbot certonly --webroot -w /var/www/x402 -d 50-6-21-132.sslip.io
```

Bila `certbot` apt rusak (`ImportError` urllib3/appengine), pakai venv: `/opt/certbot/bin/certbot`.
Sertifikat harus benar-benar ada di `/etc/letsencrypt/live/<host>/` — periksa dengan `ls`, jangan percaya
"selesai" dari keluaran yang terpotong.

**502 `upstream sent too big header`** = header PHP melebihi buffer fastcgi, bukan kode salah. Challenge 402
membawa `PAYMENT-REQUIRED` base64 yang panjang, jadi buffer default (4–8k) selalu jebol sementara halaman statis
tetap `200` — gejalanya "hanya rute berbayar yang rusak":

```nginx
fastcgi_buffer_size 64k; fastcgi_buffers 16 64k; fastcgi_busy_buffers_size 128k; fastcgi_max_temp_file_size 0;
```

Buktikan dari log vhost: `upstream sent too big header while reading response header from upstream`, lalu ulangi
`/<rute>.php` tanpa bayar dan tuntut `402` dalam <5 ms dari loopback. `32k × 8` terbukti MASIH jebol saat challenge
memuat blok `how_to_pay`; kalau menaikkan buffer tidak menolong, periksa apakah body challenge memang membesar.

## 1b. Subdomain yang dibuat operator: ukur dulu, jangan langsung pindah

Subdomain baru hampir selalu dibuat lewat cPanel "Subdomains", dan itu menaruhnya di HOSTING — bukan di origin VPS.
Gejalanya menipu karena nama terlihat resmi: 402 benar, tetapi setiap panggilan melewati WAF hosting (terukur
1,29–1,80 s versus 0,036–0,065 s di origin) dan rute harus lewat prefix `/x402/`.

Urutan verifikasi, semuanya tanpa mengubah apa pun:

1. `getent hosts api.<domain>` → catat IP; samakan dengan IP origin. Sama dengan domain utama = masih hosting.
2. `curl -s -o /dev/null -w '%{http_code} %{time_total}' https://api.<domain>/x402/<rute>.php` → `402` tapi lambat
   = benar-benar dilayani hosting, bukan origin.
3. **Cache menipu**: subdomain bisa menyajikan salinan lama beberapa menit sesudah unggahan. Ulangi dengan
   `?cb=$RANDOM$RANDOM` sebelum menyimpulkan isinya salah.
4. **Jangan mengejar folder subdomain yang tidak ada**: cPanel sering berbagi docroot dengan domain utama (symlink
   `/www`), jadi `nlst` atas `/api` atau `/public_html/api` membalas 550 padahal subdomain hidup.
5. **Siapkan vhost origin lebih dulu, tanpa menyentuh DNS**: `server_name api.<domain>;` dengan root yang sama,
   lalu uji `curl -H 'Host: api.<domain>' http://127.0.0.1/<rute>.php` → harus `402` dalam <5 ms. Ini membuktikan
   origin siap sekaligus menangkap 502 buffer header SEBELUM DNS dipindah.

Pemindahan DNS bisa dikerjakan dari **panel hosting yang memegang zona otoritatif** — kalau NS domain menunjuk
`ns1/ns2.<hosting>` dan kredensial cPanel dipegang, agen bisa menyuntingnya sendiri (resep di §1d). Kalau yang
dipegang hanya panel registrar, itu langkah pemilik: ganti baris `A` apex ke IP origin, TTL 300. Sesudah DNS
mengarah: certbot `--webroot` untuk nama itu, aktifkan blok TLS + redirect, ganti BASE di seluruh
halaman/manifest/openapi, lalu daftar ulang SIWX supaya direktori mencatat host baru. Jangan mengumumkan host
baru sebelum `402` + TLS terbukti dari luar.

## 1d. Menggerakkan A record sendiri lewat cPanel UAPI (dan buktinya)

Syarat: kredensial akun hosting (bukan kredensial registrar) dan NS domain memang milik hosting itu. Dua
panggilan sudah cukup untuk memastikan: baca zona, lalu sunting baris apex.

```python
import json, urllib.request, urllib.parse, http.cookiejar, ssl
ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
HOST='https://<ip-hosting>:2083'; cj=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj), urllib.request.HTTPSHandler(context=ctx))
# 1) login: WAJIB cookie jar; header Authorization: cpanel saja → 403
j=json.loads(op.open(urllib.request.Request(HOST+'/login/?login_only=1',
    urllib.parse.urlencode({'user':U,'pass':P}).encode(), {'User-Agent':'Mozilla/5.0'})).read())
ses=j['redirect'].split('/')[1]          # cpsess…
def api(mod,func,extra):
    q=urllib.parse.urlencode(dict(extra,cpanel_jsonapi_module=mod,cpanel_jsonapi_func=func,
                                 cpanel_jsonapi_apiversion='2'))
    return json.loads(op.open(urllib.request.Request('%s/%s/json-api/cpanel?%s'%(HOST,ses,q),
             headers={'User-Agent':'Mozilla/5.0'})).read())
# 2) baca zona (NS otoritatif = ns1/ns2 hosting kalau serial-nya sama dengan SOA publik)
z=api('ZoneEdit','fetchzone',{'domain':D})
# 3) sunting HANYA baris apex A
api('ZoneEdit','edit_zone_record',{'domain':D,'line':'20','type':'A','address':IP_BARU,'class':'IN','ttl':'300'})
```

Bukti yang mengikat, bukan status HTTP:

1. `fetchzone` sesudah edit: `serial` naik (…707 → …708) dan `A` apex = IP baru, TTL 300.
2. **Kueri UDP langsung ke ns1 dan ns2** (bukan DoH/resolver) harus menyajikan A baru + serial baru. Resolver publik
   masih menyajikan IP lama sampai TTL sebelumnya habis (bisa 4 jam) — jangan membaca itu sebagai gagal.
3. `certbot certonly --webroot -w <docroot> -d <domain> -d www.<domain>` → berkas muncul di
   `/etc/letsencrypt/live/<domain>/`; verifikasi SAN dengan `openssl s_client -servername www.<domain>`.
4. Uji tanpa menunggu cache: `curl --resolve <domain>:443:<ip-origin> https://<domain>/<rute>.php` → `402`.
5. Subdomain layanan lain (mis. `mcp.`) dibiarkan di hosting; jangan "sekalian" dipindah karena memindahkannya
   memutus panel/MCP yang justru dipakai mengelola berkas.

Jebakan yang terukur pada langkah ini: menyunting zona lokal cPanel **hanya** menolong kalau NS domain memang milik
hosting itu (cek dulu serial SOA publik == serial `fetchzone`); `edit_zone_record` tanpa nomor `line` yang benar
diam-diam tidak mengubah apa pun; dan sertifikat baru tetap menghasilkan 502 bila buffer fastcgi masih kecil
(§1) — perbaiki buffer SEBELUM menguji, supaya tidak salah menyimpulkan DNS.

**Ukur lantai host sebelum menyalahkan aplikasi.** Tiga angka ini memisahkan jaringan dari kode: `ping <ip-hosting>`
(terukur 270–275 ms), `curl /index.html` dan `/robots.txt` (786–1.394 ms), lalu rute berbayar di origin
(21–65 ms). Kalau lantai statis sudah ~1 detik, tidak ada tambalan PHP/proxy yang membuatnya cepat; satu-satunya
jalan memiliki nama + kecepatan sekaligus adalah A record ke origin.

## 1c. Akses lewat IP mentah (dan kenapa sertifikatnya self-signed)

Pembeli agen kadang menerima URL berisi IP; jangan biarkan itu berakhir di halaman default nginx atau di-301 ke host
lain yang sertifikatnya tidak dikenal.

- **Let's Encrypt tidak menerbitkan sertifikat untuk alamat IP** (identifier-nya DNS). Untuk akses IP, pakai
  **self-signed dengan `CN=<ip>`** khusus pemeriksaan internal/operator; pembeli tetap diarahkan ke nama LE.
- **Port 80 catch-all harus menolak "host tak dikenal" dengan 301 ke host LE**, bukan menyajikan vhost pertama:
  setelah `listen [::]:80 default_server;` tambahkan `return 301 https://<host-le>$request_uri;` (cadangkan berkas
  dulu, `nginx -t`, reload). Tanpa itu `http://<ip>/` mendarat di situs lain milik server yang sama.
- Verifikasi dua-duanya: `curl -k -o /dev/null -w '%{http_code} %{size_download}' https://<ip>/` → `200` dengan ukuran
  SAMA seperti host LE, dan `curl https://<host-le>/` → `200` tanpa `-k`. Selisih ukuran = vhost berbeda yang tersaji.
- Jangan mengiklankan URL ber-IP di katalog/manifest/llms: browser akan menampilkan peringatan sertifikat, dan
  pemeriksa direktori mencatatnya sebagai endpoint tidak layak.

## 2. Cermin di hosting

- Cermin memuat rute, manifest, dan katalog yang SAMA; pembeli yang datang ke domain lama tidak boleh melihat versi basi.
- **Jangan bandingkan ukuran berkas untuk memutuskan unggahan.** Perubahan bernilai bisa sama panjang
  (`1000` → `3000`, `0.003` → `0.005`) sehingga terlewat dan mirror tetap harga lama tanpa satu pun galat.
  Unggah paksa, lalu verifikasi ISI live (`curl` + bandingkan field harga/versi), bukan `200` saja.
- Berkas baru di hosting bisa 404 beberapa puluh detik dari cache → selalu uji dengan `?cb=<epoch>`.

## 3. Gerbang mutu sebelum dipasarkan (urutannya mengikat)

1. **Latensi diukur dulu, harga dipasang kemudian.** Ukur SEMUA rute sekaligus: median, p90, maks.
   Batas keras jalur data 5 dtk (pembeli agen memasang timeout sendiri). Verdict model punya lantai
   TTFT ~0,9–1,0 dtk — jangan janjikan angka di bawah itu untuk jalur dingin.
2. **Pengukur latensi wajib hapus berkas keluaran tiap iterasi dan menuntut HTTP 200.** Sisa berkas
   iterasi sebelumnya membuat `http=000` terbaca sebagai "ok" dan angka median jadi palsu. Kriteria sah:
   `ok = (kode == "200") and ada field jawaban`.
3. Turunkan `CURLOPT_TIMEOUT` per sumber yang lambat (20 → 4–6 dtk) sebelum menambah cache; itu yang
   menurunkan p90 (terukur satu rute 9,4 s → 0,9 s).
4. Baru setelah lulus: harga di tiga tingkat, deskripsi, katalog, manifest, dan openapi diselaraskan.

## 4. Jebakan yang memakan waktu

- **Dua generator menulis jalur yang sama** → penulis terakhir menang; katalog yang sudah diperkaya bisa
  tertimpa katalog berskema pembangun situs (91 produk, 0 judul) tanpa galat. Urutkan unggahan: berkas
  paling diperkaya PALING AKHIR, lalu verifikasi per-medan di live.
- **CSS explorer**: `pre` di dalam grid memaksa kolom melebar (luber 496 px di 390 px). Pakai
  `grid-template-columns: minmax(0,1fr)` dan `min-width:0` pada anak grid; verifikasi dengan mengukur
  `scrollWidth-clientWidth` per elemen, bukan dengan mata.
- **Kunci dibaca dari tempat yang salah**: helper multi-model yang membaca `config.yaml` akan memakai kunci
  provider lain setelah provider diganti → 401. Baca kunci dari berkas kunci milik layanan itu.
- Halaman explorer sebaiknya dibangun ulang berkala oleh timer (mis. systemd 3 jam) dari katalog + hasil ukur
  terakhir, supaya angka di halaman selalu berasal dari pengukuran, bukan angka yang diketik.

## Halaman pasar: merchant & facilitator (kelas halaman setelah server)

Setelah `/p/<slug>.html` dan `/server/<host>.html`, dua kelas halaman yang menambah pintu masuk organik sekaligus jadi
pembanding jujur: **merchant** (`payTo`) dan **facilitator**. Keduanya dibangun dari data yang bisa diperiksa.

**Agregasi korpus tanpa memuat 180 MB ke RAM.** Snapshot katalog fasilitator (mis. `_bazaar.json`, satu array JSON)
dipecah streaming: baca potongan 4 MB, temukan `{`, potong objek dengan pencari kurung berimbang yang sadar
string/escape, `json.loads` per objek, sisakan ekor yang belum utuh. Cara ini menghitung 51.155 objek / 2.400 merchant
unik / 19 jaringan dalam hitungan detik di VPS 4 GB, sementara `json.load` seluruh berkas menggoda untuk OOM. Simpan
agregat (`data-merchant.json`: `{total_objek, merchant_unik, networks, top:[{payTo, resources, median, min, max,
networks, sample}]}`) supaya halaman bisa dibangun ulang tanpa memindai ulang.

**Sebaran harga pasar** dari korpus yang sama: regex `"maxAmountRequired":"<n>"` pada potongan berkas → `/1e6`, lalu
`median/p25/p75/p90` disimpan sebagai `price-market.json`. Klaim pembeda (mis. "3,3× di bawah median $0,0100") harus
berasal dari angka ini; "termurah" tanpa angka tidak bisa dipertahankan karena p25 tiap kelas berbeda.

**Aturan isi:**

- Merchant: peringkat + jumlah resource + median harga + jaringan, tabel top-100, satu halaman per merchant teratas
  (alamat penuh di URL, `word-break:break-all`), dan halaman milik sendiri ikut di daftar yang sama.
- Facilitator: **hanya yang teramati** (settlement pihak ketiga yang masuk ke dompet, atau alamat yang terlihat
  on-chain di tx kita). Halaman facilitator dari daftar nama pihak ketiga tanpa satu pun bukti = karangan yang mudah
  dibantah.
- Semua halaman baru masuk `sitemap.xml`, dan drop-in timer harus menyalin direktori baru (`p/ server/ merchant/
  facilitator/`) + sitemap/robots/llms — kalau tidak, halaman baru tidak pernah sampai docroot atau jadi basi.

**Jebakan tata letak:** header dengan 4–5 tautan nav + brand **meluber 55 px di 390 px** karena `flex` tanpa `wrap`.
Di blok mobile: `.nav{flex-wrap:wrap;height:auto;gap:9px;font-size:12px}`, `header{position:static}`, dan
`overflow-wrap:anywhere` pada kartu berisi alamat heksa. Ukur ulang tiap halaman (`scrollWidth-clientWidth`); luber
tidak terlihat dari screenshot.

## Beranda agent-first: urutan yang dipakai

Halaman depan katalog dinilai oleh dua pembaca sekaligus — agen yang mencari endpoint dan operator yang menilai
"produknya matang atau tidak". Urutan yang lolos keduanya:

1. **Hero = fakta, bukan slogan.** Eyebrow (protokol · jaringan · "no API key"), satu H1 yang menyatakan model
   dagangnya ("APIs an agent can buy one call at a time"), lalu lede yang menyebut jumlah endpoint + cara bayar +
   apa yang TIDAK perlu (signup/invoice/dashboard). Panel di kanan memuat empat angka: jumlah alat, harga terendah,
   median latensi, median pasar + rasio "kita N× di bawahnya".
2. **Blok `export API=…` + tiga langkah** (ask → pay → replay) memakai variabel, bukan URL mentah ber-IP; host
   mentah di dalam contoh kode membuat produk terlihat belum jadi. Kalau belum ada subdomain sendiri, tulis
   "host is a stable alias of the API server" satu baris di atas blok.
3. **Tiga kartu klaim** yang masing-masing bisa dibantah pembaca: harga vs persentil (dengan n sampel), latensi
   yang dicetak per alat, dan ledger on-chain. Jangan menaruh testimoni atau "mengapa kami" di sini.
4. **Katalog** (pencarian instan, filter kategori, urut termurah/tercepat, penghitung `N of M`), lalu **FAQ 4
   pertanyaan** yang menjawab pertanyaan operator agen, lalu footer berisi tautan mesin (`openapi.json`,
   manifest, `llms.txt`, `sitemap.xml`) dan bukti (`/onchain`, `/harga`).
5. **JSON-LD** `WebSite`+`SearchAction`, `ItemList` (30 teratas cukup), `FAQPage` dari daftar FAQ yang sama — satu
   sumber teks untuk halaman dan mesin.

Aturan visual yang membuatnya terbaca "elegan" dan bukan norak: near-black (`#07070b`) + satu gradien aksen
(cyan→indigo), hairline `#1e1f2b`, angka tabular, radius 12–16 px konsisten antara kartu dan tombol, tanpa animasi
selain transisi border/transform 150 ms, dan **nol aset luar** (logo/favicon lokal) supaya satu berkas = satu request.

**Gerbang kontras dihitung, bukan dinilai mata.** Sebelum deploy, jalankan skrip kecil yang menghitung rasio WCAG
tiap pasangan teks/latar dari nilai hex-nya dan gagalkan bila <4,5:1. Nilai yang lolos di build terakhir: lede
11,04 · muted 9,38 · dim 5,88 · komentar kode 6,69 · aksen 9,39–10,46. Warna redup yang "terlihat keren" di monitor
kita sering jatuh ke 3–4:1; itu bukan selera, itu angka.

**Jangan pertahankan tombol kecil di header mobile.** Satu tautan monospace (`openapi.json`) yang ikut nav akan
terpotong di 390 px walau nav sudah `flex-wrap`; sembunyikan di ≤560 px dan biarkan footer yang membawanya.

## Cermin situs di subfolder: tautan absolut wajib ditulis ulang

Menyalin `index.html` hasil build ke `/scan/` di hosting **merusak semua tautan**, karena build memakai path absolut
(`/p/…`, `/server/…`, `/openapi.json`) yang di domain hosting menunjuk akar, bukan subfolder. Resepnya:

1. Buat varian cermin dari berkas yang sama, lalu petakan prefix secara eksplisit:
   `/p/ → /scan/p/`, `/server/ → /scan/server/`, `/merchant/ → /scan/merchant/`, `/facilitator/ → /scan/facilitator/`,
   `/harga.html` → `/scan/harga.html`, `/openapi.json` → `/x402/openapi.json`, `/coba.php` → `/x402/coba.php`,
   `logo/favicon` → `/scan/…`. Setelah rewrite, hitung sisa tautan absolut yang belum dipetakan (harus 0).
2. Unggah juga aset yang baru dirujuk (`logo.png`, `favicon.png`, halaman statis) — tautan yang benar tetap 404
   kalau berkasnya tidak ikut.
3. Simpan `index.html` lama sebagai `index-lama.html` (rename lewat FTP) sebelum menimpa; halaman lama adalah
   satu-satunya jalan pulang bila hasil rewrite salah.
4. Verifikasi lewat proxy (IP VPS sering ditantang WAF hosting): beranda 200 + empat tujuan tautan (satu halaman
   alat, satu halaman server, satu halaman statis, satu spec) harus 200 dengan ukuran wajar.

Tautan di dalam blok kode **tidak** ikut ditulis ulang — URL API di contoh `curl` memang harus menunjuk origin
primer, bukan cermin.

## Kecepatan: cara mengukur, apa yang menang, apa yang sia-sia

**Ukur tiga fase terpisah, jangan satu angka total.** `curl -w '%{time_namelookup} %{time_connect} %{time_appconnect}
%{time_starttransfer} %{time_total}'` (median 5–8 run) memisahkan DNS, TCP, TLS, TTFB, dan total. Pada origin VPS:
DNS 12–43 ms · TCP ≈ DNS · TLS 33 ms · TTFB = TLS + 0,4–0,6 ms · total 34 ms ⇒ **aplikasi bukan hambatan**.
Halaman statis dari loopback 0,47 ms menegaskan hal yang sama. Kalau TTFB ≈ time_appconnect, berhenti mengoptimalkan PHP.

**Pengungkit yang terbukti (angka sebelum → sesudah):**

1. TLS resumption: `ssl_session_cache shared:SSL:50m; ssl_session_timeout 1d; ssl_session_tickets on;
   ssl_early_data on;` → handshake kedua 221 ms → **35 ms**. Tanpa ini setiap panggilan membayar handshake penuh.
2. `keepalive_timeout 75s; keepalive_requests 1000; tcp_nodelay on; open_file_cache max=2000 inactive=60s;`
3. gzip: `gzip on; gzip_vary on; gzip_comp_level 5; gzip_min_length 512; gzip_types application/json … text/html;`
   → JSON terbesar 311.687 → 55.600 B, spec 113.360 → 16.063 B, beranda 69.396 → 18.998 B.
4. Cache statis per-lokasi (JANGAN global): `location = /openapi.json {add_header Cache-Control "public, max-age=3600";}`,
   `location = /delta.json {… max-age=300;}`, `location ~ ^/(p|server|merchant|facilitator)/ {expires 1h;}`.
   Rute `.php` berbayar tetap `no-store` — kalau tidak, pembeli bisa menerima harga/angka lama.
5. OPcache produksi di pool FPM: `opcache.validate_timestamps=0`, `opcache.memory_consumption=192`,
   `opcache.max_accelerated_files=20000`, `opcache.jit_buffer_size=64M`, `realpath_cache_ttl=600`. Verifikasi dari
   **`php-fpm8.1 -i`**, bukan `php -i` (CLI punya ini sendiri dan akan menampilkan nilai lama).

**Yang sia-sia, jangan diulang:**

- **Microcache 402 di nginx.** Balasan berbayar memuat `Vary: *` + `Set-Cookie` sehingga nginx menolak menyimpan
  (selalu `x-cache: MISS`, bahkan setelah `fastcgi_ignore_headers Cache-Control Expires Set-Cookie`). Kalau pun berhasil,
  penghematannya <1 ms karena aplikasi 0,4 ms. Lebih baik cabut daripada meninggalkan "optimasi" yang menipu.
- **`ssl_stapling on` pada sertifikat Let's Encrypt** hanya memunculkan peringatan `no OCSP responder URL`; harmless,
  jangan dikejar sebagai masalah.

**Sesudah mengubah `location`/`add_header`: verifikasi header LIVE.** `nginx -T` bisa menunjukkan blok baru sementara
balasan masih memakai header lama sampai `systemctl restart nginx` (reload tidak menerapkannya pada kasus ini). Bukti
yang sah: `curl -sD- -o/dev/null <url> | grep -i '^cache-control'` menampilkan nilai baru.

**Sisa jalan hanya jaringan, dan itu keputusan pemilik domain:** DNS `api.<domain>` → IP origin (hosting 1,29–1,80 s vs
origin 0,034 s), HTTP/3/QUIC (butuh nginx ≥1.25 atau tepi lain), atau edge anycast (TLS diterminasi dekat pembeli).
Jangan menjanjikan perbaikan dari sisi PHP untuk keluhan kecepatan selama TTFB ≈ handshake.

## 1e. Sesudah pindah nama: alias jalur lama, `/etc/hosts`, dan verifikasi dua vhost

**Alias untuk entri katalog berbentuk salah.** Katalog pihak ketiga menyimpan URL apa adanya; entri lama bisa berbentuk
`/x402/delta.json.php` atau `/x402/coba?tool=gas.php` (rute gratis yang didaftarkan dengan akhiran `.php`) dan akan 404
selamanya. Pasang alias di SETIAP blok 443 yang melayani nama itu — bukan hanya satu:

```nginx
location = /x402/delta.json.php { return 301 https://<origin>/delta.json; }
location = /x402/coba          { return 302 https://<origin>/coba.php?tool=gas; }
```

Jebakan yang terukur: `server_name` pertama di berkas biasanya milik blok **port 80**, jadi menyisipkan `location`
di sana tidak berpengaruh pada 443; dan menambahkan blok yang sama dua kali menghasilkan `nginx -t` →
`duplicate location "/x402/coba"` yang membuat reload GAGAL (konfigurasi lama tetap melayani, jadi gejala tampak
"tidak ada perubahan"). Urutan aman: hapus semua baris alias, sisipkan SEKALI tepat setelah `server_name` di blok
`listen 443 ssl`, `nginx -t`, baru reload.

**`/etc/hosts` untuk pengukuran dan panggilan internal.** Origin milik sendiri butuh nama yang menunjuk ke dirinya:
```
<ip-origin>   <domain> www.<domain>
<ip-hosting>  mcp.<domain> push.<domain>
```
Tanpa entri pertama, skrip internal (paket/kelas, pengukur latensi) memanggil domain → kena cache resolver lama atau
WAF hosting (terukur: paket jatuh ke 0/5 anggota, 9,1 dtk). Subdomain pengelola (MCP, push) SENGAJA dibiarkan di
hosting — memindahkannya memutus panel yang dipakai mengelola berkas. Jangan menaruh dua baris untuk host yang sama:
entri lama menang dan semua pengukuran jadi salah tanpa galat.

**Pengukur latensi harus ikut skema baru.** Setelah port 80 domain menjadi 301 → https, pengukur yang memakai
`http://127.0.0.1/...` membaca `301` untuk semua rute dan melaporkan `ok 0/99`, `median None` — bukan produk rusak,
tapi skema URL pengukurnya. Ganti ke `https://127.0.0.1` + `curl -k` + header `Host`, lalu ulangi.
