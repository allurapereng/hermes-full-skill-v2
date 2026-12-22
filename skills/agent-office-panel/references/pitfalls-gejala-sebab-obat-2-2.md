# lanjutan

  (e) restart + baca API dan `exit 2` kalau jumlah divisi kurang.
- **Ruangan merah padahal datanya segar** → satu anggota `pm2` di divisi itu `errored` (skrip sekali-jalan yang
  di-restart ratusan kali). Obat ada di skill `pm2-bot-ecosystem`: bungkus jadi daemon loop. Jangan mewarnai
  hijau atau membuang anggota dari daftar — panel yang menyembunyikan proses mati lebih berbahaya dari panel merah.
- **Ruangan 3D dirotasi → klik tidak mendarat** (`hit-test` CSS 3D tidak andal) → lapisan tombol 2D transparan di
  atas proyeksi tiap ruangan, uji klik per ruangan.
- **`/kantor/<kode>` 404 padahal panel hidup** → rute belum ada; fallback berkas statis menangkap path itu.
  Tangani `/<kode>` SEBELUM fallback, balas HTML server-side (kode, nama, status, job desk, output, daftar PM2,
  tombol ke panel terkait), lalu uji tiga kode berbeda.
- **Panel selalu kosong setelah gerbang diperketat** → ambang yang masuk akal untuk koin mapan (mis. holder ≥ 25)
  mustahil untuk koin baru; atau tidak ada satu pun item yang memenuhi syarat likuiditas pasar nyata. Obat: status
  tiga tingkat — `lolos` (benar-benar layak), `pantau` (tampil dengan alasan yang gagal), `ditolak` (gagal keamanan) —
  supaya data tetap terlihat tanpa mengklaim layak beli.

- **Operator masih melihat versi lama sesudah `web/` diganti** → cache browser, bukan kode yang gagal terpasang.
  Obat: minta **satu** hard refresh (`Ctrl+Shift+R`) di dalam laporan, dan sertakan sha berkas CSS/JS supaya versi
  bisa dibuktikan. Tanpa langkah ini operator menyimpulkan perubahan belum dikerjakan dan meminta rombak ulang.
- **Sesi "rombak tampilan" menulis ulang `server.py`** → divisi hilang atau server balas `000`. Skop sesi visual ke

> lanjut: `references/pitfalls-gejala-sebab-obat-2.md`

