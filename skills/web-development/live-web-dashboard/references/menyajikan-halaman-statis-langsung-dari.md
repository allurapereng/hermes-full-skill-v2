## Menyajikan halaman statis langsung dari panel induk (tanpa upstream)

Kalau yang dibutuhkan cuma satu halaman (bukan app ber-port sendiri), jangan bangun server baru — sisipkan rute
di `panel.py`. Lebih murah, ikut `no-store` otomatis, dan tidak menambah proses yang bisa mati.

1. **Backup berkasnya dulu**: `cp panel.py panel.py.bak-<tag>-$(date +%Y%m%d%H%M)`. Panel ini melayani semua
   panel lain; satu salah indentasi = semua panel 500.
2. **Sisipkan blok rute sebelum rute lain yang sudah ada** (mis. sebelum `if u.path in ("/scand", "/scand/"):`),
   bukan di ujung `do_GET` — di ujung mudah dilewati `return` sebelumnya.
3. Sajikan HTML dari disk dengan `self._kirim(200, f.read(), "text/html; charset=utf-8")`, dan data JSON di rute
   bersaudara (`/nama/data`) dengan `application/json`. Jangan merakit HTML di dalam `panel.py`.
4. **Restart `anazmedia`**, lalu verifikasi TIGA jalur: `127.0.0.1:8080/<nama>`, `http://<ip-publik>:8080/<nama>`,
   dan `/<nama>/data` → ketiganya 200 dengan `content-type` yang benar.
5. **Auto-refresh lewat `fetch('/nama/data')` + `setInterval`, bukan `<meta refresh>`.** Refresh penuh
   mengagetkan halaman dan menghapus posisi scroll operator; fetch JSON cuma mengganti angka.
6. Data halaman dibangun **berkala oleh proses yang sudah ada** (loop PM2 proyeknya), bukan dihitung di dalam
   handler GET — handler yang menghitung ulang menggantung saat sumber luar lambat.
7. **Pisahkan irama refresh menurut berat data.** Angka yang bergerak (harga/status live) boleh `setInterval` 1,5–2 dtk
   dan dibaca dari **snapshot kecil** yang ditulis proses pemilik koneksi WS (maks 1×/detik); skor/analisa yang butuh
   hitung ulang cukup 20 dtk; kontrol/setelan 20 dtk. Satu interval untuk semua = panel terasa mati atau rate limit jebol.
   Pola lengkap (WS → snapshot → poll, fallback REST, verifikasi dua curl) di `references/live-feed-panel.md`.
8. **Suntik angka real-time ke payload analisa** (`live_price`, `live_ts`) dan di frontend pakai `d.live_price || d.price`,
   supaya harga dan skor tidak pernah tampil dari dua waktu berbeda.

### Rute kontrol (POST) di panel induk

Tombol ON/OFF, simpan setelan, dan kill switch dikerjakan lewat **handler POST sendiri di `panel.py`**, bukan app baru:

1. Sisipkan blok `if _u0.path.startswith("/<nama>/")` di **awal `do_POST`**, sebelum rantai proksi yang sudah ada —
   tiap blok proksi berakhir `return`, jadi blok yang ditaruh belakang tidak akan pernah dieksekusi.
2. Baca body dengan `n = int(self.headers.get("Content-Length") or 0)` lalu `json.loads(self.rfile.read(n) or b"{}")`;
   balas JSON `{ok: true, ...}` supaya frontend bisa menampilkan hasilnya.
3. **Panel tidak boleh menghitung ulang logika pemilik state.** Impor modul engine lewat `importlib.util.spec_from_file_location`,
   pakai `load()/metrik()/CFG`-nya, lalu sajikan. Dua implementasi rumus (panel + engine) akan menyimpang dan panel
   menampilkan angka yang tidak pernah dipakai bot.
4. Tulis setelan ke berkas override milik engine (`state/params_override.json`), jangan menulis ke sumber aslinya — dan
   UI wajib menyebut bahwa perubahan berlaku pada siklus berikutnya, bukan instan.
5. Verifikasi tiap aksi kontrol dengan `curl -X POST -H 'Content-Type: application/json' -d '…'` lalu baca ulang GET-nya;
   tombol yang tampak "berhasil" tanpa perubahan state adalah bug paling mahal di kelas panel kontrol.

### Panel akun bursa (angka uang asli, sumber lambat)

Panel saldo/posisi bursa memanggil API bertanda tangan lewat Tor (5–20 dtk per respons). Tiga aturan supaya panel tidak ikut mati:

