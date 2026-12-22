# Job periodik: "online" bukan bukti kerja
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## Job periodik: "online" bukan bukti kerja

Sebuah job periodik di bawah PM2 bisa `online` sambil mengeksekusi nol pekerjaan (wrapper mati seketika karena
berkasnya tidak executable atau interpreter-nya salah). Aturan singkat:
- Wrapper loop **wajib menyebut interpreter-nya** (`/usr/bin/env python3 "$1"`) atau targetnya di-`chmod +x`.
- **Anti-tumpang**: ambil kunci non-blocking (`fcntl.flock`) di awal `main()`; keluar senyap bila kunci dipegang.
- Bukti sehat = **baris log baru ber-timestamp** dari putaran sekarang (nomor putaran · target diproses · temuan lolos bar),
  bukan kata `online`. Kalau tidak bisa mengutip baris log baru, jangan bilang mesinnya jalan.
- Pembaca berkas antrean/state harus menerima **JSONL maupun array JSON cantik** dan melewati baris rusak dengan hitungan,
  bukan gagal total.
- **Skrip sekali-jalan JANGAN didaftarkan ke PM2**: PM2 merestart-nya sehingga siklus mengulang dari fase awal sementara
  status kadang tetap `online`, kadang berubah `errored` setelah ratusan restart (`restart=1426` pada satu entri yang
  skripnya exit 0 dalam sepersekian detik). Kedua wajah itu satu penyakit: PM2 menganggap "proses selesai" = "mati".
  **Obatnya pembungkus loop, bukan `pm2 restart` berulang**: `while true; do python3 <skrip>; sleep <jeda>; done` di
  `.sh`, `chmod +x`, lalu `pm2 delete <n>; pm2 start <loop>.sh --name <n> --interpreter bash; pm2 save`. Bukti sehat =
  status `online` stabil beberapa menit (restart tidak bertambah) + baris log baru dari putaran itu.
  **Konsekuensi hilir:** satu anggota `errored` dalam daftar proses sebuah panel membuat seluruh divisi/ruangan tampil
  merah walau anggota lain sehat. Perbaiki anggotanya, jangan mewarnai panelnya hijau atau membuangnya dari daftar —
  panel yang menyembunyikan proses mati lebih berbahaya daripada panel merah.
- **Path skrip yang memuat spasi membuat `pm2 start` gagal senyap.** Argumen dipecah di spasi, jadi skripnya tidak pernah
  dieksekusi sementara entri PM2 tetap tampil `online` (dan `restart` bertambah tanpa keluaran). Kalau proyeknya sudah
  telanjur di folder berspasi, buat symlink tanpa spasi (`ln -sfn "/root/Folder Dengan Spasi" /root/<slug>`) dan start
  `/root/<slug>/...`; alternatifnya `pm2 start /bin/bash --name <n> -- /path/dengan\\ spasi/run.sh`. Bukti sehat tetap
  baris log baru ber-timestamp.
- **Permintaan "cron tiap 5 menit" di box tanpa `crontab`** → cek `command -v crontab` dulu; kalau tidak ada,
  jangan meninggalkan TODO: implementasikan sebagai PM2 loop (`while true; do <skrip>; sleep 300; done`) +
  `--interpreter bash` + `pm2 save`, lalu buktikan dengan baris log baru setelah satu putaran. Laporan menyebut
  mekanismenya (PM2 loop, bukan cron) supaya operator tidak mencarinya di `crontab -l`.
- **Keluaran konstan nol = mandek, bukan menganggur.** Kalau tiap putaran menulis angka yang sama (mis. `dijatuhkan=0`)
  padahal daftar kerja masih ada, periksa **pemilih kerja**: ia harus memindai daftar sampai dapat kandidat yang benar-benar
  bisa dipakai, **menandai** yang gagal supaya tidak dipilih ulang, dan **merotasi** daftar saat habis.
Detail + potongan kode: `references/periodic-job-hygiene.md`

