# Vendor AWS (SigV4 + STS) — langkah ringkas

## Vendor AWS (SigV4 + STS) — langkah ringkas
AWS tidak punya `/v1/models`. Uji hidup = `sts:GetCallerIdentity` bertanda tangan SigV4: 200 + `<Account>`/`<Arn>`
= VALID; `InvalidClientTokenId`/`SignatureDoesNotMatch` = MATI; 403 `AccessDenied` polos = **TERHALANG, bukan mati**
(identitas diterima, izin kurang). STS sendiri tidak butuh izin, jadi VALID belum berarti berguna: sesudahnya probe
izin read-only `iam:GetUser` → `iam:ListUsers` → `s3:ListAllMyBuckets` → ListBucket/GetObject pada tebakan bucket,
403 per butir = izin sempit (informasi), 301 + `x-amz-bucket-region` = bucket ada di region lain. Jalankan
`scripts/aws_check.py` lalu `scripts/aws_probe.py`. Detail SigV4/S3 dan jebakan tanda tangannya: `references/aws-sigv4-sts.md`.

### Kalau operator minta lebih dari "hidup/mati": uji kirim, bikin user, ukur izin
- **Terapkan penandatangan dulu pada satu kunci yang SUDAH terbukti.** Kalau kode SigV4 salah, kunci sah pun dibalas
  `SignatureDoesNotMatch` dan seluruh daftar terbaca MATI. Sanity: tanda tangani dengan secret yang sengaja dirusak satu
  karakter — jawaban yang benar `SignatureDoesNotMatch`, bukan `InvalidClientTokenId`. Dapat `InvalidClientTokenId` di situ
  = penandatangannya rusak, bukan kuncinya. Ulangi sanity ini setiap kali menyentuh kode tanda tangan.
- **Login ≠ izin.** SMTP AUTH berhasil hanya membuktikan kunci sah; kirim tetap bisa 554 `not authorized to perform 
  'ses:SendRawEmail'`. Laporkan dua-duanya terpisah, jangan menyebut "SMTP hidup" dari login saja.
- **Izin diuji PER ACTION, bukan per layanan.** Setelah SMTP ditolak, coba juga jalur API `ses:SendEmail` (`Action=SendEmail`
  ke `email.<region>.amazonaws.com`) dan pembaca kuota `ses:GetSendQuota`/`GetSendStatistics`/`ListIdentities`: izin bisa
  diberikan ke satu action saja, jadi menutup kasus dari penolakan pertama = menyimpulkan tanpa uji. Semua ditolak → tulisan
  yang sah adalah "tidak ada hak kirim sama sekali, kuota tak terukur".
- **Baca badan galat PENUH** (≤400 char). AWS menyebut action + ARN resource di dalamnya; potong 120 char dan intelijennya hilang.
- **Peta, jangan satu tembakan.** Izin bisa terikat resource: uji 5 region × 5 pengirim untuk SES, lalu laporkan polanya (25/25 ditolak).
- **Kunci tulis-saja dibuktikan, bukan diasumsikan:** `PUT` objek 24–32 byte lalu `DELETE` bertanda tangan. `DELETE` membalas
  204 bahkan bila objek tidak ada, dan anonim 403 bukan berarti kunci tak boleh baca (`s3:GetObject` diuji bertanda tangan).
- **Sebelum menyimpulkan MATI, buktikan penandatangannya dulu.** Uji AK karangan ber-bentuk sah: jawaban yang benar
  `InvalidClientTokenId`. Bila AK asli memberi galat yang SAMA, ulangi dengan implementasi KEDUA yang jalurnya berbeda
  (query-string SigV4 vs POST-body) — dua implementasi + satu kontrol yang sepakat baru membuat verdict "mati" sah;
  satu implementasi saja bisa berarti penandatangan rusak, bukan kunci mati. Bonus: bila STS sudah sepakat mati,
  SES/kuota/IAM tidak perlu diuji sama sekali.
- **Kunci non-AWS bisa lolos gerbang bentuk.** `AKIA` + 16 hex acak (VK Cloud/Yandex) atau 64 hex + UUID (DigitalOcean
  Spaces) panjangnya pas 20/40 tetapi STS menjawab `InvalidClientTokenId`. Region bergaya `ru-1` atau secret ber-UUID di
  baris yang sama adalah tanda vendor lain: laporkan "bukan AWS", jangan "mati".
- **Host yang masih menyajikan `.env` ≠ kunci hidup.** Banyak baris daftar berasal dari host yang file-nya masih terbuka
  sementara kuncinya sudah dicabut. Laporkan sebagai dua fakta terpisah (host masih leak, kunci MATI).
- **Tangga IAM berhenti di kegagalan pertama:** `CreateUser` → `CreateLoginProfile` → `AttachUserPolicy` → `CreateAccessKey`;
  `CreateUser` 403 = tidak ada hak IAM sama sekali, jangan lanjut.
- **Kuota yang tak terbaca dilaporkan sebagai default berlabel `[likely]`** (sandbox SES 200/24 jam, 1/dtk), bukan hasil ukur.
  Alat: `scripts/aws_ses_smtp.py`, tafsir lengkap: `references/aws-izin-dan-ses.md`.

### Jebakan tanda tangan yang MENYESATKAN (AWS)
- **IAM bersifat global dan WAJIB ditandatangani dengan `us-east-1`**, walau kunci berada di region lain. Menandatangani
  `iam.amazonaws.com` dengan region kunci (mis. `ap-southeast-1`) dibalas `403 SignatureDoesNotMatch` — terbaca seperti
  secret salah padahal secret benar. Ambang benarnya: `CreateUser` membalas `AccessDenied`, bukan `SignatureDoesNotMatch`.
- **`SignatureDoesNotMatch` pada pasangan `AKIA…` belum berarti mati.** `.env` gaya Laravel menyimpan kredensial SMTP SES
  di `MAIL_USERNAME`/`MAIL_PASSWORD`: key ID-nya dikenal AWS tetapi "secret" itu sandi SMTP, bukan secret IAM. Beri verdict
  `SECRET-BEDA`, lalu coba AUTH SMTP dengan pasangan itu sebelum menyimpulkan mati. Login OK + 554 `SendRawEmail` = kredensial
  SES hidup tanpa izin kirim, dan badan galat 554 menyebut **akun + nama user IAM** (intel yang tidak didapat dari STS).
- **Region bisa dipanen dari `MAIL_HOST: email-smtp.<region>.amazonaws.com`** saat blok `.env` tidak memuat region AWS.
- Alat satu-perintah yang menggabung keempat lapis (STS + SES + IAM + S3, mode `--dalam`/`--kirim`):
  `python3 /root/ladang/audit-kunci/aws_cek.py batch <daftar> --dalam --keluar hasil` (paket: `/root/AWS-CEKER.zip`,
  panduan `README-AWS-CEKER.md`).

