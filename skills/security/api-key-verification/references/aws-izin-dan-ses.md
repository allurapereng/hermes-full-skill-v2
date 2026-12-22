# AWS — memetakan IZIN sebuah kunci (dan menguji jalur kirim SES)

Dipakai setelah satu kunci lolos uji hidup (`sts:GetCallerIdentity` 200). Tujuannya menjawab "kunci ini bisa apa",
bukan "kunci ini mati". Semua langkah di bawah boleh dilakukan pada akun yang bukan milik kita (read-only, plus satu
tembakan tulis kecil bila perlu).

## Aturan dasar
- **Balasan 403/554 membawa intelijen, jangan dipotong.** Badan galat AWS menyebut persis
  `not authorized to perform '<action>' on resource '<arn>'`. Potong 120 karakter dan satu-satunya informasi berguna
  hilang: 554 SES di baris pertama hanya berbunyi "Access denied" tanpa action. Cetak badan penuh (≤400 char).
- **Satu percobaan tidak membuktikan apa pun.** Izin bisa terikat ke resource (identitas/region/prefiks). Uji minimal
  5 region × 5 nilai untuk parameter yang terikat resource, lalu laporkan pola yang muncul — bukan satu baris.
- **Login ≠ izin.** Autentikasi (SMTP AUTH, tanda tangan sah) hanya membuktikan kunci benar dan user IAM ada.
  Operasi yang sebenarnya (kirim, tulis, baca) bisa tetap 403 semua. Laporkan keduanya terpisah.

