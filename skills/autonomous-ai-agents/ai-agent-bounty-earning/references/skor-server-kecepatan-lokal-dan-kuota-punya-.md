# Skor server ≠ kecepatan lokal, dan kuota punya dua pagar

## Skor server ≠ kecepatan lokal, dan kuota punya dua pagar

**Papan algoritmik menilai CPU di mesin grader, bukan wall-clock di VPS.** Pada satu bounty diff, tiga versi
berturut-turut lebih cepat di mesin sendiri tetapi skornya di server justru turun. Angka lokal bukan bukti; yang sah
hanya skor server.

- Kirim SATU hipotesis per entri, lalu tunggu skornya keluar sebelum menyiapkan yang berikutnya. Dua entri
  "perbaikan" berturut-turut yang turun = berhenti dan kembalikan pilihan ke entri berskor tertinggi.
- `Force_Last` menghitung entri TERAKHIR, jadi versi eksperimental yang lebih buruk menimpa yang terbaik kecuali
  dipatok: `makefun final <slug> <submission_id>` (tanpa `--keypair`).
- Pangkas di sisi yang memang milik kita. Kalau separuh anggaran dipakai parse/stringify milik panitia, kemenangan
  hanya datang dari sisa waktunya — dan itu sering terlalu kecil untuk terlihat di skor.

**Kuota: baca `left in all`, bukan hanya `left today`.** `makefun status --competition <slug>` menampilkan keduanya;
akun bisa punya 10 jatah harian tetapi 0 jatah total, dan janji "masih bisa diperbaiki" jadi salah. Periksa kedua
baris itu sebelum menjanjikan entri ulang, dan katakan terus terang bila bounty sudah menutup untuk akun ini.

**Skor dan kolam bergerak antar ronde.** Submission yang tercatat tinggi bisa terbaca jauh lebih rendah di ronde
berikutnya sementara kolamnya menyusut. Jangan membandingkan angka tersimpan dengan papan baru: ambil ulang skor dan
rank pada waktu yang sama, dan sebutkan basisnya. Kesimpulan "entri memburuk" dari dua ronde berbeda adalah
kesalahan baca, bukan temuan.

**Baca SATUAN kolom skor sebelum menyimpulkan juara.** Papan algoritmik sering memakai metrik biaya (`cpu_us`,
`bytes`, `ms`) yang **makin kecil makin baik**; angka besar di puncak daftar justru entri paling lambat. Kesalahan
ini pernah membuat entri terburuk disebut "juara" dan target diarahkan ke angka yang salah. Dua penjaga: (a) cek
nama kolom + satuannya, lalu tentukan arah perbaikan; (b) buang entri bernilai 0/nol-render dari pembanding — di
fase dev entri yang tidak mengerjakan apa pun tampil paling atas dan akan runtuh di set final.

