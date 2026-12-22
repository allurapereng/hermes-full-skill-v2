## Batch screenshot game: amt 0,6, bukan 1,6

Diukur pada 16 screenshot milik sendiri (4 repo game/situs, JPEG 1280×720 dan 1280×1200):
unsharp luma **r=0,6 amt=0,6** memberi **+12% sampai +16% acutance** di SEMUA berkas, sementara
byte hanya naik sedikit dan semuanya tetap jauh di bawah batas (game 70–110 KB dari 256 KiB,
situs 96–212 KB dari 512 KiB).

Aturan:
- Screenshot game / HUD / UI: **amt 0,6 radius 0,6**. Label 10–13 px mulai pecah di amt ≥1,0.
- Setelah menajamkan screenshot di repo yang punya `dossier_matches` (sha/byte dicocokkan gate):
  **bangun ulang dossier**, kalau tidak gate gagal walau gambarnya sah.
- Jangan menajamkan lalu menyimpan ulang JPEG dengan `subsampling` default — chroma loss membatalkan
  sebagian penajaman; selalu `subsampling=0, quality=95`.
- Periksa dimensi dan jumlah berkas setelah batch: gate screenshot menolak ukuran yang berubah.

