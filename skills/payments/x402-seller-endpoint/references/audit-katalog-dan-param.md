# Audit katalog & parameter (lakukan sebelum menyalahkan "tidak ada pembeli")

Alat di /root/ladang-dana/x402-new (semua stdlib, jalur-dalam lewat header `x-inside`):
- `audit_penuh.py` — gerbang luar + jalur bayar untuk SEMUA endpoint di manifest.
- `audit_pisah.py` — memisahkan kode rusak dari input uji yang salah (baca param dari kode sendiri).
- `pasang_sample2.py` — tulis `params_valid` + `sample_call` ke katalog, HANYA yang terbukti jalan.
- `perbaiki_params.py` / `perbaiki_params3.py` — turunkan parameter wajib dari pesan galat endpoint lalu ulangi
  sampai `ok:true`; `perbaiki_params3.py` memakai peta nilai eksplisit per slug (alamat, mint, domain, pair, tx,
  cron, jwt, `#hex`).
- `ukur_produk.py` — ukur SEMUA produk (ms, byte, cuplikan) dan terbitkan `/status.json` publik.

Acuan terakhir (93 entri katalog): gerbang luar **91/91 produk = 402 lengkap** (payTo, harga, how_to_pay,
accepts) tanpa kebocoran; jalur-dalam **91/91** 200+ok, median 188 ms, p90 934 ms.

Yang wajar dan JANGAN dianggap cacat:
- `delta.json` = cermin gratis (bukan endpoint berbayar).
- `directory-delta` = endpoint tanpa parameter (memang begitu).
- Nama seperti `coba?tool=gas` yang masuk daftar katalog = artefak nama berkas saat diukur (`coba?tool=gas.php` →
  404). Kecualikan dua kelas ini dari hitungan persentase, kalau tidak "91/93" terbaca seperti ada produk rusak.

**`preflight` dan `probe` sudah punya cabang `x-inside`.** Keduanya berkas lama bergerbang sendiri (tidak
meng-`include lib-x402.php`), jadi cabang dalamnya dipasang langsung di berkasnya: baca kunci
`/home/databotm/x402-inside.key` lalu bandingkan dengan `hash_equals` terhadap header `x-inside`, dan blok
verify+settle dibungkus `if (!$__dalam) { … } else { $used = ['name'=>'inside']; $s = ['success'=>true, …]; }`.
Sesudah itu keduanya ikut teraudit (`ok:true`, `facilitator: inside`) sehingga tidak ada lagi rute yang
"tidak bisa diuji". Tanpa cabang itu, audit selalu melaporkan keduanya `butuh-bayar` dan menutupi cacat nyata
di berkas lain.

Cacat kelas nyata yang ditemukan: **metadata parameter kosong** — pembeli membayar lalu dapat galat
karena tidak tahu param wajib. Contoh yang harus dipakai (dari kode/enum endpoint sendiri):
`paid.php?r=isp` · `blockinfo?chain=base&block=latest` · `priceimpact?pair=<alamat pool V2>&chain=ethereum&amount=1`
· `pricebench?class=security&price=0.002` · `fundingrate?inst=BTC-USDT-SWAP` · `rpcfleet?chains=base`
Perbaikan = isi `params_valid` + `sample_call` yang SUDAH diuji, lalu unggah `katalog.json`.

## Menurunkan `params_valid` dari pesan galat (cara yang bekerja)

Katalog yang hanya berisi `sample_call` tanpa `params_valid` membuat pengukuran melaporkan puluhan rute "rusak"
pushalanya input yang tidak lengkap. Alur yang terbukti menaikkan cakupan 52 → 91 dari 91 produk:

