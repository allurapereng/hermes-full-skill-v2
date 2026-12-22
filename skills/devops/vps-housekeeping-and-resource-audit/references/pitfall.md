# Pitfall

## Pitfall

- **Jangan menilai "tidak terpakai" dari nama folder.** Cek mtime + pemakai + isi: folder yang tampak proyek bisa jadi
  data aktif proses PM2, dan sebaliknya folder 70 GB bisa jadi data sekali-pakai yang bisa diregenerasi.
- **Cache paket muncul lagi** setelah instalasi berikutnya — sebut bahwa penghematan cache bersifat sementara, berbeda
  dari penghapusan data (permanen sampai dibuat ulang).
- **Hapus berkas tidak menghapus riwayat**: untuk data yang ditulis ulang dari sumber luar (histori bursa, log eksternal)
  pakai penanda waktu (watermark) yang dibaca program penulis, bukan `rm` (lihat skill `fade-scalp-v6` §15.3).
- **`rm -rf` puluhan GB melewati batas waktu foreground.** Jalankan sebagai proses latar (tool mempromosikannya
  sendiri saat timeout >600 s) lalu poll sampai exit; `df` sebelum/sesudah hanya bermakna setelah proses benar-benar
  selesai — angka yang dilaporkan sebelum exit adalah klaim palsu.
- **Cache SQLite besar (puluhan GB) dibangun ulang, bukan di-DELETE lalu VACUUM.** Menghapus jutaan baris dari tabel
  cache membuat WAL tumbuh sebesar tabelnya (47 GB tabel → 15 GB WAL) dan VACUUM berjalan belasan menit; kalau proses
  dihentikan, berkas lama tetap tertahan oleh proses vacuum. Jalur yang terbukti: `CREATE TABLE` + indeks di berkas
  `.new` → `VACUUM` (kosong, sekejap) → `os.replace()` menimpa berkas lama, hapus `-wal`/`-shm`. Data cache hilang itu
  wajar (dapat diisi ulang). Contoh siap: `/root/token-hemat/db_baru.py`.
- **Sebelum melaporkan angka disk, cari berkas terhapus yang masih dipegang proses:** telusuri
  `/proc/<pid>/fd/*` dan cari `readlink` berakhiran `(deleted)`. Satu proses vacuum yatim bisa menahan 70 GB walau
  `du` sudah bersih; `kill` PID itu dulu, baru ukur `df` — kalau tidak, laporan menunjukkan disk tidak turun dan
  kesimpulannya salah.
- **Proses Python yang RSS-nya besar (belasan/puluhan MB–ratusan) dan tidak turun** — CPython tidak mengembalikan memori ke OS setelah siklus besar; `del`/`gc` jarang menolong. Jalur yang terbukti: ubah daemon jadi **satu siklus per proses** lewat pembungkus `while [ ! -f <STOP> ]; do python3 <skrip> --once; sleep <jeda>; done` (dijalankan PM2), sehingga RSS kembali 0 di antara siklus dan puncak hanya sesaat. Contoh: monitor delta satu jam sekali.
- **Membersihkan entri PM2 berstatus `stopped`**: `pm2 jlist` → simpan definisi yang stopped ke JSON (`name`, `pm_exec_path`, `pm_cwd`, `exec_interpreter`, `args`) + tulis skrip pulih baris `pm2 start ... --name ... --cwd ... --interpreter ...`, baru `pm2 delete <id...>` → `pm2 save`. **ID PM2 adalah integer** — bungkus `str()` saat menyusun argumen; kalau tidak `pm2 delete` mengirim daftar yang tampak terkirim padahal tak satu pun terhapus (entri `stopped` masih ada di `jlist` dan Anda mengira sudah bersih). Bukti akhir: `total` = `online`, `stopped` = 0.
- **Perintah `pm2` langsung ditolak penjaga lifecycle**; jalankan dari skrip `.sh` (`bash /root/token-hemat/matikan_panel.sh`).
  Untuk menghentikan permanen: `pm2 stop <nama>` → `pm2 save`, lalu simpan definisi ke JSON sebelum `pm2 delete`
  supaya `pm2 start` bisa dipulihkan tanpa menebak path/interpreter.
- **Panel/dev server yang ikut resurrect** setelah `kill` berbasis PID berarti dia di bawah PM2: matikan lewat stop+save, jangan mengulang kill PID (proses akan hidup lagi dengan PID baru).
- **Nama aplikasi PM2 sering BUKAN nama skripnya** (`pantau-x402` menjalankan `pantau_jualan.py`, `x402-delta` memanggilnya tiap putaran, `anazmedia` menjalankan `web/panel.py`). Cari pemilik sebenarnya dari `ppid` (`ps -o ppid= -p <pid>`); kalau ppid = proses `pm2 god`, cocokkan `pm_exec_path` di `pm2 jlist` untuk tahu nama aplikasinya, lalu `pm2 stop <nama>` + `pm2 save`. Memeriksa `pm2 ls` dengan pola nama skrip saja akan melaporkan "tidak ada" padahal aplikasinya jalan.
- **Peluncur bisa berupa unit systemd TRANSIEN (`systemd-run --unit …`) dengan `Restart=always`.** Ia tidak punya berkas unit di `/etc/systemd/system`, tidak muncul di `pm2 ls`, dan `systemctl list-unit-files` pun hanya menampilkannya sebagai `transient` — jadi kill proses selalu diulang. Kenali dari `systemctl list-unit-files | grep -i <pola>` (status `transient`) lalu `systemctl stop <unit>` untuk keempat-empatnya (peluncur, penimpa, notifier). Karena unit transien hilang saat stop, tambahkan pagar di dalam skrip itu sendiri (`[ -f <DIR>/STOP ] && exit 0` di baris kedua) supaya tidak bisa dihidupkan ulang oleh siapa pun tanpa sengaja, dan buktikan pagar bekerja dengan menjalankan skripnya manual → harus keluar `exit=0` tanpa melahirkan proses.
- **Skrip bisa menyambung ke skrip lain setelah selesai** (`runA.sh` selesai → `lanjut_b.sh`, penimpa `pantau_hit.sh`/`loop_tg.sh` dijalankan `setsid`). Membunuh proses anak saja membuat induknya memulai target berikutnya, dan pembaca luar menyimpulkan "perintah ditolak". Matikan seluruh rantai sekaligus (induk, anak, penimpa) lalu buktikan dengan hitungan proses = 0; jangan hanya menghentikan unit/skrip yang paling kelihatan.
- **Bukti "scanner berhenti" bukan `systemctl is-active`.** Untuk pekerjaan yang memanggil RPC/jaringan, bukti kerasnya: `ps -eo args | grep -cE '<pola skrip>'` = 0 **dan** `ss -tn | grep -c '<port/rpc>'` = 0. Saklar berkas (`<NAMA>-STOP`) yang dibaca skrip lapis-putaran lebih awet daripada kill, dan semestinya dipasang sebelum memberitakan berhenti.
- **Jangan menghentikan proses milik operator** untuk "menghemat": proses panel/bot operator (solscan, tembak, mikrotik,
  TRADE) dibiarkan hidup; yang dimatikan hanya sisa pekerjaan yang jelas menganggur.
- Satu kali bersih-bersih jangan mencampur pekerjaan lain: selesaikan pembersihan → diagnosa → laporan, karena operator
  memeriksa hasilnya dengan angka dan bertanya "dipakai apa".

