# AWS — uji sah/mati dengan SigV4 + STS, lalu ukur izin (read-only)

AWS tidak punya endpoint "/v1/models". Bukti hidup satu-satunya: `sts:GetCallerIdentity` yang ditandatangani
SigV4. Balasan 200 memuat `Account` + `Arn` — itulah identitas pemilik kunci dan sekaligus bukti tanda tangan benar.

## 1. Bentuk sah (lokal, 0 permintaan)
- Access key: **tepat 20 karakter**, berprefiks `AKIA` (user jangka panjang) atau `ASIA` (kredensial sementara; sesi
  bawa `X-Amz-Security-Token` — tanpa token itu selalu `InvalidClientTokenId`, jadi ASIA tanpa token = TERHALANG,
  bukan MATI).
- Secret key: **tepat 40 karakter** `[A-Za-z0-9/+=]`.
- Tanda daftar hasil generator (bukan kunci nyata): panjang menyimpang (21 access / 45 secret), prefiks karangan
  (`ADMP…`), atau secret bergaya label (`GOALHP-CANARY-…`). Contoh-canary tetap diuji (murah), tapi jangan dilaporkan
  sebagai kunci produksi.

## 2. Dedup dulu
Pasangan `(access, secret)` yang sama muncul berkali-kali di daftar tempelan. Dedup sebelum menembak: daftar 33 baris
bisa jadi hanya 17 pasangan, dan penghematannya linear.

## 3. Region
`sts.<region>.amazonaws.com` bekerja untuk region mana pun; string region karangan (`AWS-UNKNOWN-REGION--`) → pakai
`us-east-1`. Kalau region asli ditolak (mis. region dimatikan akun), ulangi sekali di `us-east-1` sebelum menyimpulkan.

## 4. Tafsir balasan STS
| status/kode | arti |
|---|---|
| 200 + `<Account>` | VALID — catat akun, ARN, dan sha8 kunci |
| `InvalidClientTokenId` | MATI (kunci tidak dikenal) |
| `SignatureDoesNotMatch` | MATI (kunci dikenal, secret salah) |
| `ExpiredToken` / `TokenRefreshRequired` | MATI (kredensial sementara kedaluwarsa) |
| 403 `AccessDenied` polos | **TERHALANG, bukan MATI** — identitas diterima, izin kurang |
| 5xx / timeout | GALAT-JARINGAN |

## 5. Sesudah VALID: ukur izin (read-only, aman)
Batasan STS `GetCallerIdentity` = berlaku untuk kunci mati maupun hidup, ia tidak butuh izin apa pun. Jadi VALID
belum berarti berguna. Probe berurutan, semuanya baca saja:
`iam:GetUser` → `iam:ListUsers` → `s3:ListAllMyBuckets` → `s3:ListBucket`/`GetObject` pada tebakan nama bucket.
403 `AccessDenied` pada masing-masing = izin sempit; itu informasi, bukan kegagalan alat.

## 6. Pitfalls tanda tangan S3 (yang tidak muncul di STS)
- **Header `x-amz-content-sha256` WAJIB** ada DAN ikut ditandatangani; tanpa itu S3 membalas 400
  `Missing required header for this request`. Isi dengan sha256 dari body kosong (sha256 string kosong) untuk GET.
- **Query string ikut ditandatangani.** `?list-type=2&max-keys=5` di URL tetapi tidak dimasukkan ke canonical request
  = `SignatureDoesNotMatch` yang menyesatkan (terlihat seperti kunci salah).
- **301 PermanentRedirect = region salah, bukan bucket hilang.** Baca header `x-amz-bucket-region` lalu ulangi ke
  region itu. `NoSuchBucket` (404) baru berarti namanya tidak ada.
- Virtual-host style `bucket.s3.<region>.amazonaws.com`; path-style pada host region lain memicu tanda tangan beda.

## 7. Jejak laporan
Per baris: sha8 access key, region, verdict, kode, akun/ARN, ms. Nilai penuh tidak masuk laporan. `kunci-valid.txt`
(0600) hanya sha8 + akun.