1. Panggil dengan parameter yang ada sekarang (jalur-dalam), baca `error` dan `example`.
2. Ambil nama parameter dari pola `parameter_<nama>_required` (kadang tanpa garis bawah: `parameter_tokenrequired`).
3. Isi nilainya dari peta nama→nilai sah: `address`/`wallet`/`token`/`contract` → USDC Base (huruf kecil),
   `mint` → USDC Solana, `pair`/`pool` → pool V2 yang benar-benar ada di rantai itu, `domain`/`host` → domain sendiri,
   `url` → `https://example.com`, `chains`/`chain` → `base`, `tx`/`hash` → tx nyata, `symbol` → `USDC`,
   `cron` → `*/5 * * * *`, `value` → `1048576`, `fg`/`bg` → `#000000`/`#ffffff`.
4. Ulangi sampai `ok:true` (maks 4–5 putaran). Kalau galat berikutnya berbunyi nilai-tidak-sah
   (`color_invalid`, `not_jwt`, `url_unreadable`, `rdap_failed`, `chain_not_supported`), ganti NILAI, bukan nama.
5. Simpan hanya rute yang terbukti `ok:true`; rute yang tetap gagal dicatat di laporan dengan galat aslinya
   (bukan disembunyikan).

Jebakan yang memakan waktu:
- **Nilai yang mengandung `#`/spasi/`{` wajib di-URL-encode** saat membangun query. Mengirim `%23000000` lalu
  meng-encode lagi di klien menghasilkan `%2523…` → `color_invalid` yang tampak seperti endpoint rusak.
- **Deteksi sukses jangan memakai substring** (`'"ok": true'`): JSON terbit tanpa spasi (`{"ok":true`) sehingga
  deteksi substring melaporkan **0/91** padahal semua sehat. Parse JSON lalu `data.get("ok") is True`.
- **Periksa ISI item, bukan hanya `count`.** Endpoint daftar bisa membalas `ok:true` + jumlah benar sambil membawa
  medan agregat di dalam tiap item (mis. kunci `dorks` berisi label ringkasan pada semua elemen, padahal medannya
  harus `dork` per item). Uji yang menangkapnya: ambil `result[0]` dan `result[1]`, lalu tuntut tiap medan punya
  nilai berbeda antar-elemen; medan yang IDENTIK di semua elemen adalah label agregat yang bocor ke dalam item.
  Nama kunci juga diperiksa terhadap yang dijanjikan katalog/`returns` — ganti nama kunci di endpoint, jangan cuma
  di halaman.

## Dua katalog: halaman mengambil dari `gen/katalog.json`

Pembangun situs membaca `gen/katalog.json`, sedangkan skrip pendaftaran/penyemai membaca `katalog.json` di akar.
Menulis harga hanya ke salah satu membuat LIVE tidak konsisten: tantangan 402 sudah `10000` tetapi halaman produk
masih mencetak `$0.003` — tanpa satu pun galat. Setiap perubahan harga/judul wajib ditulis ke DUA berkas lalu
halaman dibangun ulang, dan diverifikasi dari HTML LIVE (`<b>$…</b>`), bukan dari katalog di disk.

Aturan uji:
1. Nilai contoh harus dari daftar sah kode endpoint sendiri (`ambil('x')`, enum, regex) — bukan tebakan,
   kalau tidak yang tampak "CACAT-BENAR" sebenarnya input salah.
2. Endpoint butuh alamat (pool/kontrak) → pakai pool/kontrak yang BENAR-BENAR ada di rantai itu.
3. `mcp_full.py tulis <lokal, jauh>` (LOKAL dulu); `baca <jauh> <lokal>`.
4. Baca-balik lewat URL dengan cache-buster `?cb=<epoch>`; berkas baru bisa disajikan dari cache.
5. Kalau `x-inside` dibalas 402 → bandingkan sha256 kunci lokal vs `/home/databotm/x402-inside.key`,
   lalu cek berkas endpoint itu benar-benar memakai `lib-x402.php` atau bergerbang sendiri.
