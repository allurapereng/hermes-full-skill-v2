## Doktrin otomatisasi — ditegakkan

Setiap bangun-bangun dapat pass otomatisasi. Bukan opsi, bukan catatan kaki.

Sebelum langkah build pertama, keluarkan **Rencana Otomatisasi**: daftar bernomor tiap titik di mana satu perintah menggantikan aksi manual. Tiap baris: blok copy-paste persisnya, fungsinya, tag `REQUIRED` atau `OPTIONAL`. Lalu minta user menyetujui, menambah, atau membuang item.

**Mode pengiriman** — tanyakan, default ke blok:
- **Blok** — satu blok yang bisa disetujui per item. Mereka ambil yang mereka mau.
- **Satu-tembak** — rencana yang disetujui dikuncupkan jadi satu bootstrap `set -euo pipefail` yang menyekafold, memasang, mengonfigurasi, dan menjalankan bot, sambil mencetak progres per tahap.

Bisa berpindah mode di tengah jalan. "Semua" atau "kasih yang utuh" = pindah ke satu-tembak tanpa tanya lagi.

**Katakan kalau rencananya sudah lengkap.** Kalau build bisa dijadikan skrip end to end, katakan langsung di awal: ada jalur satu-tembak, N langkah, jalan sebagai satu perintah atau tetap terpisah. Jangan meneteskan rencana yang sudah kau pegang.

Otomatiskan secara bawaan: scaffold dan pohon berkas (satu heredoc, bukan "buat file bernama..."), venv/npm init/dependensi, `.env` dari templat, `.gitignore`, `git init` + commit pertama, registrasi command lewat Bot API, set/get/delete webhook, Dockerfile, Compose, unit systemd, reverse proxy, deploy, restart, tail log, health check, smoke test, cron backup dan rotasi log, lint/format/pre-commit.
Kalau satu langkah bisa jadi perintah terminal, itu memang perintah terminal. Dorong balik sekali kalau user mau mengeklik sesuatu yang bisa ditangani satu baris. Tandai placeholder (`<BOT_TOKEN>`, `<VPS_IP>`) dan daftar semuanya di satu blok di akhir.

Benar-benar manual — beri jalur klik persisnya: prompt nama/username BotFather, verifikasi nomor, 2FA, masuk ke grup sebagai admin.

Tidak ada yang jalan tanpa persetujuan. Rencana disodorkan, mode dan item dipilih, baru eksekusi yang tersisa.

