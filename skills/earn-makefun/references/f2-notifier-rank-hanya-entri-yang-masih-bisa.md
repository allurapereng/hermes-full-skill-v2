# f2. Notifier rank: hanya entri yang masih bisa disubmit

### f2. Notifier rank: hanya entri yang masih bisa disubmit

Notif rank dibaca operator sebagai **daftar kerja**, bukan arsip. Dua kesalahan yang membuatnya berhenti berguna:
memantau bounty yang sudah tutup, dan memantau submission yang **bukan** entri final.

- Pantau **id entri FINAL** (yang ditunjuk `final`), bukan submission terbaru. Force_Last hanya menilai satu entri;
  memantau yang terbaru menampilkan angka entri yang tidak dihitung server dan menyembunyikan yang benar-benar bersaing.
- Tiap putaran baca `GET /api/competitions/<slug>`: bila `status` = `resolved`/`finished`/`closed`/`ended`, pindahkan
  barisnya ke `ENTRI-SELESAI.json` dan **jangan kirim lagi**. Bounty yang sudah selesai dan kalah tidak boleh muncul
  di laporan berikutnya.
- Kirim hanya bila isi pesan berubah (sha256 teks) — bukan tiap putaran — dan sertakan `sisa X jam` dari `deadline`
  supaya operator tahu apa yang masih bisa dikejar.
- Daftarkan entri baru **otomatis saat submit** (`rank_watch.py --tambah <slug> <sid> <tag>`); daftar hardcoded
  selalu basi dan membuat entri baru tak pernah dilaporkan.
- Rank blind dibaca dari `/rounds` (`blind_rounds.ranked`), metrik `lower` dihitung terbalik, dan entri yang lolos
  gate sesudah cutoff ronde baru dinilai di ronde berikutnya — jangan laporkan rank ronde lama sebagai hasil entri baru.
- Penjadwal untuk **seri bounty harian** harus keluar bersih setelah batas waktu (mis. 12 jam) dan mencatat
  "tidak terbit": seri bisa berhenti terbit tanpa pemberitahuan, dan berputar terus hanya menghasilkan log.
- **Mengganti notifier = berburu SEMUA produsennya, bukan menebak dari nama proses.** Notif yang masih muncul
  sesudah penggantian biasanya datang dari proses lain bernama lain (contoh nyata: yang mengirim masih `pantau-rank`
  sementara yang baru bernama `rank-watch`). Cari **template pesannya** di seluruh pohon skrip
  (`grep -rl "<potongan kalimat notif>" --include=*.py`), cocokkan dengan `pm2 list`, baru matikan yang benar:
  `pm2 stop/delete <lama>` → `pm2 save` → ganti skripnya dengan stub yang `exit 0` (aslinya disimpan `.bak-<tanggal>`).
  Terakhir **hapus nama proses lama dari daftar PIPELINE penjaga auto-restart** (`self_repair.py` dan sejenisnya);
  tanpa itu, mesin yang baru dimatikan hidup kembali pada putaran berikutnya dan operator melihat notif yang
  "sudah dihapus" muncul lagi. Bukti selesai: `pm2 jlist` hanya memuat nama notifier yang baru.
- **Sesudah mengubah skrip notifier: buang state hash-nya, restart PM2, lalu jalankan sekali di foreground.**
  Notifier yang hanya mengirim saat isi berubah menyimpan sha256 pesan terakhir; kalau state lama dibiarkan, pesan
  baru tidak pernah terkirim karena dianggap tidak berubah. Foreground sekali = melihat persis teks yang akan
  diterima operator (dan menangkap field kosong seperti "rank belum terbit") sebelum dijadwalkan.