1. **Jangan panggil API lambat di dalam handler GET.** Server panel single-threaded: satu panggilan yang menggantung menahan semua panel lain dan `curl` membalas **`000` tanpa body** (bukan 500). Bangun snapshot di proses PM2 terpisah (`live_api.py --loop` → `trade_live_akun.json` tiap 15 dtk); handler cukup `json.load` berkas itu. Verifikasi dengan `curl -o /dev/null -w '%{http_code} size %{size_download}'`.
2. **Cek tabrakan rute sebelum menambah.** `/trade/live` sudah dipakai feed harga, jadi blok baru dengan path sama tidak pernah dieksekusi (blok `if` pertama menang) — gejalanya respons JSON lama yang tetap 200. `grep -n 'u.path == "/' panel.py` dulu, lalu pakai subpath berbeda (`/trade/live/akun`).
3. **`panel.py` tidak punya `self._json`.** Handler yang memanggilnya melempar `AttributeError` sebelum header ditulis → koneksi ditutup, `curl` melihat `000`/`size 0` tanpa pesan galat. Pakai `self._kirim(200, json.dumps(data).encode(), "application/json")` untuk sukses maupun error.
4. **Statistik uang asli diambil dari bursa, bukan dari state bot.** `GET /fapi/v1/income?incomeType=REALIZED_PNL` + `COMMISSION` memberi menang/kalah, PnL realisasi, dan fee yang benar-benar dibayar; ledger bot hanya mencatat niat entry. Panel live wajib memisahkan realisasi vs uPnL dan **menyembunyikan histori paper** (`display:none` pada kartu paper) supaya satu panel tidak mencampur dua jenis uang.
5. **Tombol TUTUP wajib dibuktikan efeknya**: POST → server memanggil `tutup()` (batalkan algo + MARKET reduceOnly) → GET ulang dan pastikan posisi hilang. Uji jalur dulu dengan simbol **tanpa** posisi (harus `{ok:false}`, bukan 500) supaya pengujian tidak menutup posisi nyata.
6. **Harga live di tabel posisi = patch sel, bukan render ulang tabel.** Sediakan satu rute ringan yang mengambil **semua** simbol posisi dalam satu panggilan (mis. `/trade/px-live?k=BTC,RSR,PUMP`) dengan cache server 1 dtk, lalu di frontend poll 1 dtk dan tulis ulang hanya `#px-<koin>`, `#up-<koin>`, `#ro-<koin>` (harga/uPnL/ROE). Render ulang `<tbody>` tiap detik membuat tabel berkedip dan menghapus seleksi/scroll operator. **Pisahkan sumber tampilan dari sumber keputusan:** TP/SL diputuskan oleh loop engine (20–60 dtk), harga 1 dtk hanya untuk mata — jangan biarkan polling cepat ikut mengeksekusi exit.
7. **Panel uang mainan wajib memisahkan tiga angka: PnL kotor, fee, PnL net.** Fee bursa (0,05% × 2 sisi taker) harus terlihat sebagai baris sendiri dan dipotong di net; laporan yang hanya menampilkan net membuat operator menuduh angkanya salah saat gross dan net berbeda. Equity wajib `saldo + Σmargin posisi + uPnL` — memakai `saldo + uPnL` saja membuat drawdown tampak 75% padahal modal utuh.

### Panel grafik candle (canvas) — candle + EMA + garis entry/SL/TP

Panel analisa koin/BTC dinilai operator dari **garis nyata + angka nyata**, bukan dari kartu skor.
Aturan minimum yang sudah diterima:

1. **Gambar candle + minimal 3 EMA (20/50/200) + garis level** (zona entry, SL, TP1, TP2) + garis harga terakhir
   berlabel angka di sumbu kanan. Setiap garis wajib punya angka; label tanpa angka = keluhan pertama.
2. **Presisi harga wajib adaptif** (`float(f"{x:.6g}")`), bukan `round(x,1)`: modul analisa yang membulatkan
   ke 1 desimal menghancurkan level koin murah (0,53 → 0,6) sehingga zona entry mustahil dibaca. Uji dengan
   koin <1 dan >10.000 sebelum menyatakan selesai.
3. **Zoom & layar penuh per blok**: state jumlah candle (30–200) + tombol `−`/`+`/`Auto`/`Full`. Fullscreen API
   ditolak di Chrome headless → sediakan fallback class `.full{position:fixed;inset:0}`; ukur canvas sebelum/sesudah.
4. **Dua irama refresh**: rute harga ringan (`/nama/px`) dengan cache server 1 dtk dipoll 1 dtk, payload analisa
   berat dipoll 5 dtk. Jangan tarik candle+indikator tiap detik.
5. **Verifikasi canvas dengan piksel**, bukan status HTTP: sampling `getImageData` lalu hitung piksel non-latar
   + warna dominan (kuning EMA20, merah/hijau candle). Canvas kosong tetap 200.
6. Halaman multi-instrumen: hasilkan kartu dari array konfigurasi + prefix id (`px-a`, `px-b`), kontrol per blok;
   jangan salin markup per koin (id yang meleset = satu blok diam).
7. **Kontrol di kartu yang dibuat lewat `innerHTML` wajib event delegation.** `document.querySelectorAll('.tools button')`
   yang dijalankan saat parse berjalan **sebelum** kartu ada, jadi tidak ada handler yang terpasang: tombol tampil,
   tidak ada error di console, dan tidak ada reaksi saat diklik (gejalanya "tombol panel kedua mati"). Pasang satu
   listener di `document` lalu baca `ev.target.closest('[data-act]')` + `data-b` (id blok). Uji dengan klik nyata per blok
   dan bandingkan state-nya (`150 → 200 candle`), bukan hanya melihat tombol ada di DOM.
8. **Reset histori panel live = watermark, bukan hapus.** Untuk "bersihkan histori", tulis `RESET-SEJAK.json` berisi
   `{ms}` dan filter sumbernya (`income` bursa) dengan `time >= ms` di proses statistik; arsipkan ledger/state lama ke
   `arsip-reset-<stempel>/`. Menghapus berkas saja tidak cukup — proses akan menulis ulang histori lama dari API pada
   siklus berikutnya, dan operator melihat "reset tidak bekerja". Reset **tidak boleh** menyentuh posisi/order terbuka.

Resep lengkap (kontrak JSON, `rpx`, sketsa canvas, snippet uji piksel, jebakan `const` ganda & narasi sisi):
`references/chart-panel.md`.