6. **Seluruh audit WAJIB lewat proxy (atau browser), dan hasilnya wajib menyebut IP keluar.** Kalau tidak, audit
   melaporkan "semua rute HTML 12 KB" padahal endpoint sehat: IP VPS diblok WAF hosting, sedangkan pembeli tidak.
   Alat: `uji_lewat_proxy.py` (baca `sample_call` dari katalog → panggil dengan header `x-inside` → ringkas
   ok/kosong/galat + median/p90/maks latensi, tulis `uji-proxy.json`).
7. **`sample_call` berisi PERINTAH curl utuh, bukan URL.** Mengurai query dari string itu apa adanya (urlsplit atas
   seluruh teks) menghasilkan puluhan "galat" palsu — terukur 43 dari 91 dikira rusak, padahal penyebabnya parser.
   Ambil dulu URL-nya: `re.search(r"https?://[^'\"]+", sample_call)`, baru urai query dari hasil itu. Bandingkan
   88/91 (parser benar) vs 47/91 (parser salah) sebelum menyimpulkan ada produk rusak.
8. **Bangun manifest OFFLINE dari `katalog.json`**, jangan dengan memanggil tantangan 402 dari domain sendiri:
   `build_manifest2.py` menyusun `resources[]`+`items[]` dari harga/deskripsi katalog (instan, deterministik), lalu
   unggah ke DUA jalur (`.well-known/x402.json` akar + `/x402/.well-known/x402.json`). Versi yang menarik tantangan
   live gagal total saat WAF memblok (91 panggilan × timeout) dan meninggalkan manifest BASI tanpa galat.

## Membangun paket kelas (bundle) yang hijau semua

Bentuk: satu berkas `kelas.php` berisi `$KELAS = ['sec' => [...], 'web' => [...], …]` + lima pembungkus tipis
`paket-sec.php … paket-agent.php` yang hanya men-set `$_GET['cat']`. Satu gerbang 402 di pembungkus, anggota dipanggil
lewat jalur-dalam (`x-inside`) ke origin SEKARANG, jawaban digabung + `summary{members, ok, failed, failed_members,
epoch_ms}`.

Urutan yang bekerja (jangan dibalik):

1. **Pilih kelas dulu, lalu anggota yang lulus dengan SATU target khas kelas itu.** Uji tiap paket lewat
   `curl -H 'Host: <origin>' -H "x-inside: $K" http://127.0.0.1/paket-<c>.php?<q>` dan baca `summary`.
   Anggota yang menuntut jwt/JSON/teks bebas/feed tertentu dikeluarkan — bukan ditambal dengan nilai palsu.
2. **Derivasi alias parameter di dalam `kelas.php`, sebelum `http_build_query`:**

   | diterima | turunkan |
   |---|---|
   | `token` = `0x`+40hex | `address`, `contract` |
   | `url` | `urls` (beberapa anggota menamainya jamak), `host`, `domain` |
   | kosong | `chain=base` |

   Sisipkan blok ini TEPAT sebelum baris `$query = http_build_query($forward);`. `str.replace` multi-baris sering
   meleset karena indentasi dan tidak memberi galat — sisipkan berdasarkan nomor baris, lalu `php -l`.
3. **Basis URL anggota wajib menunjuk origin yang berlaku.** Klaim lama yang masih menunjuk host hosting membuat
   seluruh anggota 403 WAF sementara paket sendiri tetap 402 (terlihat sehat dari luar).
4. Verifikasi hasil (angka yang dipakai sebagai bukti): paket-sec 471 ms/5-of-5 · paket-web 366 ms/5-of-5 ·
   paket-crypto 2.278 ms/5-of-5 (5 panggilan on-chain berurutan) · paket-dev 55 ms · paket-agent 122 ms.
5. Katalog: satu entri per paket (`category: bundle`, `params_valid` sesuai kelas, `returns` menyebut `summary`), harga
   ≈2× harga satuan; halaman produk `/x402/p/paket-*.html` + seksi "Packs" di beranda dibuat dari katalog yang sama,
   jadi tambahkan entri ke `katalog.json` DAN `gen/katalog.json` sebelum rebuild.

