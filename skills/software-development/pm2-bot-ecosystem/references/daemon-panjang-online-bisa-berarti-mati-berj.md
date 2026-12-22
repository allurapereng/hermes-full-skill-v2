# Daemon panjang: `online` bisa berarti mati berjam-jam lalu

## Daemon panjang: `online` bisa berarti mati berjam-jam lalu

Job periodik berbohong lewat putaran kosong; daemon panjang berbohong lewat daftar yang basi. Kalau node/
indekser/crawler berjalan berjam-jam, jangan pernah menjawab "masih jalan" dari `pm2 list`.

**Tiga sinyal wajib, dan ketiganya harus setuju:** (1) port/RPC menjawab, (2) baris log **baru** — bandingkan
`ls -l --time-style=+%H:%M:%S <log>` dengan `date`, (3) PID hidup: `ps -eo pid,ppid,args | grep '[b]in --flag'`.
Log yang mtime-nya tertinggal berjam-jam = prosesnya sudah mati sejak lama walaupun status masih `online`.

Daemon panjang yang RSS-nya menetap ratusan MB walau kerjanya periodik (Python tidak mengembalikan
memori ke OS) lebih baik dipecah: proses baru tiap siklus lewat pembungkus
`while [ ! -f <DIR>/<NAMA>-STOP ]; do python3 <mesin>.py --once; sleep <detik>; done` yang dijalankan
PM2. RSS dilepas tiap selesai siklus, fungsi dan jadwal tetap sama; yang perlu dipantau justru
baris log siklus, karena proses yang mati di antara jadwal adalah keadaan normal.

- **Membunuh pembungkus shell tidak membunuh binernya.** Peluncur `sh -lc 'cd ...; /path/bin --flags'` adalah
  shell; `kill` ke PID shell meninggalkan biner asli hidup dan memegang lock DB/socket. Start berikutnya
  gagal `open main database [...]: resource temporarily unavailable` dan PM2 berputar ke `errored`.
  Cari anaknya lewat `ps -eo pid,ppid,args`, bunuh PID biner, tunggu hilang, baru restart.
- **Biner langsung, dengan plafon memori:**
  `pm2 start /path/bin --name <n> --max-memory-restart 9G -- --flag1 --flag2`. Tanpa `--max-memory-restart`
  OOM killer yang memutuskan (di box 15 GB, cache default 4 GB + data besar gampang kena); buktinya
  `dmesg | grep -i oom-kill` menyebut korban.
- **Restart harus melanjutkan, bukan mengulang dari nol.** Cetak titik lanjut (tinggi blok / cursor baris / offset)
  sebelum dan sesudah restart, dan masukkan angka itu ke laporan — kalau tidak, laporan mengklaim pekerjaan
  penuh padahal itu sisa dari run sebelumnya.
- Kegagalan berulang dengan pesan yang sama persis di `pm2 logs <n> --lines 8` = lock/port masih dipegang;
  jangan menambah `restart` dengan harapan berbeda.

> Dipindah ke `references/interpreter-dependensi-daemon-mati-karena-venv-b.md` — detail topik ini tidak lagi memakan konteks tiap muat.

> Dipindah ke `references/cek-beban-triage-kesehatan-vps-perintah-cek-beba.md` — detail topik ini tidak lagi memakan konteks tiap muat.