### Panel sinyal berwarna (LONG hijau / SHORT merah) + notifikasi perubahan-saja

Panel yang menyodorkan **keputusan** (bukan sekadar data) dinilai dari warna dan angka eksekusi, bukan jumlah indikator.

1. **Warna mengikuti arah, bukan tema.** Kartu LONG: `border-left` hijau + badge hijau + bar keyakinan gradasi hijau;
   SHORT: merah. Uji dengan `getComputedStyle(kartu).borderLeftColor` — bukan dengan melihat class saja.
2. **Tiap kartu wajib memuat 5 angka eksekusi**: zona entry (2 harga), SL, TP1, TP2 — plus RR di tiap TP dan ATR%.
   Kartu yang hanya menampilkan skor/keyakinan akan diminta ulang.
3. **Sertakan 3–7 alasan terurut** (posisi harga vs EMA/VWAP, BB %B, ADX/MFI, divergence, POC, komposit TF).
   Angka keyakinan tanpa alasan = klaim; alasan tanpa angka = cerita.
4. **Mesin payload pisah dari panel.** Proses PM2 (siklus 2 menit) menulis JSON; handler GET cuma menyajikan berkas;
   frontend `setInterval` 15 dtk. Jangan menghitung 20+ koin di dalam handler GET.
5. **Engine wajib punya mode satu-kali** (`--sekali`) yang mencetak payload lalu keluar, supaya data bisa diuji dan
   diverifikasi tanpa menunggu siklus dan tanpa mematikan loop produksi.
6. **Notifikasi Telegram hanya saat berubah**: simpan `{koin: (arah, keyakinan)}` di state, kirim hanya bila ada koin
   baru masuk daftar atau arah koin berbalik. Mengirim tiap siklus = spam yang dibenci operator.
   Format pesan: emoji blok warna (🟩/🟥) + keyakinan + entry/SL/TP1/TP2.
7. **Telegram tidak punya warna teks** — jangan menjanjikan "notifikasi berwarna"; pakai emoji blok + tebal.
8. **Umpan keputusan wajib berlabel KELAS MUTU, bukan hanya angka mentah.** Hitung satu nilai 0–100 dari faktor
   terukur (on-chain: otoritas mint/freeze, konsentrasi top1/top10; gerbang: jumlah syarat gagal; skor; bentuk grafik;
   drop dari puncak), lalu petakan ke empat kelas beremoji — pola yang diterima: 🟢 SEHAT ≥72 · 🟠 LUMAYAN 55–71 ·
   🟡 STANDAR 38–54 · 🔴 BAHAYA <38. Cetak kelas + nilai di baris PERTAMA tiap item, tulis legenda bobotnya di kaki
   pesan, dan **urutkan yang terbaik di atas** supaya operator tahu mana yang layak tanpa membaca semua baris.
   Buktikan bobotnya bisa dipertanggungjawabkan: saat ditanya "kenapa koin ini merah", jawabannya harus berupa daftar
   faktor (mis. `mint dicabut; freeze dicabut; top1 99% (dikuasai 1 dompet)`), bukan "karena skornya rendah".

Kontrak payload, susunan kartu, dan skrip verifikasi: `references/signal-board.md`.

### Kontrol interaktif & tampilan (tombol, segmented, tata letak)

Operator menilai panel dari tampilannya sebelum membaca angkanya. Standar yang sudah diterima:

1. **Tombol wajib punya kelas global di `<style>` kepala**, bukan style yatim di dalam section. Kalau style tombol
   hidup di dalam blok yang dihapus, semua tombol jadi polos tanpa error apa pun — bukan bug yang terlihat di curl.
2. **Group pilihan (TF, filter, mode) = segmented control**: container berlatar `#f3f5f9` ber-border, tombol dalamnya
   transparan, yang aktif berlatar putih + teks beraksen + bayangan. Mode memakai aksen berbeda (hijau = uji/mainan,
   amber = uang asli) supaya status terbaca tanpa membaca teks.
3. **Status aktif JANGAN hanya mengandalkan class.** Di browser headless/never-painted, `transition: background …`
   membuat `getComputedStyle` tetap mengembalikan nilai LAMA (transparan) walau class `primary` sudah benar dan
   `!important` di stylesheet ada. Tandai aktif dengan `el.style.setProperty('background-color', '#fff', 'important')`
   + `setProperty('transition', 'none', 'important')` untuk properti state, lalu verifikasi ulang computed style.
4. **Kelompokkan metrik dalam panel sendiri** (latar `#fbfcff`, border, radius 16, padding 16/18). Angka yang menempel
   langsung di latar kartu terbaca "flat" dan tidak terstruktur.
5. **Setiap `<table>` dibungkus `.tablewrap {overflow-x:auto}`** + `min-width` supaya di HP tabel bisa digeser, bukan
   memotong halaman. Verifikasi `document.documentElement.scrollWidth <= innerWidth + 2`.
6. **Nilai panjang di sel `dl`/tabel wajib `overflow-wrap:anywhere`**, dan daftar (mis. deret swing high/low) dipotong
   ke 2 entri terakhir. Tanpa itu teks terpotong di tepi kartu pada layar 1280 px.
7. **Nav anchor pil** ke tiap seksi (`<nav class="nav"><a href="#kartu">…`) untuk halaman scroll panjang.
8. **Definisi selesai = bukti render, bukan 200 OK.** Ekstrak `<script>` → `node --check`; hitung id yang dipakai JS vs
   id di HTML (selisih 0); buka lewat `browser_exec` → baca `textContent` kartu, hitung baris tabel; lalu
   `capture_screenshot()` + `vision_analyze` dan perbaiki cacat yang disebut (teks terpotong, kartu flat, tombol ambigu).

