# 7. MEKANIKA EKSEKUSI (pelajaran yang memakan satu run gagal)

## 7. MEKANIKA EKSEKUSI (pelajaran yang memakan satu run gagal)
- **Panggilan terminal yang ditolak karena sintaks backgrounding (`nohup`, `&`, `2>&1`) ditolak UTUH — heredoc di dalamnya TIDAK pernah jalan.**
  Gejalanya muncul belakangan: proses latar gagal dengan `can't open file '<skrip>'` karena skripnya memang tak pernah tertulis.
  Karena itu: **tulis skrip lewat `write_file` dulu**, baru jalankan dengan `background=true` (+ notifikasi) di panggilan terpisah.
- **Jangan pernah menunggu di foreground** (`sleep`, polling). Jalankan pekerjaan panjang di latar, lalu uji kesiapannya/ hasilnya di panggilan terpisah.
- **Setiap operasi massal (tulis banyak berkas, arsip besar, sapuan) WAJIB punya backup bertimestamp SEBELUM jalan**, dan path backup-nya disebut di laporan. Tanpa backup = gagal.
- **Verifikasi adalah bagian dari pekerjaan, bukan hiasan.** Operasi massal ditutup dengan menjalankan validator (mis. `yaml_check.py`, `skill_lint.py`) + tabel angka sebelum/sesudah. Kalau validator gagal: **pulihkan dari backup**, jangan menambal sambil jalan.
- **Skrip harus idempoten/re-runnable**: daftar path eksplisit (bukan wildcard rekursif), dan kalau dipanggil ulang tidak merusak hasil yang sudah benar.
- **Sesudah setiap penulisan ke sistem luar atau massal, baca ulang targetnya** (verify-by-read) sebelum mengklaim "selesai".
- **Berkas yang operator tempel lewat chat datang RUSAK sebagian — jangan ditulis apa adanya.** Transport memakan token: `__file__` jadi `file`,
  `__name__` jadi `name`, dan operator shell (`||`, `&&`) bisa hilang atau berubah jadi pipe (`[ -f x ]  { …; }` tanpa `||`, `$(…)  true` tanpa `||`).
  Rekonstruksi bentuk yang BENAR, lalu tulis daftar perbaikan dalam satu baris di laporan (`file→__file__`, `||` dipulihkan) — operator ingin paketnya jalan,
  bukan transkrip utuh dari yang ia tempel. Verifikasi sebelum mengklaim terpasang: `python3 -c "import ast;ast.parse(...)"` untuk `.py`,
  `bash -n` untuk `.sh`, lalu jalankan alatnya sekali (`--help`/uji kering). Paket yang "terpasang" tapi mati saat dijalankan = gagal.
- **Installer yang menulis ulang berkas — jalankan di kotak pasir dulu.** Kalau operator mengirim `INSTALL.sh` yang menimpa berkas yang sudah ada
  (versi ringkas vs versi lengkap), uji dengan `ROOT=/tmp/<tujuan-uji> bash INSTALL.sh` supaya terbukti jalan, lalu JANGAN jalankan di jalur kerja
  sebelum operator memutuskan versi mana yang menang; sebut konfliknya satu baris.

### 7b. MEMATIKAN PROSES — bunuh PENYALANYA, bukan prosesnya

Kalau operator bilang "matikan", ternyata tidak cukup mematikan PID: satu proses bisa dibangkitkan oleh **tiga penyala berbeda** (unit systemd, aplikasi PM2, dan `setsid` dari skrip lain), dan pola `ps | grep '[x].py'` dari dalam perintah yang cmdline-nya memuat pola sama bisa mencocokkan shell-nya sendiri. Urutan yang benar:

1. `ps -eo pid,ppid,args` untuk melihat **induk** tiap proses; `pm2 ls` / `systemctl list-units` untuk mencari penyala resmi.
2. Matikan penyala dulu: `systemctl stop <unit> && systemctl disable <unit>`, `pm2 stop <nama> && pm2 save` (stop tanpa `save` akan resurrect).
3. Baru matikan proses; untuk proses `setsid` tanpa unit, matikan skrip pembungkusnya (`run*.sh`, `loop_*.sh`, `pantau_*.sh`) — membunuh target saja membuat putaran berikutnya berjalan lagi.
4. Verifikasi dari HAL YANG BERBEDA dari yang dimatikan: `ss -ltn` untuk port, hitungan proses per nama skrip, dan berkas saklar. Jangan pakai pola grep yang sama dengan perintah yang sedang dijalankan.
5. Kalau operator meminta satu bagian dinyalakan lagi, nyalakan hanya itu (nama PM2/unit yang tepat) dan buktikan dengan PID + port, bukan dengan status "sekali perintah berhasil".

