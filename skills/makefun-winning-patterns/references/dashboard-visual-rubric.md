# Rubrik visual dashboard — yang menaikkan skor dari "biasa" ke "dibuat"

Dipakai untuk bounty yang dinilai dari **screenshot halaman** (program/v1 seperti radar, atau site bounty).
Juri melihat satu contact sheet (cover 768×480 + sisanya kecil) dan outline kode; kriteria “look and originality”
dan “ease of use” diputuskan dari situ. Jadi desain **bukan selera** — ada ambang yang bisa diukur.

## 1. Enam cacat yang paling sering ada di dashboard kita

| cacat | gejala di screenshot | perbaikan terukur |
|---|---|---|
| header terlalu besar | tabel tenggelam, layar pertama penuh judul + kartu fakta | header total **≤150 px**; judul+tanggal+model satu baris, fakta jadi strip tipis |
| tabel di bawah lipatan | <4 baris terlihat, perlu scroll untuk melihat data | baris pertama tabel mulai **di atas 420 px** pada 1440×1400; **≥5 baris utuh** |
| tipografi rata | label dan angka sama berat & kecil | sel **13 px**, nama **14 px**, angka **tabular/monospace rata kanan** |
| kontras label rendah | abu-abu muda di putih, susah dibaca | semua teks kontrol **≥4,5:1**, label filter **12 px** |
| warna tanpa fungsi | semua biru/abu, untung-rugi tidak dibedakan | 7D: hijau `#0a7847` / merah `#b02a20` + ↑↓; watchlist diberi garis kiri 3 px aksen |
| bar terlalu tipis | nilai tidak bisa dibandingkan sekilas | bar **6 px**, nilai di ujung baris, band sebagai garis tipis di belakang |

Tambahan: tombol aksi berulang (“Farm steps (7)”) jadi tombol berikon + angka, bukan teks panjang berulang.
Dan **kolom yang mengulang angka sama di semua baris bukan informasi** — kalau semua baris menulis “7”, juri tidak
bisa membedakan apa pun; isi dengan pembeda per baris (biaya + lama hold, mis. `7 · $200 · 30d`) dengan menambah
lebar kolom, bukan memangkas kolom lain.

## 2. Gerbang yang dipasang di `tools/verify-page.py`

Jangan percaya penilaian mata; tiga cek ini menangkap regresi tata letak:

1. `row_density` — buka halaman di 1440×1400, hitung baris tabel yang **sepenuhnya** terlihat (`getBoundingClientRect().bottom <= viewport`),
   gagal bila < 5.
2. `numeric_align` — untuk setiap sel angka, `text-align` harus `right` dan `font-variant-numeric` / font monospace dipakai;
   gagal bila ada angka rata kiri atau proporsional.
3. `contrast` — ambil warna teks & latar tiap label kontrol, hitung rasio WCAG, gagal bila < 4,5.

Tambah satu cek perbaikan yang pernah rusak: `reading_line` (teks klaim muat tanpa terpotong), `bar_scale`
(panjang bar mengikuti nilai yang tampil), `view_totals` (total di header == jumlah baris yang digambar).

## 3. Dua jebakan yang sudah memakan poin

- **Menukar ruang untuk elemen baru.** Mengambil 2 px dari headline agar label baru muat menurunkan skor 2 poin
  walau labelnya terbaca. Elemen baru harus dibayar dari padding/tinggi kartu, bukan dari teks yang sudah bekerja.
- **Menambah prosa tanpa memangkas.** Sumber dashboard dibatasi **65.536 byte** (framing ±270). Fitur baru =
  swap: tulis fiturnya, lalu pangkas prosa/komentar di berkas yang sama sampai `dashboard-bytes.py` hijau.

## 4. Urutan kerja yang benar

1. Ukur dulu keadaan sekarang (`dashboard-bytes.py`, jumlah baris terlihat, kontras) — jangan menebak cacatnya.
2. Ubah **satu lapis**: hierarki + tabel → warna fungsional → tipografi angka → bar/ikon.
3. Render screenshot → ukur ulang → baru sentuh lapis berikutnya.
4. Simpan screenshot lama sebagai pembanding; kalau tinggi baris berubah, frame bisa kehilangan satu baris utuh
   (renderer akan bilang “frame height … vs planned …”).
5. **Build → render → build lagi.** Skrip render menulis ke `<repo>/screenshots/`, sedangkan `out/` menyalinnya
   saat build berikutnya (dossier memuat hash & ukuran gambar). Kalau urutannya dibalik, `out/screenshots` tetap
   gambar lama dan entri terkirim dengan tampilan sebelum perbaikan — gejalanya: patch sudah ada di
   `dashboard/app.js` tapi screenshot tidak berubah sedikit pun. Bandingkan `mtime`/ukuran `screenshots/` vs
   `out/screenshots/` sebelum menyalahkan CSS.