9. **Branding header = nama produk operator, bukan judul generik.** Saat panel menjadi milik satu produk, ganti
   `<title>` + `<h1>` dengan nama yang dia sebut, dan buat wordmark dua bagian: nama utama (gradasi teks, weight 800)
   + badge kapsul huruf kapital ber-letter-spacing (contoh pola: `ANAZMEDIA` + `BINANCE FUTURES`). Logo inisial 2 huruf
   lebih terbaca daripada satu simbol. Jangan biarkan h1 generik ("BTC Analytics") setelah operator menyebut nama brand —
   dia akan meminta ulang. Verifikasi `document.title` dan `h1.innerText` setelah reload.
10. **Ubah CSS → reload paksa → ukur ulang.** `Cache-Control: no-store` dari server tidak menjamin browser memakai HTML
   baru saat sesi yang sama dipakai untuk verifikasi: computed style bisa masih melaporkan aturan lama (mis. badge 11,5 px
   padahal berkas sudah 12,5 px). Lakukan `js("location.reload(true)")` (atau URL dengan query unik) dan **bandingkan
   dengan `curl`**: kalau server sudah menyajikan nilai baru tapi browser masih lama, itu cache browser, bukan kode salah —
   jangan menambal CSS tanpa bukti.
11. **Tabel keputusan (rekomendasi/kelayakan/gate) wajib membawa STATUS dan SUMBER ATURAN, bukan hanya skor.**
   Tiap baris punya kolom `LULUS`/`TOLAK` + alasan singkat (`RSI 24,6 < 35`), di atas tabel ada catatan asal aturan
   (`v… · N data nyata · ambang …`), tersedia filter "hanya yang lulus", dan empty state-nya jujur: "tidak ada yang
   lulus — sistem sengaja tidak bertindak" (bukan "memuat…" atau tabel kosong). Tabel skor tanpa status membuat
   operator bertanya mengapa bot diam; ambang di tabel juga wajib dibaca dari modul pemilik aturan, bukan disalin
   sebagai konstanta di JS.

12. **Tombol salin (copy) wajib memberi umpan balik, dan handler-nya butuh elemen tombol.** `navigator.clipboard` bisa
   diblokir di konteks non-HTTPS/di dalam iframe, jadi sediakan fallback `textarea + execCommand('copy')`; sesudah sukses
   ubah label tombol jadi `TERSALIN ✓` + kelas sorot lalu kembalikan setelah ~1,4 dtk — tanpa umpan balik operator menekan
   tombol berkali-kali dan mengira gagal. Fungsi yang dipanggil dari baris tabel dibuat lewat string HTML harus menerima
   `this` (`onclick="salinBaris(0,this)"`); helper yang menerima indeks saja tidak bisa menyentuh tombol pemanggilnya.
   Nilai rahasia/panjang disalin sebagai ringkasan bertanda label (`sha8=…`, `sha256=…`), bukan sebagai baris mentah tanpa konteks.

13. **Menambah kolom tabel = tiga tempat, bukan satu.** `<th>` di `thead` (sering ditulis satu baris panjang sehingga patch berbasis potongan kecil meleset tanpa error), `<td>` di fungsi render, dan `colspan` pada baris empty-state / baris "memuat…". Verifikasi dengan menghitung: `thead th` harus sama dengan `tr td` pada baris data. Kalau sel 13 tapi header 11, tabel tampak benar di screenshot tetapi kolom baru tidak berlabel — operator akan mengira datanya salah.

14. **Verifikasi interaksi halaman yang hanya bisa dibuka dari VPS memakai driver headless sendiri.** `curl` + `node --check`
   membuktikan berkas tersaji dan sintaks bersih, **bukan** bahwa tombol, warna kelas, atau kategori ambang bekerja; dan
   harness browser bisa menolak alamat privat/internal (loopback maupun IP VPS sendiri). Jalankan Chrome sistem lewat
   playwright sebagai jalur verifikasi lokal — resep + jebakan API-nya di `references/verifikasi-lokal-headless.md`:
   isi kolom, klik tombol dengan pencocokan teks PERSIS, tunggu elemen hasil muncul, lalu per kasus uji baca
   angka/DOM/umpan balik tombol. Kumpulkan `pageerror` + `console.error` dan laporkan; "halaman tampak normal" tanpa
   pembacaan DOM bukan bukti.

### Mode mobile (≤640 px)

Angka "rapi di HP" hanya sah kalau diukur di viewport HP, bukan disimpulkan dari CSS.

1. **Emulasi viewport**: `cdp('Emulation.setDeviceMetricsOverride', width=390, height=844, deviceScaleFactor=1, mobile=False)`,
   lalu buktikan `innerWidth === 390` **dan** `matchMedia('(max-width:640px)').matches` sebelum mempercayai ukuran apa pun.
   Kalau `innerWidth` masih lebar desktop, emulasi tidak aktif — perbaiki dulu, jangan menyimpulkan CSS salah.
2. **Audit overflow halaman**: `document.documentElement.scrollWidth > innerWidth + 1` = halaman bergeser. Saat mencari
   pelakunya, **kecualikan semua elemen di dalam `.tablewrap`** (tabel memang boleh lebih lebar dari wadahnya); tanpa
   pengecualian itu daftar tersangka penuh baris tabel sementara penyebab sebenarnya tidak pernah muncul.