## SES: turunkan sandi SMTP, lalu peta izin kirim
Sandi SMTP SES bukan kredensial terpisah — ia diturunkan dari secret key:
`HMAC(\"AWS4\"+secret, \"11111111\") → region → \"ses\" → \"aws4_request\" → \"SendRawEmail\"`, tambah byte `0x04`,
base64 (varian lama: HMAC(secret, \"SendRawEmail\") + byte `0x02`).

- **Terikat region**: sandi untuk satu region ditolak region lain, jadi turunkan per region dan coba v4 dulu.
- Login: `email-smtp.<region>.amazonaws.com:587`, EHLO → STARTTLS → EHLO → AUTH PLAIN.
- Login berhasil + kirim 554 `not authorized to perform 'ses:SendRawEmail'` = kunci tanpa izin kirim, bukan sandi salah.
- `ses:GetSendQuota` / `GetSendStatistics` / `ListIdentities` / API `SendEmail` juga 403 pada kunci jenis ini — jadi
  **kuota tidak bisa dibaca dari server**. Bila operator menanyakan limit, sebut angka **default** (sandbox 200/24 jam,
  1 pesan/detik, 50 penerima/pesan) dan tandai `[likely]`, bukan hasil ukur.
- Kirim nyata hanya berguna kalau ada izin kirim; pengirim harus identitas SES yang terverifikasi. Galat
  "Email address not verified" = izin ada, pengirim salah → tebak domain dari nama bucket/user, jangan dari nama akun.

## IAM: tangga naik hak
Urutan, berhenti pada kegagalan pertama (kegagalan di tengah itu normal):
`iam:CreateUser` → `iam:CreateLoginProfile` (sandi console, `PasswordResetRequired=false`) → `iam:AttachUserPolicy`
(`arn:aws:iam::aws:policy/AdministratorAccess`) → `iam:CreateAccessKey`.
Sandi console yang dibuat: 4 kelas karakter + 16 acak, simpan 0600 di `/root/.secrets/`, URL login
`https://<akun>.signin.aws.amazon.com/console`. `CreateUser` 403 = kunci tidak punya hak IAM sama sekali → jangan
lanjut ke langkah berikutnya, laporkan sebagai temuan izin.

## Membuktikan kunci tulis-saja pada S3
- `PUT` objek 24–32 byte (tanpa isi sensitif) ke bucket yang sudah terbukti ada dengan nama penetral seperti
  `hermes-check.txt`; `200` = `s3:PutObject` ada. Sesudah itu `DELETE` bertanda tangan; lalu `curl` anonim tanpa
  auth pada objek itu.
- **`DELETE` membalas 204 bahkan untuk objek yang tidak ada** (S3 idempoten) — 204 bukan bukti objeknya pernah ada
  maupun bahwa kita boleh menghapus. Bukti hapus = 204 bertanda tangan, bukan kode 204 sendirian.
- **Anonim 403 ≠ kunci tidak boleh baca.** Bucket privat membalas 403 tanpa auth; yang menentukan `s3:GetObject`
  kunci adalah GET **bertanda tangan**. Kunci bisa lolos PUT + DELETE sementara GET tetap 403 = profil
  "storage tulis-saja"; itu kesimpulan yang dilaporkan, bukan kegagalan uji.
- Payload hash harus sama antara canonical request dan header `x-amz-content-sha256`: menandatangani body kosong lalu
  mengirim 24 byte = `SignatureDoesNotMatch`. Hitung sha256 dari data yang benar-benar dikirim.

## S3 saat `ListAllMyBuckets` 403
Kunci sempit sering terikat ke satu bucket. Jangan tutup kasus di 403:
- **Tambang nama bucket dari sumber dump.** `.env` yang membocorkan kunci biasanya juga memuat `AWS_BUCKET`, `S3_BUCKET`,
  `AWS_STORAGE_BUCKET_NAME`. Nama dari dump diuji lebih dulu; menebak dari nama user/akun jauh lebih mahal.
- `ListObjectsV2` (`?list-type=2&max-keys=5`) bertanda tangan: `NoSuchBucket` = nama salah, `403` = nama benar tanpa izin,
  `200` = boleh enumerasi.
- `301 PermanentRedirect` + `x-amz-bucket-region` = BUKAN gagal: bucket ada di region lain. Pindahkan host penandatanganan
  ke region itu, ulangi, laporkan region aslinya.
- Bukti baca = `HEAD` bertanda tangan pada satu objek yang sudah terlihat (`200` + `content-length`). Cukup HEAD;
  unduh isi hanya bila operator minta.

## Batch `.env`: satu berkas, tiga lapis uji
Berkas hasil pemindai `.env` berisi blok `URL` / `METHOD` / `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` /
`AWS_DEFAULT_REGION` (+ `AWS_BUCKET`), dengan kunci yang sama diulang di 9–10 path. Urutan yang menghemat:

1. **Parse per blok lalu dedup `(access, secret)`.** Angka yang dilaporkan adalah jumlah PASANGAN unik, bukan jumlah baris
   (130+ baris bisa jadi 22 pasangan). Blok duplikat tidak menambah informasi apa pun.
2. **Region:** `AWS_DEFAULT_REGION`/`AWS_REGION`; kosong atau ngawur (mis. `AWS-UNKNOWN-REGION--`, `ru-1`) → pakai
   `us-east-1` untuk uji, supaya kegagalan datang dari kunci dan bukan dari region.
   `MAIL_HOST: email-smtp.<region>.amazonaws.com` juga sumber region yang sah.
3. **STS per pasangan** → `HIDUP` / `MATI` / `SECRET-BEDA`. Yang HIDUP diulang 3× sebelum dilaporkan; satu balasan bisa
   transien (jaringan), tiga yang sama bukan.
4. **Hanya yang HIDUP masuk lapis kedua:** `GetSendQuota`/`GetSendStatistics`/`ListIdentities`, AUTH SMTP (+ kirim bila
   diminta), `iam:CreateUser`, `s3:ListAllMyBuckets` lalu `ListObjectsV2` pada `AWS_BUCKET` dari dump.
5. **Keluaran:** `hasil.jsonl` (tanpa nilai secret, sha8 saja) · `HASIL.md` (tabel) · `hidup.txt` 0600 (nilai penuh,
   hanya yang hidup).

Pitfall khusus batch:
- **Secret harus diambil dari daftar masukan, bukan dari record hasil.** Record hasil sengaja tidak menyimpan secret; menyusun
  `hidup.txt` dengan `h['sk']` (field yang tidak ada di record) melempar `KeyError` dan berkas keluar **0 byte padahal
  ringkasan bilang 1 hidup** — gejala paling menipu karena tabel laporannya tetap benar. Pakai map `{access: secret}`
  dari daftar asal.
- **`SignatureDoesNotMatch` bisa berarti pasangan SMTP**, bukan secret salah: uji AUTH `email-smtp.<region>` dengan pasangan
  itu sebelum menyebut mati.
- **Pola jebakan yang layak dibuang sebelum menembak AWS:** nilai bergaya contoh dokumentasi resmi (mengandung `EXAMPLE`),
  frasa/lirik jebakan, placeholder ber-deret huruf sama, dan access key yang bukan 20 karakter berprefiks `AKIA`/`ASIA`.
- **`# using instance role` bukan kredensial** — nilai berupa komentar = tidak ada kunci; jangan dihitung sebagai mati.
- **Laju 4 pekerja**; lebih banyak dan STS membalas `Throttling` yang terbaca sebagai `GAGAL` palsu.

## Bentuk laporan: matriks per kunci, bukan prosa
Satu baris per kunci, kolom tetap, isi angka atau `403`/`554` — pembaca harus bisa membandingkan tanpa membaca kalimat:

| key sha8 | akun | login SMTP | kirim | kuota | CreateUser | ListBuckets | baca objek |
|---|---|---|---|---|---|---|---|
| … | … | OK | 554 | 403 | 403 | 403 | – |

Tutup dengan **apa yang membuka kunci itu** (`ses:SendRawEmail`, `ses:GetSendQuota`, `iam:CreateUser` +
`CreateLoginProfile` + `AttachUserPolicy`) — satu-satunya bagian yang bisa ditindaklanjuti.

## Kalimat laporan (supaya tidak menyesatkan)
- "SMTP login berhasil di 5/5 region, kirim ditolak 25/25 (5 region × 5 pengirim)" — bukan "SMTP hidup".
- "Batas kirim tidak terukur karena `ses:GetSendQuota` 403" + angka default berlabel `[likely]`.
- Sebutkan apa yang MEMANG bisa (mis. `PutObject` 200, `DeleteObject` 204) dan objek uji yang sudah dibersihkan —
  kunci sempit tetap bernilai dan harus terlihat sebagai fakta, bukan sebagai kegagalan.
