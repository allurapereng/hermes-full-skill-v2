# 15. Kontrak fungsi analisa & ketahanan proses (dua bug yang mematikan sinyal tanpa suara)
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## 15. Kontrak fungsi analisa & ketahanan proses (dua bug yang mematikan sinyal tanpa suara)


1. **Fungsi analisa yang bisa menolak koin WAJIB mengembalikan `{"gagal": "<alasan>"}`, bukan `None`.**
   Pemanggil harus memeriksa `.get("gagal")` sebelum memakai field lain (`arah`, `skor`, `zona`).
   Mengembalikan `None` + pemanggil yang tidak memfilter menghasilkan dua kegagalan sekaligus: siklus mati dengan
   `KeyError: 'arah'` ATAU daftar kosong tanpa penjelasan, dan panel tampak “tidak ada sinyal” padahal mesin rusak.
   Alasan gagal juga dipakai untuk panel “Tersaring hari ini” — transparansi ini yang membuat operator percaya.
2. **`pm2 save` setelah menyalakan stack trading.** Setelah host/PM2 restart, proses yang tidak tersimpan hilang dari
   daftar (mesin sinyal, paper, panel bridge) dan berhenti berjam-jam tanpa alarm. Jalankan `pm2 save` setiap kali
   selesai menambah proses, lalu verifikasi dengan `pm2 list` — status `online` pada dump lama bukan bukti proses baru hidup.
3. **Statistik hanya dihitung dari transaksi setelah stempel reset.** Untuk “reset histori”, tulis penanda waktu
   (`RESET-SEJAK.json`) dan filter income bursa `time >= stempel`; menghapus file saja tidak menghapus riwayat bursa.
   Arsipkan state lama ke `arsip-reset-<stempel>/` (paper state, ledger, pelajaran, berkas panel), jangan dihapus, dan
   **reset hanya menyentuh catatan — posisi/order milik operator tidak pernah disentuh** (aturan `PANTAU-SAJA`).
   Jalankan reset setiap kali aturan arah/ukuran berubah, supaya winrate aturan baru tidak tercampur performa lama:
   laporan `0 trade · WR 0%` setelah reset adalah bukti bersih, bukan kegagalan strategi.
4. **Equity paper wajib menyertakan margin yang terkunci:** `equity = saldo + Σmargin posisi + uPnL`. Memakai
   `saldo + uPnL` saja membuat drawdown tampak 75% padahal modal utuh.
5. **Proses yang memegang state di memori akan menimpa perubahan dari luar.** Engine yang memuat `state.json` sekali
   saat start lalu menulis ulang seluruh isi setiap siklus akan menghapus posisi yang dibuka proses lain (skrip pilih
   kandidat, perintah manual) pada putaran berikutnya — gejala: posisi muncul lalu hilang sendiri dalam <1 menit.
   Perbaikan: **muat ulang state dari disk di awal setiap siklus** (`s = muat()` sebelum cek exit), dan tulis hanya
   setelah perubahan. Buktikan dengan mengecek state + endpoint panel **setelah 2 siklus**, bukan segera setelah buka.
6. **Koin mikro ditolak sebelum apa pun dihitung** (`harga < 1e-6`). Satu tick bursa pada harga orde `1e-8` menggeser
   ~30% harga, sehingga SL/TP berjarak ATR (≈0,3%) mustahil tersentuh dan satu trade bisa mencatat kerugian ratusan
   persen margin tanpa satu pun aturan strategi dilanggar. Gerbang lengkap (urutan sisi SL/TP, batas 3% harga, jaring
   pengaman −140% margin) + anatomi kejadiannya: skill `futures-entry-precision`.
7. **Selepas menambal modul analisa, restart PROSES PEMILIKNYA — bukan cukup berkasnya ditulis.** Modul yang diimpor
   sekali oleh proses PM2 berumur panjang (`live_engine.py` memuat `multi_tf.py` / `futures_scan.py` lewat
   `importlib`) tidak ikut berubah saat berkasnya dipatch: JSON keluaran tetap berbentuk lama (field baru tidak ada)
   walau `ast.parse` bersih. Buktinya bukan isi berkas, tapi **JSON yang ditulis ulang memuat field baru** setelah
   `pm2 restart trade-live` (atau jalankan satu siklus penuh sekali). Bila JSON masih lama sesudah restart, curigai
   penulisnya proses LAIN — telusuri `pm2 jlist` → `pm_exec_path` sebelum menyalahkan patch.
8. **Gerbang volume relatif tidak boleh menghitung candle yang BERJALAN.** Candle 15M yang baru jalan terisi
   sebagian, sehingga `vol_rel = vol[-1]/rata20` selalu kecil (0,03–0,25×) walau volume normal — gerbang ≥0,70×
   membuang SEMUA kandidat di jam sepi dan mesin "0 koin" tanpa salah arah. Rumus benar:
   `max(vol[-1], vol[-2]) / rata-rata 20 candle sebelum keduanya`. Gejala pengenalnya: semua kandidat gugur dengan
   alasan yang sama pada jam yang sama.