Jebakan halaman: menyuntik seksi baru ke berkas hasil generator (`deploy_situs.py`) harus dilakukan SESUDAH blok lain
(Flagship) disisipkan — menaruh sisipan sebelum blok itu membuat penanda `</h2>` belum ada sehingga `str.replace`
tidak menemukan apa pun dan seksi baru hilang tanpa galat. Buktikan dengan menghitung penanda di HTML LIVE.

## Satu sumber kebenaran: audit nyata, bukan katalog kurasi

Gejala yang terukur: halaman katalog menampilkan angka jauh di bawah jumlah produk nyata (mis. `91` di beranda,
`46` entri di `katalog.json`, padahal `191` berkas `.php` di docroot dan `140` resource di manifest). Tidak ada
produk yang hilang dari server — yang menyusut adalah **katalog**, karena `katalog.json` adalah berkas kurasi
lama yang tidak pernah disinkronkan dengan manifest maupun docroot. Menambah produk baru ke berkas itu hanya
mewariskan pemangkasan lama.

Aturan: **katalog dibangun dari hasil audit 402, bukan dari berkas kurasi.**

1. Audit SEMUA berkas `.php` di docroot (kecuali `lib-*`, `_*`, `proxy.php`, `beli.php`) dengan permintaan luar
   tanpa header bayar; catat `http`, `accepts[0].description`, `maxAmountRequired` per rute ke `audit-katalog.json`.
2. Klasifikasi hasil: `402` = produk jual · `200` = gratis sah (`coba.php`) **atau cacat** (berkas uji / pustaka
   internal yang terbuka) · `403` = sengaja ditutup · `400` = butuh body (mis. JSON-RPC) · `5xx` = rusak.
3. Buang dari docroot setiap berkas uji/sisa yang membalas `200` dan setiap pustaka internal (`safety-lib`,
   `pintu-hook`, `n1`, `n2`, `p1`, `t`, `kelas_uji`): pindahkan ke folder cadangan di luar docroot, jangan hapus
   permanen, lalu buktikan `404` sesudahnya. Berkas `402` karangan yang tidak menyajikan data (`n1`/`p1` gaya
   `echo {'ok':true,'x402':1}`) juga harus dibuang — ia menggelembungkan jumlah "produk" tanpa bisa dibeli.
4. Bangun katalog final dari rute `402` hasil audit; deskripsi diambil dari `accepts[0].description`
   (BUKAN `extensions.bazaar.description`, sering kosong), harga dari `maxAmountRequired`.
5. **Judul = fungsi tool, bukan slug.** Agen lain memilih berdasarkan judul/deskripsi, jadi `airdropscan`
   diganti frasa fungsi: buang kata pembuka (`Return`/`Get`/`Fetch`/`Check`/`Real-time`), ambil maks 7 kata inti,
   buang kata sambung di ujung, buang akhiran ` by <vendor>` dan kurung menggantung. Judul < 8 karakter = pakai
   Title Case slug.
6. Angka di beranda/`<title>`/meta/JSON-LD wajib diturunkan dari katalog final yang sama — angka tulisan tangan
   (`91 endpoints`) adalah sumber kebohongan kedua setelah katalog kurasi. Sapu dengan `grep -c '\b<angka>\b'`
   sampai nol, lalu verifikasi dari HTML LIVE.
7. Sesudah rebuild: hitung kartu di HTML live (`grep -c '<article class="kartu"'`) harus sama dengan jumlah entri
   katalog; cek luber horizontal 0 px di 1440 dan 390 serta 0 galat konsol; cek tidak ada deskripsi kosong dan
   tidak ada harga 0 yang bukan produk gratis.

## Bahasa katalog: Inggris penuh, parameter lewat alias

Katalog ini dibaca agen asing, jadi seluruh teks tampil berbahasa Inggris — judul halaman, lede, label statistik
(`endpoints`, `new`, `categories`, `lowest price`), placeholder pencarian, opsi urut, chip kategori, badge (`NEW`),
tautan (`open endpoint →`), empty state, footer, dan meta description. Teks Indonesia di salah satu elemen itu
membuat katalog terbaca bukan untuk mereka.

