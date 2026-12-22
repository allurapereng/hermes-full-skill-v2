## 13. Bias tunggal — jangan pernah mencampur arah dalam satu putaran

Operator menetapkan: **kalau sedang long, cari koin untuk long saja; kalau short, koin short saja.** Berlaku untuk
daftar sinyal **dan** engine eksekusi, bukan hanya tampilan.

- Bias diambil dari BTC (BTC wajib nomor 1 di daftar). Daftar koin difilter `arah == bias` sebelum diurutkan.
- Engine menolak entry yang arahnya ≠ bias **walaupun slot posisi kosong**; "ada slot" bukan alasan membuka lawan arah.
- Posisi lama yang berlawanan bias ditutup dengan tag `TUTUP-BIAS` dan dilaporkan sebagai biaya pembersihan,
  bukan sebagai hasil strategi — kalau tidak, winrate strategi baru ternoda oleh trade yang tidak mengikutinya.
- Konsekuensi yang harus disebut: saat pasar serempak turun, seluruh daftar bisa berisi SHORT semua. Itu benar,
  bukan bug; mengisi keragaman dengan satu LONG melawan bias justru kesalahan yang dilarang.
- **Panel rekomendasi (kartu "layak LONG/SHORT") wajib memakai gerbang bias yang sama — bukan hanya daftar sinyal.**
  Produsen (screener) menandai tiap baris `searah_bias` dan mengurutkan yang searah lebih dulu; UI menyediakan filter
  **"Searah Bias BTC" sebagai DEFAULT**, menulis label merah `MELAWAN BIAS BTC` pada baris yang melawan, dan menaruh
  hitungannya di catatan kartu (`BIAS BTC SHORT (1M & 5M searah) → searah 33 · MELAWAN 32 (jangan entry)`). Screener
  yang tetap menyodorkan puluhan kandidat LONG saat bias SHORT membuat operator menyimpulkan mesinnya melawan arah,
  dan seluruh angka panel lain ikut dicurigai.
- **Kartu TF yang arahnya melawan bias wajib membawa peringatan di tempat itu**, mis.
  `⚠ MELAWAN BIAS SHORT — jangan entry, hanya pullback`. Tanpa penanda ini TF kecil dipakai sebagai pembenaran entry
  lawan arah, dan kesalahan arah itu tercatat sebagai "sinyal mesin" padahal datang dari pembacaan TF yang dilawan.

