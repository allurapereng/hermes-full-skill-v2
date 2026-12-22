# Panel web analisa (ANAZMEDIA BOT SNIPER)

## Panel web analisa (ANAZMEDIA BOT SNIPER)

- Klik-drill-down: setiap baris statistik membuka daftar koin kelompok itu. Predikatnya
  membaca LABEL dari backend (`lapis_*`) + `ck` (peta kode chip -> 1/0/null), bukan dihitung
  ulang di JS — supaya daftar koin tidak mungkin beda dari angkanya.
- `lolos`/`gagal` dipotong 400 per daftar untuk payload. Daftar untuk fitur klik WAJIB dari
  array terpisah berisi SEMUA koin (di sini `saring`), kalau tidak jumlahnya terpotong.
- Uji render tanpa browser: ambil blok `<script>` dari `web/index.html` apa adanya, jalankan
  `gambar()` di node dengan stub document/fetch, lalu periksa hasil `innerHTML`.`web/panel.py` (stdlib http.server, port 8080, PM2 `anazmedia`) + `web/index.html`.
4 kolom: KOIN LOLOS / GAGAL LOLOS / ANALISA CIRI / KENDALI+STATISTIK, kotak
pencarian, urut % naik terbesar, refresh 15 detik. Penyegar latar menyapu harga
tiap 45 detik ke tabel `hidup`. `tools/analisa.py <menit>` = versi terminal.
- `app/live.py` = mesin sapuan harga (rantai Robinhood + Dexscreener + Gecko).
- Kolom **sebab_gugur** hanya relevan untuk baris gugur yang memang masih ada
  (data lama). Sejak aturan "gugur tidak disimpan", jalur gugur cukup menaikkan
  penghitung dan `return`; chip GUGUR + alasannya tetap dirender panel untuk
  baris lama, dan itu tidak boleh dijadikan alasan menyimpan baris gugur baru.
- Kalau `JARINGAN_G1=robinhood` sedang aktif, kolom GAGAL dominan `lain_jaringan`
  — itu FILTER jaringan, bukan gagal gerbang. Jangan salah membaca statistiknya.
- Cek halaman tanpa browser: `node --check` pada isi `<script>` + pastikan tiap
  kunci JSON yang dipakai JS benar-benar ada di `/api/data`.
- **Reset ANGKA panel: watermark titik nol — bukan dengan menghapus tabel `koin`.**
  (Beda dengan BATAS KOIN di bawah; jangan tertukar.)
  `data/panel_awal.json` menyimpan `t0`; tiap kueri pakai
  `batas = max(now - menit*60, t0)` (fungsi `batas_jendela()`) sehingga seluruh
  angka langsung nol dari keadaan lama berapa pun banyaknya, tanpa kehilangan
  apa pun. Yang boleh dihapus cuma tabel TURUNAN `hidup` (cuplikan harga).
  Tabel `koin` = memori scanner: dipakai `dilihat_sebelum`/`umur_dilihat`
  (cek umur) dan `pakai_domain`/`pakai_x`/`pakai_creator` (silang merah koin
  daur ulang). Menghapusnya akan melumpuhkan fitur yang justru diminta
  operator, dan panelnya tetap tampak normal sehingga kerusakannya senyap.
  Tombol `♻️ RESET ANALISA (mulai nol)` -> POST `/api/reset`; penyegar latar
  WAJIB memakai `batas_jendela()` yang sama, kalau tidak koin lama masuk lagi
  lewat jalur cuplikan. Backup `data/solscan.db` sebelum wipe.
- **BATAS KOIN (permintaan bos ku: "reset kalau sudah 500 supaya tidak berat")** =
  cap bergulir, bukan wipe. Kalau `COUNT(koin) >= 500`, sisakan **250 terbaru**
  (`DELETE ... WHERE rowid NOT IN (SELECT rowid ... ORDER BY t_lihat DESC LIMIT 250)`),
  ikut buang cuplikan `hidup` milik mint yang hilang, dan potong `jejak` ke
  ~100.000 baris terbaru. Jalankan di penyegar latar, bukan di jalur koin (jangan
  menahan pipa). Terukur: 26.518 koin + 380.299 jejak + DB 115 MB -> 250 koin +
  100.000 jejak + 24 MB, beban VPS 0,29. **Harga yang dibayar:** memori
  daur-ulang (domain/X/nama sudah pernah dipakai CA lain) hilang untuk koin di
  luar jendela yang disimpan — sadari itu, jangan hapus melebihi yang diminta.
- **VACUUM/checkpoint WAJIB dengan penulis DIHENTIKAN** (`pm2 stop` scanner +
  panel, VACUUM, baru `pm2 start`). VACUUM menulis ulang seluruh basis data dalam
  SATU transaksi, jadi `journal_size_limit` (yang hanya memotong WAL sesudah
  checkpoint) tidak melindungi apa pun: menjalankannya selagi proses hidup
  membengkakkan WAL kembali ke ~507 MB. Sesudah berhenti + VACUUM: berkas DB
   115,6 MB -> 24,1 MB dan WAL hilang sama sekali.