3. **Tabel padat → kartu bertumpuk, bukan tabel sempit.** Sembunyikan `thead`, jadikan `tr` kartu ber-border/radius,
   `td` jadi grid `96px minmax(0,1fr)` dengan label lewat `td:nth-child(n)::before{content:"..."}` — label tetap,
   urutan kolom tetap, dan **tidak perlu menyentuh fungsi render JS**. Jangan pakai `display:flex` + `space-between`:
   nilai panjang akan menempel label.
4. **Jebakan yang tampak seperti data hilang**: `table{min-width:540px}` dari aturan tabel-scroll membuat kolom grid
   melebar melewati kartu sehingga nilai terdorong keluar layar — di screenshot terlihat "label tanpa nilai".
   Untuk tabel card-mode wajib `table{min-width:0;width:100%}` + `.tablewrap{overflow:visible}`. Deteksinya:
   jumlahkan `getComputedStyle(td).gridTemplateColumns` dan bandingkan dengan lebar kartu; kalau lebih besar, ini bug itu.
5. **Sisanya tetap tabel geser**: beri petunjuk `geser tabel →` hanya di mobile, dan pastikan geseran terjadi di dalam
   kartu (`overflow-x:auto` pada wadah), bukan pada halaman.
6. **Target sentuh ≥40 px** untuk tombol/segmented, grid metrik 2 kolom, dan angka `nowrap` supaya tidak pecah dua baris.

Snippet CSS siap pakai + resep verifikasi visual: `references/kontrol-dan-tampilan.md`.
Resep mobile lengkap (emulasi, skrip ukur, CSS kartu): `references/mobile-layout.md`.

### Menambah item/kategori ke panel yang sudah berjalan (daftar, divisi, kartu)

Menambah satu entri ke sumber data TIDAK otomatis membuatnya tampil. Tiga tempat wajib diperiksa berurutan:

1. **Daftar penyaring (whitelist) + daftar urutan.** Panel sering punya `KODE_SAH = [... 11 kode ...]` yang dipakai untuk
   menyaring DAN untuk mengurutkan (`sorted(..., key=KODE_SAH.index)`). Entri baru yang tidak ada di daftar itu dibuang
   **tanpa error apa pun** — API tetap 200 dengan jumlah lama, dan tampak seperti sisipan gagal. Setelah menambah entri,
   `grep -n 'KODE_SAH\|WHITELIST\|_SAH'` dan pastikan kode baru ada di sana, lalu buktikan lewat jumlah di JSON respons
   (`len(divisi)` harus naik), bukan lewat "tampaknya sudah masuk".
2. **Field wajib per entri.** Fungsi status biasanya mengakses field tertentu (`div["pm2"]`, `div["pantau"]`); entri baru
   tanpa field itu melempar `KeyError` yang menjatuhkan SELURUH endpoint (semua kartu kosong, bukan hanya entri baru).
   Beri field kosong eksplisit pada entri baru (`pm2=[], pantau=[...]`) dan ganti akses `d["x"]` menjadi `d.get("x")`
   di fungsi status, supaya satu entri cacat tidak mematikan panel.
3. **Penulis ganda pada berkas yang sama.** Kalau beberapa sesi/agen bekerja pada `server.py` yang sama, penyisipan
   saling menimpa (perubahan yang sudah terverifikasi hilang pada tulisan berikutnya). Serialisasi: skrip pemasang
   **idempoten** yang (a) menunggu `pgrep -f <pola sesi lain>` kosong, (b) cek `kode="X" in s` sebelum menyisipkan,
   (c) `cp server.py server.py.bak-<tag>` lebih dulu, (d) `compile(src, path, 'exec')` sebelum menulis, (e) restart PM2
   lalu baca `/api/...` dan **cetak jumlah entri**; kalau jumlah < target, keluar dengan kode != 0.
4. **Menambal literal `dict(...)` satu field bisa melahirkan keyword ganda.** Mengganti blok `pm2=[...]` sambil
   menyisipkan `tugas=[...]` baru di entri yang sudah punya `tugas=` menghasilkan
   `SyntaxError: keyword argument repeated` → proses PM2 `errored`, `curl` membalas `000` tanpa body. Sebelum
   menyatakan berhasil: `python3 -c "import ast; ast.parse(open(f).read())"`, `pm2 restart`, lalu `curl -o /dev/null -w '%{http_code}'`
   **dan** `tail -5 ~/.pm2/logs/<nama>-error.log`. Kalau panel sudah mati, pulihkan dari `.bak-<tag>` lebih dulu, verifikasi
   200, baru ulangi patch dengan blok LENGKAP (bukan menambal satu field).

5. **Tiap entitas butuh rute sendiri yang bisa diketik operator.** Panel yang menampilkan N ruangan/divisi akan dipanggil
   `/nama/<kode>` (mis. `/kantor/trd`); kalau rute itu tidak ada, jawabannya 404 JSON dan operator melaporkannya sebagai
   "error/merah" — bukan sebagai fitur yang belum dibuat. Sediakan rute `/<kode>` yang dirender **server-side** (kode,
   nama, status nyata, job desk, proses PM2 yang diawasi, berkas pantau, tombol ke panel terkait) dan kembalikan
   `text/html`. Jangan mengandalkan SPA + `location.hash`: halaman yang tidak membaca hash akan menampilkan gedung utama
   seolah-olah tautannya salah. Bukti selesai: `curl -o /dev/null -w '%{http_code}' 127.0.0.1:8080/<nama>/<kode>` → 200
   **dan** `<title>` memuat kode entitas itu.
