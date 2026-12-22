# SMTP non-AWS (Mailgun / Brevo / Mailtrap / Gmail / server sendiri)

## SMTP non-AWS (Mailgun / Brevo / Mailtrap / Gmail / server sendiri)

`.env` bocor sering memuat `MAIL_HOST/MAIL_PORT/MAIL_USERNAME/MAIL_PASSWORD`. Alat: `scripts/smtp_cek.py`
(`batch <daftar>` atau `satu <host> <port> <user> <sandi>`), verdict tabel + `references/smtp-kredensial-non-aws.md`.

1. **Port dari berkas, bukan tebakan.** Uji port yang tertulis (587 STARTTLS, 465 SSL, 25, 2525) — mode satu
   kredensial HANYA port itu. Mode batch boleh jatuh ke port lain, tetapi yang dilaporkan wajib percobaan
   representatif (prioritas: OK > DITOLAK > GAGAL > KONEK-GAGAL > TIMEOUT); melaporkan "port terakhir yang dicoba"
   membuat hasil terbaca di port yang salah.
2. **Satu metode AUTH saja**: set `s.esmtp_features["auth"] = "PLAIN"` sebelum `login()`. smtplib default mencoba
   PLAIN lalu LOGIN; Gmail menutup koneksi pada percobaan kedua sehingga `535 BadCredentials` asli tertutup jadi
   `SMTPServerDisconnected` dan satu-satunya kredensial yang menolak dengan jelas terbaca "koneksi putus".
3. **Tangga bukti**: konek → AUTH → `MAIL FROM`+`RCPT TO` (murah) → `--mode-kirim` (DATA, benar-benar terkirim).
   `RCPT 250` = **DITERIMA**, belum tentu sampai; sebut "terkirim" hanya bila DATA 250, dan ulangi 3× untuk kredensial
   yang jadi juara. Kirim ke alamat operator yang sudah terbukti; kalau dia salah tulis alamat, pakai yang benar dan
   sebut koreksinya satu baris (jangan kirim ke alamat rekaan).
4. **Empat kelas penolakan yang berbeda artinya** — lihat tabel di reference sebelum menulis verdict:
   `535 … email limit is reached` (Mailtrap) = kredensial SAH, kuota paket habis → **HIDUP-kuota**; `535 … Username
   used for auth is not valid email address` (Mailgun `postmaster` tanpa domain) = **TIDAK BISA DIUJI**; host tak
   resolve (`*.local`, `mailhog`, domain mati) = **TIDAK BISA DIUJI**; `535 Authentication failed` (Brevo, server
   sendiri) = MATI, dengan catatan Brevo mengikat kunci ke IP pengirim sehingga 535 dari IP VPS belum membuktikan
   sandi mati.
5. **Dedup** `(host, port, user, sandi)` dulu — satu pasangan muncul di 9–11 path dan tiap kiriman adalah jejak.
6. **Sandi SMTP ≠ secret IAM.** Pasangan `MAIL_USERNAME` yang berawalan `AKIA` + secret bukan 40 char adalah kunci
   SES; STS membalas `SignatureDoesNotMatch` (key dikenal) dan AUTH SMTP bisa tetap berhasil. Perlakukan sebagai
   `SECRET-BEDA` di jalur AWS, jangan MATI.

