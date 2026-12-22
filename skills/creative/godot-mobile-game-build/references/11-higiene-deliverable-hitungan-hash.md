## 11. Higiene deliverable (hitungan & hash)

- Delivarable = **berkas nyata di cwd** + berkas submisi teks yang baris akhirnya
  `SELESAI-<jumlah berkas>`. Hitung dengan perintah, jangan mengira-ngira:
  `find . -type f ! -name '<brief>' | wc -l`.
- **Hitung ulang setelah SETIAP penulisan.** Angka yang dicetak di awal langsung
  basi: beacon 99 berkas lalu jadi 146 setelah cache import ikut dikirim. Setiap
  kali menambah/menghapus berkas, hitung ulang, jadikan itu penulisan terakhir.
- **Jangan menaruh sha zip di dalam zip itu sendiri** (melingkar: menambah berkas
  mengubah sha). Tulis sha bundle di teks submisi **di samping** bundle, bukan di dalam.
- Setelah tulisan terakhir, cocokkan sha/ukuran yang **dikutip** dengan yang ada di
  disk (`sha256sum`), bukan dengan ingatan.

