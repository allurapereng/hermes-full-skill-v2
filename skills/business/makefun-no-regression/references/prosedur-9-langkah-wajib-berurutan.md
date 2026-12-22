## Prosedur (9 langkah, wajib berurutan)

0. **Hitung kuota SEBELUM membangun.** `makefun status --competition <slug>` → `left today`.
   Kalau 0, atau deadline jatuh tepat 00:00Z (reset harian = penutupan), tidak ada entri yang bisa
   dikirim hari itu — membangun karya hanya membuang waktu. Ini pernah terjadi: edisi-46 selesai
   dengan gate 10/10 tetapi ditolak `today's cap of 10 entries is spent`.
1. Kumpulkan tangga skor bounty itu (semua versi + skor + apa yang berubah). Tanpa itu, berhenti.
2. Tentukan `B` dan `T`. Kalau tidak ada `T`, pakai B + jarak ke juara terdekat yang bisa dibedah.
3. Pilih SATU elemen yang sudah ada dan **menulis ulang** isinya jadi informasi baru yang bisa diperiksa
   (angka yang bisa dijumlah pembaca, tanggal yang bisa dicocokkan, indeks yang bisa dihitung).
4. Tulis prediksi: arah + mekanisme + elemen mana + bbox perkiraan.
5. Jalankan `scripts/gerbang.py` — kalau TOLAK, jangan render.
6. Render. Ukur diff piksel vs versi terbaik: semua perubahan harus di dalam bbox (Hukum 3).
7. Jalankan gerbang bentuk (kontras, spill, gate lokal) — cacat bentuk membatalkan percobaan.
8. Submit hanya bila gerbang LULUS. Kirim screenshot ke operator.
9. Setelah skor keluar: catat delta di tabel kelas perubahan (Hukum 1). Tabel itu yang membuat skill ini makin pintar.

