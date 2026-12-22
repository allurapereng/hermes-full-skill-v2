# Feed publik yang dihasilkan daemon: tulis ke origin yang SEDANG melayani

Berlaku untuk berkas yang disajikan publik dan dibangun berkala oleh daemon: manifest discovery, feed delta
katalog, sitemap, katalog JSON.

## Masalah

Path tujuan sering tertanam di kode dan tidak ikut berubah saat infrastruktur berpindah (hosting → VPS).
Daemon lalu mengunggah ke path lama, mencetak baris "unggah ... = " yang tampak sukses, sementara URL publik
tetap menyajikan berkas berhari-hari — dan nilai balik fungsi unggah bisa KOSONG tanpa galat.

## Aturan

1. Tulis LOKAL secara atomik ke akar yang benar-benar dilayani sekarang: `open(path+'.tmp','w')` lalu
   `os.replace(path+'.tmp', path)`. Jangan pernah menulis langsung ke berkas yang sedang disajikan.
2. Unggahan remote (MCP/hosting) tetap boleh sebagai cermin, tetapi bukan satu-satunya jalur dan bukan bukti.
3. Kalau ada dua jalur publik (akar domain dan subpath), tulis keduanya dari satu sumber teks.
4. Bukti selesai diambil dari LUAR proses: `generated_at` di dalam respons URL publik harus baru, dan mtime
   berkas lokal ikut baru. Keluaran fungsi unggah yang kosong tidak dihitung.
5. Jangan menilai keberhasilan dari log daemon; kalau `curl` ke URL masih memuat `generated_at` lama, siklus
   dianggap gagal walau log penuh baris normal.

## Gejala yang menipu

- Log berisi `unggah delta.json(create_file)=` dengan sisi kanan kosong → fungsi mengembalikan string kosong,
  sering karena MCP/host membalas halaman tanpa isi. Tetap "sukses" menurut kode.
- `stat` berkas lokal menunjukkan tanggal lama walau daemon baru saja berjalan → blok penulisan lokal memang
  tidak pernah dieksekusi (mis. disisipkan di dalam cabang yang sudah `return`).
- Uji cepat: jalankan satu siklus `--once`, lalu baca URL publik; kalau `generated_at` tidak berubah, tambalan
  belum mengenai jalur eksekusi.
