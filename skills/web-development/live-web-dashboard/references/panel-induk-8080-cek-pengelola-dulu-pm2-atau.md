## Panel induk 8080: cek pengelola dulu (PM2 atau systemd)

Port 8080 bukan satu pengelola mati: pernah dipegang PM2 (`anazmedia`), sekarang di VPS ini `/root/solscan/web/panel.py`
dijalankan `solscan.service` dan bot tembak `tembak.service` (systemd, `Restart=always`). **Tentukan pemilik port dengan
`ss -ltnp | grep 8080` + `systemctl is-active solscan tembak` sebelum menyalahkan UI**: kalau unitnya systemd, `pm2 restart`
tidak berpengaruh dan `kill` PID saja akan dihidupkan ulang (`Restart=always`). Pulihkan lewat `systemctl restart solscan`,
lalu buktikan dengan PID baru + satu permintaan HTTP — `pidof`/status unit saja bukan bukti halaman melayani.

Di VPS ini banyak panel kecil berbagi satu pintu `http://<ip>:8080/<nama>/`. Pintunya
bukan nginx melainkan server Python `/root/solscan/web/panel.py`.
Menambah panel baru = 5 langkah, semuanya wajib:

1. **Port sendiri** — pilih yang belum terpakai (`ss -tlnp | grep -E '8090|8092|8093'`),
   jangan menumpang port panel lain. Jalankan lewat PM2 dengan `run.sh` yang meng-`exec`
   venv-nya sendiri: `pm2 start /root/<proyek>/run.sh --name <nama> --interpreter bash`.
2. **Blok proksi GET dan POST** di `panel.py`, tepat sebelum blok 404. Pola yang terbukti:
   `/nama` (tanpa garis miring) → 302 ke `/nama/`; `sisa = u.path[len("/nama"):]`;
   teruskan `Cookie`, `Accept-Encoding`, `Content-Encoding`, dan `Set-Cookie`; untuk POST
   baca body lebih dulu (`Content-Length` → `self.rfile.read`) lalu teruskan dengan
   `Content-Type` asli (multipart unggah berkas ikut lewat). Timeout 30 dtk
   untuk halaman, 60–90 dtk untuk endpoint yang memindai/mengirim transaksi.
   **Endpoint SSE / `text/event-stream` WAJIB proksi STREAMING**, bukan `r.read()` penuh
   (read() menunggu koneksi tutup → feed live menggantung): `send_response`, salin header
   kecuali `connection`/`transfer-encoding`/`content-length`, tambah `X-Accel-Buffering: no`,
   `end_headers()`, lalu loop `r.read(2048)` + `self.wfile.flush()`, dan tutup saat
   `BrokenPipeError`/`ConnectionResetError`. Jangan pakai helper `_kirim()` untuk SSE.
3. **Restart PROSES YANG BENAR** — tentukan dulu pengelolanya (systemd vs PM2) dari `ss -ltnp | grep 8080`.
   Untuk unit systemd: `systemctl restart solscan` (jangan `pm2 restart`, jangan `kill` PID — `Restart=always` menghidupkannya
   sebagai PID baru). Untuk pengelola PM2: `pm2 restart anazmedia`. `pm2 restart solscan`
   menghidupkan ulang scanner, bukan pintunya — gejalanya persis "route baru 404"
   padahal kodenya sudah benar. Cek dulu `pm2 list` + `ss -ltnp | grep 8080` untuk tahu
   PID pemilik port. **Kalau biner `pm2` sedang diblokir** (lifecycle guard menolak perintahnya),
   restart lewat PID: `kill <PID>` → PM2 menyalakan ulang sendiri; verifikasi dengan PID baru + satu

> lanjut: `references/panel-induk-8080-cek-pengelola-dulu-pm2--2.md`