6. **Status entitas hanya boleh diturunkan dari proses DAEMON.** Kalau daftar PM2 yang diawasi memuat skrip sekali-jalan
   (job periodik yang selesai sendiri), PM2 menandainya `errored` setelah exit dan entitas itu merah permanen walau
   pekerjaannya sehat. Bungkus job semacam itu dengan pembungkus loop (`while true; <skrip>; sleep N`) lalu daftarkan
   pembungkusnya sebagai daemon; atau keluarkan dari daftar pantau. Gejala yang menipu: "ruangan X merah padahal panel
   lain hijau", dengan `restart_time` ribuan di `pm2 jlist` dan log error kosong.

Bukti selesai untuk kelas ini: jumlah entri di endpoint naik, tiap entri punya `status`, halaman 200, dan 0 console error.

### Panel dengan denah/animasi (bukti gerak, bukan tangkapan layar tunggal)

Panel yang menampilkan denah 3D / avatar bergerak tidak bisa dibuktikan dengan satu screenshot — gambar diam dan
animasi hidup terlihat sama. Bukti minimum:

1. Ambil dua screenshot berjarak ~2 detik, lalu bandingkan `sha256` berkas (harus BEDA) dan hitung selisih piksel;
   laporkan angka piksel + bbox area yang berubah, dan pastikan perubahan terpusat di area yang dimaksud (bukan hanya
   jam/timestamp di header).
2. Hitung node penting di DOM: jumlah ruangan/kartu (`document.querySelectorAll('.ruangan').length`) dan jumlah entitas
   bergerak per keadaan (mis. `.orang.bekerja` vs `.orang.jalan`) — animasi tanpa entitas berkedudukan = tidak ada yang
   bergerak. Jumlah entitas mengikuti data nyata (N proses online → N orang bekerja), bukan angka tetap di markup.
3. Ukur fps kasar (`requestAnimationFrame` selama 1 detik) dan sebut angkanya; hormati `prefers-reduced-motion` dengan
   menyediakan pose statis.
4. Ruangan yang datanya tidak tersedia tampil `tidak ada data` — jangan diberi status hijau agar terlihat hidup.

Pitfall khusus kelas ini:

- **Proksi POST dan GET ditulis di DUA fungsi berbeda di `panel.py` — menambah satu saja = UI mati tanpa error.**
  Blok proxy di `do_GET` tidak melayani form/tombol: `POST /<nama>/api/...` jatuh ke `do_POST` yang belum mengenal
  prefix itu → 404 → frontend menerima non-JSON. Gejalanya menipu: halaman 200, tombol bisa diklik, dan pesan yang
  tampil adalah "tidak ada data/tidak ada pola" — bukan galat. Setiap panel baru wajib punya blok di **kedua** fungsi
  (GET sebelum blok 404, POST di awal `do_POST` sebelum rantai proksi lain yang berakhir `return`). Bukti selesai:
  `curl -X POST 127.0.0.1:8080/<nama>/api/<jalur> -H 'Content-Type: application/json' -d '{...}'` mengembalikan JSON
  dari upstream, bukan halaman 404 HTML.
- **Frontend wajib membedakan galat transport dari data kosong.** Pola `if(!j.jumlah_kunci){ tampilkan 'tidak ada …' }`
  melaporkan kegagalan jaringan/404 sebagai kesimpulan tentang data, lalu sesi debugging dibuang ke arah yang salah
  (mengira parser/regex salah, padahal endpoint tak pernah tersentuh). Bungkus panggilan dalam `try/catch`, lalu urutkan
  pemeriksaan: gagal fetch → "gagal menghubungi panel"; `j.galat` ada → tampilkan galat asli; baru terakhir empty state.
- **Parser masukan massal: pemisah record TIDAK boleh hanya baris kosong.** Panel yang menerima tempelan banyak entri
  (blok konfigurasi, daftar kredensial, daftar host) yang memecah record hanya saat menemukan baris kosong akan
  menggabungkan semua entri berdempetan menjadi SATU record; karena tiap field biasanya diisi hanya `if not kini[field]`,
  entri kedua dan seterusnya **dibuang tanpa galat apa pun** — gejalanya "banyak yang hilang" padahal HTTP 200 dan JSON
  valid. Aturan: **tiap kemunculan penanda awal record (mis. label kunci/ID) MEMBUKA record baru**, apa pun jarak barisnya;
  tambahkan jaring pengaman yang menambahkan record dari penanda yang belum terpakai; dan kembalikan **hitungan terbaca
  vs record keluar** (`{"terbaca":{kunci,secret,region},"jumlah":n}`) yang ditampilkan di kartu hasil, supaya sisa
  ketidakcocokan terlihat sebagai selisih angka, bukan hilang senyap. Tandai record yang kurang field
  (`"kurang":["region"]`) di kartunya, dan uji dengan masukan berdempetan TANPA baris kosong — kasus itulah yang rusak.
- **Kategori ambang angka diuji PERSIS di setiap titik batas.** Memasang klasifikasi bertingkat (`> -8`, `>= -14`, …)
  dengan operator pembanding yang meleset satu tingkat membuat nilai tepat di batas masuk kelas yang salah, dan itu
  tidak pernah muncul saat menguji nilai tengah. Uji satu nilai PER BATAS (mis. −29,9 lalu −30) plus satu nilai ekstrem
  di tiap ujung. Sebelum menyimpulkan logika salah, cek juga **clamp input** (`Math.min(8, Math.max(-30, x))`): nilai uji
  di luar rentang akan dijepit sehingga tampak seperti salah kategori padahal inputnya yang dibatasi.
