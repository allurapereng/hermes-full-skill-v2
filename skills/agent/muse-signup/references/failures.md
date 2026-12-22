# Kegagalan

## Temuan nyata 18 Des 2026 (wajib dibaca)
- Setelah kode email & birthday, Muse meminta **kartu kredit untuk verifikasi umur** di `/access/verification`. Tanpa kartu, akun belum dibuat.
- `4111 1111 1111 1111` lolos format (badge VISA) tetapi server membalas modal **"Couldn't verify card info"** — kartu uji tidak bisa otorisasi. **Kartu asli lolos** (authorization sementara, bukan charge).
- ZIP wajib: kosong → "Enter ZIP code." sebelum request dikirim. Negara juga wajib cocok.
- Alternatif tanpa kartu: tombol Instagram/Facebook pada halaman verifikasi.
- `/settings` 404 walau login → Settings hanya lewat `Ctrl+,` lalu klik menunya.
- Sukses redeem = modal **"You're in — Your invite code was redeemed."**; bukan toast kecil.

| Sinyal | Sebab | Tindakan |
|---|---|---|
| 403 / "blocked" | IP proxy terdeteksi | tandai proxy mati, ganti, ulangi |
| captcha | skor browser rendah | pause, selesaikan manual, profil tetap dipakai |
| "already registered" | email terpakai | email baru |
| "Couldn't verify card info" | kartu uji/ditolak | pakai kartu asli, atau Instagram/Facebook |
| "Enter ZIP code." | ZIP kosong | isi negara + ZIP yang cocok |
| "card declined" | kartu ditolak / limit | rotasi kartu, cek saldo |
| 3DS / OTP bank | verifikasi bank | pause, minta user |
| "Page not found" di /settings | Settings bukan URL | buka via Ctrl+, lalu menu Settings |
| redeem sukses tapi modal tak muncul | field berubah | screenshot + `page.content()` 2000 char, perbaiki selektor |

## SOCKS dengan autentikasi
Chromium mengabaikan user:pass pada SOCKS5. Kalau proxy butuh auth, jalankan
`gost -L :1081 -F socks5://user:pass@host:port` di VPS, lalu isi `socks5://127.0.0.1:1081`
di file proxy.

## Batas realistis
Muse memakai Cloudflare dan verifikasi kartu. Dari 10 percobaan, siapkan ekspektasi
5-7 akun lolos. Yang gagal bukan berarti skill rusak.

## Bug yang sudah diperbaiki di skill ini
- Indentasi `email = ctx["email"]` di tengah fungsi (penyebab IndentationError).
- Dry-run lama tetap menekan submit; sekarang berhenti sebelum submit.
- Password kini disimpan lewat `pool.save_creds()` mode 600 (redeem membutuhkannya).
- `tunggu_pesan()` membaca `messages[0]` = pesan API AgentMail terbaru-dulu tidak dijamin → mengurutkan
  `timestamp/created_at` menurun dulu; tanpa ini kode email kedua (OTP2) tidak pernah terbaca.
- `token_baru()` belum didefinisikan padahal dipanggil; definisi: baca `key_file` dari `temp.json`,
  ambil API key AgentMail. Bila tidak ada → NameError di tengah flow (gejala sama: no_verification).
- Flow belum punya langkah untuk OTP kedua ("Enter your code to sign up") yang muncul bila server minta
  konfirmasi ulang setelah birthday. Alurnya: baca kode 6 digit dari email baru → isi 6 kotak (maxLength=1)
  → Confirm. Sesudah itu halaman birthday muncul LAGI dengan default 21/12/2026 (Confirm disabled):
  pilih December / 15 / 1995 lalu Confirm, baru lanjut ke `/access/verification`.

## Gerbang berurutan (gejala per tahap)
| Gejala | Artinya | Tindakan |
|---|---|---|
| `HASIL_AUTO no_verification` + screenshot halaman "Enter your code to sign up" | OTP kedua tidak terbaca/terisi | perbaiki pembacaan email + isi kode2 |
| `HASIL_AUTO no_verification` + modal "You can't create a new account right now." | batas akun per-IP | berhenti, tunggu cooldown; proxy residential baru peluang lain |
| halaman minta nomor HP, "We couldn't send a code. Try again." | IP datacenter lolos batas tapi kena gerbang SMS | ganti ke proxy residential/ISP, atau pakai nomor HP pemilik |
| `HASIL_AUTO no_page` | Chrome gagal tunnel (proxy mati / socks5 mentah) | pakai HTTP-CONNECT proxy, bukan `socks5://` mentah |

## Bug yang sudah diperbaiki di skill ini
- Indentasi `email = ctx["email"]` di tengah fungsi (penyebab IndentationError).
- Dry-run lama tetap menekan submit; sekarang berhenti sebelum submit.
- Password kini disimpan lewat `pool.save_creds()` mode 600 (redeem membutuhkannya).
