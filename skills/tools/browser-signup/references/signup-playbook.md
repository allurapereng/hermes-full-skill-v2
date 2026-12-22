# Playbook pendaftaran

## Fase 1 — temukan pintu masuk
- Cari teks: Sign up, Daftar, Create account, Get started, Try free, Register
- Hanya ada "Sign in"? Cari "Belum punya akun?" / "Create one"
- Prioritaskan email, bukan OAuth (kontrol penuh)
- Tombol OAuth di iframe: ref berawalan `f2:` dst.

## Fase 2 — isi form
- Email: `HERMES_SIGNUP_EMAIL` atau plus-tag `user+namasitus@domain`
- Nama: dari permintaan user, jangan mengarang
- Password: `genpass` 20 karakter, jangan pakai ulang
- Centang syarat & ketentuan bila REQUIRED
- Jangan isi nomor telepon bila opsional dan belum diminta user

## Fase 3 — kirim
- Satu klik submit, lalu `snapshot`
- Validasi gagal: baca ERRORS, perbaiki field `aria-invalid`, ulangi
- "Email sudah terdaftar": pindah ke login (`vault-get`), jangan buat akun kedua

## Fase 4 — verifikasi
- OTP: `otp --sender <domain pengirim> --pattern "\b(\d{6})\b"`, batas 120 dtk
- Tautan verifikasi: ambil dari email, `open` URL-nya, pastikan domain cocok
- Jangan pernah menempelkan OTP ke situs lain

## Fase 5 — selesai
- Konfirmasi halaman sukses (dashboard, "welcome", "verify your email")
- `vault-add`, lalu `open` halaman login untuk memastikan kredensial bekerja
- Laporkan: URL, email, status verifikasi, langkah manual yang tersisa

## Kalau kena blokir di tengah jalan
- `CHALLENGE …` muncul → `browse.py bypass`; masih diblokir → `bypass --auto` (proxy utama)
- Setelah bypass berhasil, snapshot ulang dan lanjut dari langkah terakhir yang gagal (ref lama basi)