- **Backend selesai ≠ fitur terkirim.** Endpoint yang mengembalikan `ok:true` + 100 baris tidak membuktikan UI-nya ada:
  pekerja bisa menulis handler lalu berhenti sebelum menyentuh halaman. Verifikasi wajib DUA sisi — `curl` endpoint
  (jumlah baris + contoh nilai) DAN penanda di frontend (`grep -c "<judul kartu>" web/index.html`, lalu hitung elemen
  hasil di DOM sesudah klik). Kasus nyata: API sudah memberi 100 wallet sementara `index.html` masih nol kemunculan
  label fitur — laporan "selesai" dari proses anak salah, dan yang menyelamatkan hanya pengecekan penanda ini.
- **Panel penyaring (screening) wajib sadar-KOHORT, bukan satu ambang untuk semua.** Ambang yang masuk akal untuk koin
  berumur mingguan (mis. minimal 25 pemegang) membuat panel SELALU kosong ketika dipakai juga untuk koin berumur jam,
  dan kosongnya terbaca sebagai bug. Pisahkan konstanta per kohort (mis. BARU ≤72 jam: pemegang ≥8, top10 ≤65 %;
  MAPAN ≥7 hari: pemegang ≥25, top10 ≤60 %), perlakukan rentang di antaranya sebagai kohort BARU, dan simpan tiap
  ambang sebagai konstanta bernama supaya bisa diuji per batas. Sertakan uji batas eksplisit (7/8/9 pemegang, top10
  64/66, 100 jam, 8 hari) — tanpa itu pergeseran satu operator pembanding lolos tanpa terlihat.
- **Panel kosong harus menyebut gerbang mana yang menggugurkan dan berapa banyak.** Empty state "belum ada yang lolos"
  saja tidak cukup: cetak hitungan per butir (`likuiditas: 12 · pemegang: 8 · likuiditas pool: 300`) supaya operator
  tahu apakah pasarnya sepi atau ambangnya mustahil. Sebelum menyimpulkan "bug", ukur dulu sumbernya: berapa dari N
  item yang benar-benar punya atribut yang disyaratkan (mis. `likuiditas pair = null` untuk koin yang masih di kurva) —
  nol baris bisa jadi perilaku BENAR, dan mengarang pelonggaran hanya untuk mengisi layar adalah kerugian.
- **Satu panel menampilkan N item, panel lain 0 → periksa KUNCI JSON dan AMBANG filter, bukan endpoint-nya.**
  Produsen yang menaruh datanya di kunci `rincian` sementara konsumen membaca `koin` akan tampak "tidak ada data"
  walaupun panelnya sendiri penuh — perbaikan termurah: alias di sisi produsen (`koin = koin or [item berstatus lolos
  dari rincian]`) sehingga semua konsumen lama tetap bekerja. Pemeriksaan kedua: **samakan ambang antar panel**
  (batas umur 30 menit di satu panel membuang item yang masih tampil di panel tetangga yang memakai 60 menit).
  Bukti perbaikan: `curl` kedua endpoint menunjukkan jumlah item yang sama, bukan "panel sudah di-restart".
- **Mode tampilan dari query string JANGAN disimpan di variabel global proses.** Ada klien lain yang memanggil endpoint
yang sama tanpa query (panel yang auto-refresh tiap 20 dtk), dan setiap panggilan itu menimpakan mode default kembali
sebelum respons pertama selesai dibaca — gejalanya `?mode=semua` "tidak berpengaruh" walau kodenya benar dan lognya bersih.
Hitung mode **per-permintaan** (`_hitung(mode_naik=False)` lokal, cache proses tidak diubah; cache hanya diisi mode default),
lalu buktikan dengan tiga permintaan bergantian (`tanpa mode` → `?mode=semua` → `tanpa mode`) yang jumlah itemnya berbeda
dan tetap konsisten. Satu percobaan berhasil tidak membuktikan apa pun — yang diuji adalah tidak ada saling-menimpa.
- **Endpoint dengan parsing query sendiri: jangan panggil helper yang belum diimpor.** `parse_qs` di server yang hanya
mengimpor `urlparse` melempar `NameError` di dalam handler → respons kosong tanpa JSON, dan panel tampak "kosong"
padahal prosesnya `online`. Parsing manual (`for bag in (u.query or "").split("&")`) lebih tahan banting daripada
menambah impor di berkas panjang, dan selalu `curl` endpoint itu sendiri setelah patch — bukan halaman HTML-nya.
- **Jangan pernah menaruh folder data di dalam `static_folder` Flask.** `static/data/dompet.json`
  akan disajikan apa adanya ke browser (kunci privat bocor). Simpan data di `<proyek>/data`
  mode 0600/0700 dan set `static_folder=None` kalau tidak butuh aset statis.
- **Menambah kolom ke SQLite panel yang sudah berjalan**: `CREATE TABLE IF NOT EXISTS`
  TIDAK menambah kolom ke tabel yang sudah ada — setelah deploy panel langsung 500
  `no such column` pada SELECT yang menyebut kolom baru. Di fungsi penyiapan DB yang
  sama, setelah CREATE jalankan `PRAGMA table_info(<tabel>)` lalu `ALTER TABLE <tabel>
  ADD COLUMN` untuk tiap kolom yang belum ada, baru restart. Jalankan migrasi di jalur
  start (bukan manual sekali) supaya mesin lain yang memakai DB lama ikut terurus.
