## 11. Pemantauan posisi live + notifikasi (anti-spam)
Saat operator bilang "sudah short/long, bantu pantau": jalankan proses PM2 pemantau (siklus 60 dtk) yang membaca payload
analisa + `positionRisk` + `openAlgoOrders`, lalu kirim Telegram **hanya** pada kejadian berikut:
1. arah sinyal berbalik (long ↔ short)
2. keyakinan berubah ≥10 poin
3. harga menyentuh zona entry / invalidasi / TP1 (toleransi 0,12%)
4. posisi berubah profit ↔ minus, atau uPnL berubah ≥$3

Aturan pelaksanaan:
- **Panel sinyal TIDAK mengirim Telegram.** Operator mematikan notifikasi Telegram untuk `/SINYAL` (saklar `SINYAL-NOTIFY-STOP`); satu-satunya kanal update = halaman web (refresh 8 detik) dengan daftar **“Tersaring hari ini”** yang menulis alasan tiap koin gugur. Jangan menyalakan notif lagi tanpa perintah eksplisit.
- **Anti-spam per jenis pesan** (jeda 15 menit, state di berkas JSON), karena operator membenci notifikasi berulang.
- Token Telegram dibaca dari `/root/.hermes/.env` yang memakai **dua format** (`KUNCI=nilai` dan `KUNCI nilai`);
  parser yang hanya mencari `=` akan menganggap token kosong.
- Kirim satu pesan status di awal sebagai bukti kanal hidup, lalu diam sampai ada kejadian.
- Saklar berhenti berbasis berkas (`PANTAU-*-STOP`), bukan kill manual, supaya bisa dimatikan tanpa menghentikan PM2 lain.
- **Mematikan satu JENIS notif ≠ mematikan prosesnya.** Penulis notif menyimpan daftar `MATI = {"zona"}` dan melewati
  jenis itu di loop kirim sambil mencetak `mati: zona dilewati`; jenis lain (arah · keyakinan · invalidasi · uPnL)
  tetap hidup sehingga operator bisa mematikan tambahan dengan mengubah satu baris daftar saja. Uji dengan MENSTUB
  fungsi `kirim()` (cetak saja, jangan kirim) sambil menyetel data pemicunya — menguji memakai pengiriman nyata =
  spam ke Telegram operator, dan itu justru yang dia minta dihentikan.
- **Permintaan "matikan notif di sini" = matikan KANAL, bukan satu jenis.** Hentikan kanal itu di proses pengirimnya
  (`pm2 stop/delete <nama> && pm2 save`) dan pasang saklar berkas pada setiap penulis lain yang bisa menyentuh kanal
  sama (`SINYAL-NOTIFY-STOP`, `LAPORAN-NOTIFY-STOP`) supaya skrip yang belum jalan pun tidak mengirim. Pindahkan isi
  yang masih diinginkan ke kanal grup yang sudah ada, lalu laporkan tiga hal: kanal mana mati, kanal mana yang masih
  mengirim, dan satu perintah untuk menyalakannya lagi. Operator menguji ini dengan bertanya — kalau dia masih menerima
  satu pesan dari kanal yang katanya sudah mati, seluruh laporan dianggap belum dikerjakan.

