## Prosedur menambah divisi (urutan wajib)

1. **Tambah blok dict LENGKAP** ke `DIVISI` — semua field yang dipakai kode lain: `pos`, `tugas`, `output`,
   `warna`, `pm2` (boleh `[]`), `pantau` (boleh `[]`), `tautan`.
2. **Tambahkan kodenya ke `KODE_SAH`** di posisi urutan yang diinginkan. Blok dict saja TIDAK cukup.
3. `python3 -c "import ast;ast.parse(open('<server>.py').read())"` — harus bersih.
4. `pm2 restart kantor`, tunggu port menjawab, lalu **hitung dari API** (jangan dari hasil pencarian teks manual), dan bandingkan dengan
   **angka yang diharapkan** — bukan hanya "lebih besar dari sebelumnya". Menambah 6 divisi sekaligus lalu membaca
   `len(divisi) >= 20` meloloskan penyisipan yang hanya mendarat separuh.
5. Baca `/kantor/` (200) dan `/kantor/<kode>` (200) — jangan hanya percaya status PM2.
6. Periksa job desk tiap divisi baru lewat kunci **`jobdesk`** pada respons API (lihat pitfall di bawah), supaya
   divisi yang tersisip kosong tidak lolos sebagai "sudah masuk".

