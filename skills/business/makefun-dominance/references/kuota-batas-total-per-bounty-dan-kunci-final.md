## Kuota: batas TOTAL per bounty, dan kunci `final` sebagai jaring penyelamat

Kuota bukan hanya "N per hari": server juga menegakkan **batas total per bounty** dan menolak kiriman berikutnya
dengan pesan `the competition's total of 20 entries is reached: the entries kept count toward it`. Jadi:

- hitung sisa kuota dari **jawaban server** (`makefun status --competition <slug>` → baris "left today" dan
  "left in all"), bukan dari hitungan sendiri;
- hemat entri: satu iterasi = satu parameter yang dipilih dari skor entri sebelumnya, bukan dari selera;
- saat kuota total habis, **entri terakhir belum tentu yang terbaik** — pakai
  `node cli/makefun.mjs final <slug> <submission_id>` untuk menunjuk entri berskor tertinggi; kunci ini
  menggantikan entri terakhir sampai deadline dan bisa diganti atau dibatalkan (`--clear`);
- `final` **tidak** memakai kuota, jadi jalankan segera setelah skor terbaik diketahui — jangan menunggu submit baru.