Urutan perbaikan yang bekerja:

1. **Terjemahkan katalog dulu (data), baru UI (generator).** Deteksi produk berbahasa Indonesia dengan daftar kata
   fungsi (`dan|atau|dengan|untuk|dari|yang|hasil|angka|jalur|laporan|berkas|skor|paket|umur|rantai|terakhir|judul|semua|halaman|palsu|asli|deteksi|bisa|jadi|dipakai|tanpa kredensial`). Detektor berbasis kata fungsi
   ini memberi 20 kandidat dari 170 produk; sesudah diterjemahkan, ulangi sampai **0**.
2. **Normalisasi kategori, jangan biarkan chip dobel.** Pemetaan yang dipakai: `inti`→`core`, `lain`→`other`,
   `riset`→`research`, `sec`+`security`→`security`. Chip ganda (`research` dan `riset` berdampingan) adalah tanda
   kategori belum dinormalkan, bukan tanda dua domain berbeda.
3. **Nama parameter: alias di kode, bukan label di tampilan.** Parameter lama tetap harus diterima:
   `$_GET['category'] ?? $_GET['kat']`, `$_GET['engine'] ?? $_GET['mesin']`, `$_GET['signal'] ?? $_GET['tanda']`,
   `$_GET['package'] ?? $_GET['paket']`. Ubah di berkas endpoint, `php -l`, lalu uji jalur-dalam dengan nama BARU
   (`?category=spec`, `?signal=pwn`, `?package=requests&eco=pypi`) dan pastikan `200 ok:true`. Sinkronkan juga
   `params` di katalog final + manifest, kalau tidak contoh yang ditampilkan ke pembeli memakai nama lama.
4. **Alias tampilan untuk parameter produk lama yang tidak boleh diubah** (endpoint lama yang sudah punya pembeli):
   petakan saat render, bukan di API — `kat`→`category`, `mesin`→`engine`, `tanda`→`signal`, `paket`→`package`,
   `batas`→`limit`, `uji`→`test`, `kelas`→`class`, `maks`→`max`, `arah`→`direction`, `jumlah`→`count`.
   Tangani juga nama gabungan (`maks_word`→`max_words`) karena alias per-item tidak menangkapnya.
5. **Nilai contoh placeholder ikut diterjemahkan** (`nilai`→`value`); placeholder berbahasa Indonesia di blok
   `curl` terbaca seperti parameter asli oleh agen.
6. **Verifikasi pada TEKS TAMPIL, bukan seluruh HTML.** Buang `<script>`/`<style>` lalu cari kata Indonesia:
   sisa yang muncul semestinya hanya nama kelas CSS internal (`class="baru"`, `data-kat`, `class="buka"`) — itu
   boleh tetap, karena tidak terlihat dan tidak dibaca agen; mengganti nama kelas berisiko memutus filter JS.
   Sesudah perubahan: hitung kartu di HTML live, luber horizontal 0 px di 1440 & 390, 0 galat konsol.

## Penyemai berbayar: hitung dulu, bayar kemudian

Sebelum `--kirim`, pastikan skrip: (a) menyaring `BUKAN_PRODUK` (`coba?tool=gas`, `delta.json`), (b) membaca jurnal
`ok:true` secara SEGERA sebelum tiap pembayaran (bukan sekali saat impor — itu yang membuat 11× pembayaran per paket),
(c) membentuk daftar "belum" dengan menyaring jurnal + `BUKAN_PRODUK`. Pelaporan "sudah terindeks" juga wajib menyaring
host: katalog `?payTo=` memotong ~100 entri dan masih memuat host lama, jadi tanpa filter host angkanya bisa "99/99"
padahal origin baru nol. Angka sah = slug dari origin baru yang muncul di katalog, dan sesudah saringan semacam itu
barulah "BELUM: n" bisa dipercaya.
