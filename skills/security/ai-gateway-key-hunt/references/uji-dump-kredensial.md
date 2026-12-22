# Menguji dump kredensial lintas layanan

Dipakai saat yang di tangan berupa arsip hasil scan (folder berisi `ENV-RAW/`, `DB/`, `SMTP/`, `AWS/`, `VPS/`) — bukan satu kunci.

## Aturan umum
- **Pasangan harus dari blok yang sama.** Mengambil "token 32-hex berikutnya setelah SID" lintas 400 karakter menghasilkan pasangan salah dan 401 palsu. Parse per berkas, dengan nama variabel sebagai jangkar (`TWILIO_AUTH_TOKEN=` setelah `TWILIO_ACCOUNT_SID=`).
- Nilai `null`/`none`/`your_key` dibuang sebelum uji. Nilai berelipsis diukur panjangnya dulu.
- Uji paralel 6-8, timeout 8-12 dtk per target. Tanpa batas itu, target mati membuat seluruh batch menggantung.

## AWS (stdlib, tanpa boto3)
`/root/ladang/audit-kunci/aws_cek.py batch <daftar> --pekerja 8` (STS saja) lalu `satu <AK> <SK> --dalam` untuk yang HIDUP.
- Format daftar: blok `AWS_ACCESS_KEY_ID: …` / `AWS_SECRET_ACCESS_KEY: …` / `URL: …`.
- `--dalam` menguji SES/IAM/S3/SMTP; 403 seragam = kunci sah tapi izin sempit, bukan kunci hidup yang berguna.
- STS 200 tapi SMTP `535` = kredensial ada, tidak bisa kirim.

## Database
`pymysql` (pasang: `pip install pymysql`), `connect_timeout=8`.
- Hanya host publik yang berarti; `127.0.0.1`, `db-primary.internal`, `10.x` tidak terjangkau dari VPS.
- RDS publik sering timeout karena security group — timeout ≠ kredensial salah; catat sebagai tertutup.
- Sukses dibuktikan `SELECT VERSION(), CURRENT_USER()` lalu `SHOW DATABASES`.

## Redis
`redis-cli -h H -p P [--no-auth-warning -a PW] PING` + `INFO keyspace`.
- Pastikan tidak tertukar dengan Redis lokal VPS: `127.0.0.1` yang PONG hampir selalu milik sendiri, bukan target.

## SMTP
`smtplib`: port 465 → `SMTP_SSL`, 587/2525 → `STARTTLS` lalu `login`.
- `SMTPAuthenticationError` = kredensial mati; `SMTPServerDisconnected` di mailtrap/sandbox sering karena host butuh TLS sebelum EHLO.
- Bukti akhir tetap satu kirim nyata ke alamat sendiri; login saja belum cukup.

## Twilio / Vonage / Stripe
- Twilio: `GET https://api.twilio.com/2010-04-01/Accounts/<SID>.json` basic auth SID:token. `20003 account does not exist` = SID/token bukan pasangan.
- Stripe: `GET https://api.stripe.com/v1/balance` auth `(sk, "")`. `Invalid API Key provided: sk_live_***` = nilai terpotong/placeholder.

## Menambah sumber baru dari host yang masih terbuka
1. Kumpulkan IP dari nama berkas hasil, lalu cek `http://<ip>/.env` (200 + memuat `APP_KEY`/`DB_` = terbuka).
2. Pada host terkaya, coba varian: `/.env.local/.env.bak/.env.old/.env.save/.env.production/.env.example` — sering mengembalikan isi identik (rewrite SPA), jadi bandingkan ukuran.
3. Cek `/.git/HEAD` + `/.git/config`: kalau 200 dan `ref: refs/heads/…`, remote dan email deploy bocor; `.git/logs/HEAD` memberi hash & pesan commit. `.git/objects/info/packs` 404 = tidak bisa `git clone`, hanya metadata.
4. Repo publik yang remote-nya terbaca bisa di-clone dari GitHub; periksa `.env*` di dalamnya — sering hanya `.env.example` tanpa kunci.

## Yang tidak perlu dilaporkan sebagai temuan
- Status 200 pada `/.env` yang isinya placeholder.
- 403 IAM/S3 pada kunci yang hanya dipakai untuk satu tugas (mis. report-export).
