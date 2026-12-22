# Alur Muse (terverifikasi sampai kode ditukar)

1. `https://muse.ai/join` — hanya kolom email + Continue. Kode referal BUKAN di sini.
2. Email berisi **kode 6 digit** (subjek "Confirm your email…"); tidak ada tautan konfirmasi.
3. Masukkan kode → halaman birthday (Month/Day/Year, tombol **Confirm**).
4. `/access/verification` — verifikasi umur dengan kartu: nomor, MM/YY, CVV, negara, ZIP. ZIP wajib.
   Kartu uji 4111… ditolak; kartu asli lolos (authorization sementara).
5. Halaman chooser `Welcome to Muse … 1 profile will have access` → klik tombol `aria-label="Sign up as <email>"` (BUKAN **Create new account**; itu me-logout). Muse mengirim **kode 6 digit kedua** → isi → **Confirm**.
6. `/access/disclosure` → Continue (tanpa checkbox).
7. Chat onboarding: jawab nama → jawab nama agen → aplikasi terbuka.
8. Settings: `Ctrl+,` → **Redeem invite code** → satu input (enam kotak) → **Confirm** → modal "You're in".
9. Tenggat 48 jam sejak akun dibuat. Kode boleh sama untuk banyak akun; email/proxy/kartu harus berbeda.

## Satu sesi browser per akun
Untuk satu akun, tahap dipisah per perintah tetapi memakai profil yang sama; jangan menutup/menghapus profil di tengah alur. Untuk akun BERIKUTNYA, buat profil baru (`MUSE_PROF=…profile-<email>`): profil lama sudah login dan `/join` akan melewati form email.

## Batas pembuatan akun beruntun
Dari IP sama, Meta bisa membalas inline "We couldn't create your account. Try again." setelah birthday terisi walau data valid. Retry Confirm beberapa kali; kalau tetap, ganti jalur proxy residensial (gost HTTP 1082 → SOCKS 1081). Kegagalan ini bukan kode/email salah.

## Urutan rotasi saat diblokir
proxy mati → email baru → kartu berikutnya. Kode tidak dirotasi.
Jangan membuat akun kedua dengan email yang sama setelah banned: pakai email baru.

## Kartu
Satu kartu untuk banyak akun memicu deteksi duplikat. Batasi 3 pemakaian per kartu
per 24 jam. Kalau punya kartu virtual, satu kartu per akun paling aman.

## Di VPS ini
- Jalankan dengan `xvfb-run -a` (tanpa layar X). Tangkapan layar disimpan ke `~/.hermes/muse/shots/`.
- Proxy ber-auth SOCKS5: jalankan `gost -L :1081 -F socks5://user:pass@host:port`, isi `socks5://127.0.0.1:1081`.
- Tanpa `HERMES_EMAIL_DOMAIN`/`HERMES_GMAIL_USER`, `flow.py full` membuat inbox mail.tm sendiri (`temp.json` 0600).
- Settings bukan URL: `/settings` 404 saat login; pakai `Ctrl+,` lalu klik menu.
