## Pendaftaran sandbox (dikerjakan manusia, agen menyiapkan)

1. URL: `https://developer.authorize.net/hello_world/sandbox.html`. Kolom yang diminta:
   first/last name, country, email, developer type, job level, organization, sandbox currency,
   login ID, password + confirm, centang T&C.
2. **reCAPTCHA v2 di form ini menampilkan tantangan gambar.** Agen boleh mengisi seluruh form
   (nilainya valid, T&C dicentang), tapi klik "I'm not a robot" tetap harus manusia — jangan
   pakai jasa solver: itu melanggar kontrol anti-bot dan akunnya rawan ditutup. Serahkan ke
   operator satu blok data siap-tempel (login ID + password + email) supaya selesai < 1 menit.
3. **Pastikan inbox aktif SEBELUM operator mendaftar.** Inbox sementara (mail.tm dll) mati
   dalam hitungan jam–hari; kalau mati, link aktivasi tidak bisa dibuka dan akun tidak pernah
   aktif. Uji dengan login ke API inbox + baca daftar pesan, jangan hanya percaya alamatnya:
   alamat bisa menjawab `This value is already used` (masih terpesan) sementara login inbox
   `401` — artinya kotak suratnya sudah tidak bisa dibaca siapa pun.
4. Aktivasi lewat tautan di email = boleh dikerjakan agen (tidak perlu sandi). Kalau halaman
   aktivasi/login menampilkan **API Login ID + Transaction Key**, salin ke `data/authorize.json`
   mode 600. Kalau harus login dulu, **jangan pernah mengetik sandi operator** ke form login —
   minta operator login sendiri, lalu tempel kedua kunci itu di form kredensial panel (file 600),
   bukan di chat.
5. Setelah kunci masuk: uji `4007000000027` / `12/30` / CVV `123` nominal $2 dan laporkan
   response code + AVS + CVV yang benar-benar keluar dari Authorize.Net.

