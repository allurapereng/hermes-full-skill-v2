# Menambah modul analitik ke panel Python yang sudah jalan

Dipakai saat permintaan berbentuk "pakai skill/aturan baru ini, tampilkan hasilnya di panel X"
(panel analisa/scanner/trading). Panel di sini umumnya satu `server.py` stdlib + `web/index.html`.

## Prosedur

1. **Salin dulu, dengan akhiran waktu:** `server.py.bak-<nama-modul>-HHMMSS` dan
   `index.html.bak-<nama-modul>-HHMMSS`. Panel ini produksi; tidak ada undo selain berkas cadangan.
2. **Temukan titik sisip di server** dengan membaca (bukan menebak): fungsi skor/gate yang sudah ada,
   **blok pembangun baris** (tempat tiap koin/entri dirakit + fungsi skor dipanggil), dan dict `ringkas`.
   Tiga sisipan yang selalu dibutuhkan:
   - fungsi hitung baru, ditaruh bersebelahan dengan fungsi skor lama;
   - satu baris pemanggil di loop pembangun baris (`_r["<modul>"] = _<modul>(_r)`);
   - kunci agregat baru di `ringkas` (jumlah per keputusan + daftar teratas).
3. **Verifikasi AST sebelum menulis:** `ast.parse(kode_baru)` wajib lulus; kalau gagal, batalkan seluruh
   patch. Ini menangkap titik sisip yang jatuh di dalam blok bersarang.
4. **Sisipkan ke `index.html` dengan nomor baris, bukan regex.** Pola yang stabil: kartu HTML disisipkan
   **sebelum baris tab**, dan JS render disisipkan **di dalam handler fetch** (sebelum baris penulis
   ringkas), bukan di akhir badan fungsi.
5. **Restart proses yang benar.** `kill <PID>` → PM2 menyalakan ulang sendiri.
   Cari PID dengan `ps -eo pid,args | awk '/<nama-skrip>/'`; jangan pakai pencocokan kata kunci longgar
   (bisa menabrak panel lain). Kalau biner `pm2` sedang diblokir di sesi itu, jalur PID ini yang dipakai —
   jangan memaksa `pm2 restart`.
6. **Verifikasi berlapis, dalam urutan ini:** (a) `curl`/fetch endpoint dan pastikan kunci baru ADA di JSON;
   (b) muat halaman, baca teks kartu lewat DOM (`document.getElementById(...).textContent`);
   (c) potret halaman, **crop berdasarkan bounding rect kartu** yang dibaca dari DOM, lalu nilai hasilnya
   dengan vision. Status HTTP 200 bukan bukti modul bekerja.

## Aturan isi modul

- **Hitung hanya yang datanya benar-benar ada.** Butir yang tidak bisa dibaca mesin jangan dikarang:
  kembalikan sebagai daftar `manual` (nama cek + nama tool/halaman yang harus dibuka user), dan tampilkan
  di kartu bahwa butir itu belum diperiksa. Skor parsial harus disebut sebagai skor dari butir terbaca
  (mis. `B 3/6`), bukan angka total.
- **Jangan pernah melabeli target "aman".** Tulis "tidak ada red flag yang terbaca" + daftar yang masih
  bisa salah.
- **Konstanta biaya/fee ditulis dengan sumber + tanggal baca** di kode maupun di kartu; angka yang tidak
  bisa diverifikasi ditandai sebagai asumsi.
- **Urutan daftar harus cocok dengan jendela definisi modul.** Kalau modulnya tentang target berumur
  menit 0-30, urutkan yang di jendela itu lebih dulu; mengurutkan murni berdasarkan skor akan memunculkan
  baris di luar jendela dan membuat kartu terlihat salah.
- **Modul bisa hidup tapi kosong.** Kalau panel tidak menyuplai input yang dibutuhkan (mis. jumlah holder,
  progres kurva), katakan begitu dan sebut field yang kurang — jangan menyajikan daftar skor nol sebagai
  kesimpulan.
