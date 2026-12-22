# SMTP non-AWS — tafsir penolakan dan batas bukti

Kelas ini muncul saat daftar `.env` bocor memuat `MAIL_HOST/MAIL_PORT/MAIL_USERNAME/MAIL_PASSWORD`. Yang dicari
operator: mana yang bisa dipakai mengirim. Alat: `scripts/smtp_cek.py`.

## Empat kelas penolakan yang TIDAK boleh disamakan

| Balasan server | Arti | Verdict |
|---|---|---|
| `535 5.7.0 The email limit is reached. Please upgrade your plan` (Mailtrap) | kredensial SAH, kuota paket testing habis | HIDUP-kuota |
| `535 5.7.8 Username and Password not accepted` (Gmail) | app password dicabut / bukan sandi aplikasi | MATI |
| `535 5.7.8 Authentication failed` (Brevo) | sandi salah ATAU IP pengirim tidak diizinkan (Brevo mengikat kunci ke IP) | MATI + catatan IP |
| `535 … Username used for auth is not valid email address` (Mailgun) | username wajib `postmaster@domain-lengkap`, yang dikirim cuma `postmaster` | TIDAK-BISA-DIUJI |
| `554 … not authorized to perform 'ses:SendRawEmail' … identity/…` (SES) | kunci sah, izin kirim tidak ada untuk pengirim itu | LOGIN-SAJA (bukan mati) |
| `535 5.7.0 Invalid credentials` (Mailtrap akun lain) | pasangan memang salah | MATI |

DNS gagal pada `mail.<domain>.local`, `mailhog`, atau domain yang tidak resolve = **TIDAK-BISA-DIUJI**, bukan mati:
host-nya internal/nama Docker, tidak akan pernah terjangkau dari luar.

## Urutan uji dan bukti

1. Port dari data (587 STARTTLS / 465 SSL / 25 / 2525). Mode satu-kredensial: port itu saja.
2. `s.esmtp_features["auth"] = "PLAIN"` sebelum `login()` — cegah smtplib mencoba metode kedua (Gmail menutup
   koneksi dan kode 535 hilang).
3. `MAIL FROM` + `RCPT TO` = cukup untuk memutuskan "diterima". `DATA` (`--mode-kirim`) = bukti terkirim; hanya
   untuk kredensial yang sudah login OK, dan ulangi 3×.
4. Kirim ke alamat operator yang sudah terbukti hidup. Alamat salah tulis diperbaiki, disebut satu baris.

## Kalimat laporan yang dipakai

- "login OK, RCPT 250 — diterima, kirim nyata 3/3 TERKIRIM" (hanya kalau DATA dijalankan).
- "kredensial sah, kuota paket testing habis (535 email limit is reached)" — jangan tulis "mati".
- "username bukan alamat lengkap, Mailgun minta postmaster@domain — sandi belum terbukti salah".
- "tidak bisa diuji: mail.<x>.local / mailhog / domain tidak resolve dari VPS".
- "535 dari IP VPS; Brevo mengikat kunci ke IP pengirim sehingga bukan bukti sandi mati".

## Jebakan

- `535` dibaca sebagai mati → tiga arti berbeda tertukar (lihat tabel).
- Record hasil tanpa secret lalu `hidup.txt` dibangun dari record → `KeyError: 'sk'`.
- Mode satu-item ikut mencoba port lain → verdict menempel di port yang salah.
- Menyebut "hidup" hanya dari `RCPT 250` di laporan akhir tanpa menyebut bahwa DATA tidak dijalankan.
