# Login akun Telegram user dari VPS: JANGAN diulang-ulang

Terbukti 7 Okt 2026 di `/root/hoodsniper` (VPS UpCloud Singapura, akun Indonesia).
Telegram **memblokir** login akun user (Telethon) dengan pesan resmi:

> Nobody gained access to your chats because the login was not completed.
> The code was entered correctly, but sign in was not allowed, because this
> code was previously shared by your account.

## Pemicu (ketiganya ikut andil)
1. **Geo mismatch** — permintaan login datang dari IP datacenter Singapura,
   sedangkan akun aslinya di Indonesia. Telegram anggap ini "new device".
2. **`send_code_request` berkali-kali** (3x dalam 3 menit) — tiap permintaan
   baru membuat kode lama expired, dan menaikkan skor risiko.
3. **Kode disubmit dengan jeda >1 menit** — kode sign-in Telegram umurnya
   pendek; lewat itu langsung `PhoneCodeExpiredError`.

## Aturan kalau tetap mau coba
- SATU kali `send_code_request`, submit **< 60 detik**, jangan ulang.
- Kalau gagal → BERHENTI hari itu. Percobaan berikutnya dianggap serangan.
- Login 2 tahap (`send` → tunggu kode → `verify`) di proses TERPISAH terlalu
  lambat untuk Telegram. Pakai **satu proses hidup** yang menunggu kode dari
  file (`tools/tg_login_live.py`) supaya `phone_code_hash` dan submit
  berasal dari proses yang sama.
- Baca pesan `Login code` **paling bawah** di chat Telegram (kalau minta kode
  beberapa kali, kode lama sudah mati).

## Alternatif yang lebih aman (urutan rekomendasi)
1. **Daftar akun Telegram BARU langsung dari VPS** — nol geo mismatch, akun
   memang milik VPS itu. Ini jalur paling bersih untuk bot.
2. **Proxy residensial Indonesia** saat login dan saat sesi dipakai.
3. **SKIP @RickBurpBot / @tokenscan.** 5 gerbang sendiri (umur X, umur domain,
   reuse X, reuse URI, dev 1 koin, audit mint/freeze authority) sudah jadi
   lantai keamanan. Rick sifatnya cuma alarm tambahan, bukan syarat bot jalan.

## Yang TIDAK boleh dilakukan
- Jangan simpan OTP ke memori/log/skill.
- Jangan tulis token bot / api_hash ke file catatan; cukup di `.env` (chmod 600).
- Jangan retry login setelah Telegram kirim pesan blokir.