- **`pkill -f "<pola>"` bisa membunuh shell sendiri** karena command line-nya memuat pola itu.
  Bunuh lewat PID dari `ss -ltnp | grep <port>` atau `pm2 delete/restart <nama>`.
- **Jangan pernah merakit blok kode yang memuat `\n` di dalam string, lalu menyisipkannya lewat string lain.**
  Skrip penambal yang menulis `teks = "baris1\n"` di dalam literal Python miliknya sendiri akan melahirkan **baris baru
  sungguhan** di berkas tujuan → `SyntaxError: unterminated string literal` pada baris pertama yang dipotong, dan
  seluruh panel mati. `re.sub` juga memproses escape pada string penggantinya, jadi `'\n'` di replacement ikut menjadi
  baris baru. Cara yang terbukti: tulis blok barunya sebagai berkas `.py` nyata (`write_file`), lalu sambungkan dengan
  skrip kecil (`s = s[:i] + open(blok).read()`), atau bangun baris baru lewat `chr(10)`. Sesudah menyambung: `ast.parse`
  berkas tujuan, dan kalau ada pesan itu — perbaiki string yang terpotong, jangan tambal dengan backslash.
- **Memotong blok JS besar dengan rentang "dari listener pertama sampai fungsi berikutnya"** memakan fungsi yang tidak
  terkait (helper format harga, render tabel lain). Gejalanya: HTTP 200, tetapi seluruh angka kosong karena satu
  `SyntaxError`. Potong **per fungsi** (awal deklarasi → deklarasi berikutnya), lalu `node --check` isi `<script>` dan
  bandingkan id yang dipakai JS vs id di HTML (selisih harus 0). Kalau ragu, tulis ulang blok `<script>` utuh dari
  salinan yang masih berfungsi — lebih murah daripada menambal potongan.
- **Nama variabel baru bisa bentrok di scope yang sama setelah patch.** Menambah `const z = …` di fungsi yang sudah
  punya `const z` = `SyntaxError: Identifier 'z' has already been declared`, dan seluruh halaman jadi kosong (HTTP 200).
  `node --check` pada isi `<script>` setiap kali selepas patch adalah gerbang wajib, bukan langkah opsional.
- **Path skrip berspasi + PM2 = gagal senyap.** `pm2 start "/root/Folder Dengan Spasi/run.sh"` dipecah di spasi;
  status bisa tampak `online` padahal tidak ada yang berjalan. Buat symlink tanpa spasi
  (`ln -sfn "<folder>" /root/<slug>`) lalu start symlink-nya, atau pilih path tanpa spasi sejak awal.
- **Panel yang menyentuh kredensial: bangun yang MEMERIKSA, TOLAK yang MENGAMBIL.** Permintaan berbentuk "masukkan URL + method (mis. `/.env`) lalu tampilkan kunci AWS-nya" adalah alat pengambilan kredensial pihak ketiga — tolak satu-dua baris dengan alasan teknis (kunci pihak ketiga tidak bisa dipakai maupun dilaporkan, dan IP VPS beserta semua panel di dalamnya jadi taruhan), lalu bangun penggantinya yang sah: (a) tempel-teks → panel mendeteksi pola kunci + memasangkannya dengan secret, (b) pindai **berkas lokal** di bawah `/root`, (c) verifikasi read-only HANYA untuk kunci milik operator, digerbang frasa (mis. `MILIK-SAYA`). Kartu UI boleh hanya memuat yang diminta operator; endpoint backend-nya biarkan hidup. Aturan tampilan yang mengikat: **nilai rahasia tidak pernah ditampilkan penuh dan tidak pernah disimpan** — yang tampil hanya sidik jari (`sha8`, `sha256`, panjang) plus kelas (`format-sah` / `dummy` / `decoy`). Sanitasi setiap keluaran tool sebelum diteruskan ke UI (`keluar.replace(secret, "«secret-disembunyikan»")`) karena satu pesan galat SDK bisa mencetak kunci; dan jangan pernah menaruh nilai rahasia sebagai argumen CLI (muncul di `ps`) — pakai berkas sementara.
- Panel yang memakai `sleep` dekoratif di CLI (gaya pipeline berwarna) harus diubah jadi
  job + progres saat dipindah ke web — jangan panggil skrip CLI-nya lalu menunggu 10 detik
  per langkah; operator membaca itu sebagai panel hang.

15. **Panel utilitas (tempel daftar → hasil bersih) wajib membawa hitungan + apa yang dibuang.** Untuk kelas "masukkan N baris, keluarkan hasil transformasi" (buang duplikat, urutkan, normalisasi): kartu hasil menampilkan empat angka (masuk · unik keluar · dibuang · item berulang) plus chip daftar item yang dibuang beserta jumlahnya (`nama ×3`) — hasil tanpa angka membuat operator tidak bisa tahu apakah transformasinya benar. Opsi yang mengubah hasil (abaikan huruf besar/kecil, pisah koma/spasi, urut Tanpa/A→Z/Z→A/**alami**/Acak) harus **langsung memproses ulang** saat diubah, bukan menunggu tombol; urutan "alami" memakai kunci `re.split(r'(\d+)', teks)` supaya `koin2` benar di depan `koin10` (sort leksikal menaruh `10` sebelum `2`). Sediakan `ISI CONTOH` + `BERSIHKAN` supaya operator bisa mencoba tanpa mengetik, dan halaman cukup dua kartu: kolom input dan hasil.

