# Membaca snapshot

`e12 button "Sign up"` — klik e12
`e13 input:email REQUIRED` — isi e13 dengan email
`e14 input:password REQUIRED val=***` — isi password
`f2:e7 button "Continue with Google"` — tombol di iframe ke-2 (OAuth / Turnstile)

- `DISABLED` → tunggu atau isi field wajib dulu
- `CHECKED` → checkbox sudah aktif, jangan klik dua kali
- Ref basi setelah navigasi/rerender → selalu snapshot sebelum aksi berikutnya
- Ambigu (`e20 button ""`): `text --limit 500` untuk baca konteks sekitar
- Tetap ambigu: `shot`, lalu putuskan dari gambar
- `CHALLENGE terdeteksi` → `bypass` / `bypass --auto` (lihat captcha-and-antibot.md)
