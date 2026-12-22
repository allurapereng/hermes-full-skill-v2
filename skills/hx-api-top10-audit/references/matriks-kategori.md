# Matriks kategori — format, alasan sah, dan serah-terima

Matriks adalah **keluaran utama** skill ini. Tanpa matriks, temuan BOLA cuma satu bug; dengan matriks,
pembaca tahu ke mana sisa anggaran uji harus pergi. Isi 10 baris, jangan kurang.

## Format

| # | Kategori | Status | Uji | Bukti / alasan | Lanjutan |
|---|---|---|---|---|---|
| API1 | BOLA | terbukti | `GET /rest/basket/1` token customer | `ev.txt` E1: 200, owner UserId 1 vs bid 26 | laporan |
| API2 | Auth | sebagian | dekode JWT, tidak ada refresh/OTP | tanpa OTP di lab | `hx-poc-jwt-bypass` |
| API3 | Mass assignment | terbukti | `POST /api/Users` + `role:admin` | E2: 201 role=admin, kontrol customer | laporan |
| ... | ... | ... | ... | ... | ... |

Status hanya tiga: **terbukti**, **bersih**, **gagal-diuji**. "Bersih" wajib menyebut uji negatifnya
(mis. "20 request, `Retry-After` muncul di #12, `429` sejak #8") — bukan "kelihatannya aman".

## Alasan gagal-diuji yang sah

Alasan harus **teknis dan dapat diperiksa ulang**, bukan "waktu habis":

- **Tidak ada permukaan**: "spec `swagger.json` balas HTML, `/api/v1` & `/api/v2` sama-sama 500 → tak ada
  dua versi untuk dibandingkan" (API9).
- **Tidak ada parameter URL**: "`GET /api/Products?url=...` + listener `:8899` → 0 koneksi masuk; produk
  memakai aset statis, bukan fetch server" (API7).
- **Tidak ada integrasi keluar**: "tak ada webhook/import/feed di spec; semua data dibaca dari DB lokal"
  (API10).
- **Butuh material di luar lab**: "OTP/refresh token tidak ada di akun seed; perlu target ber-2FA" (API2).
- **Butuh dua deployment**: "versi lama vs baru harus hidup bersamaan untuk membuktikan drift" (API9).

Alasan **tidak sah**: "terlalu lama", "kurang alat", "sudah diwakili skill lain" tanpa satu perintah pun.

## Contoh terisi (hasil sesi lab 2026-12-19, Juice Shop v20.5.0)

| # | Kategori | Status | Uji | Bukti / alasan | Lanjutan |
|---|---|---|---|---|---|
| API1 | BOLA | terbukti | `GET /rest/basket/1` token customer bid=26 | E1: 200, `UserId`=1, 3 produk; kontrol bid sendiri=26 | `hx-poc-idor-bola` |
| API2 | Autentikasi | gagal-diuji | dekode klaim JWT, coba login tanpa MFA | lab hanya JWT `HS256`, tanpa OTP/refresh; klaim role tak dibandingkan server | `hx-poc-jwt-bypass` |
| API3 | Mass assignment | terbukti | `POST /api/Users` + `"role":"admin"` | E2: 201 `role=admin`, `defaultAdmin.png`; kontrol tanpa field = `customer` | laporan |
| API4 | Konsumsi | terbukti (lemah) | 20 login salah beruntun | E4: 20×401, `hdr_ratelimit_hits=0` — tanpa limiter, lab tanpa WAF | ulang di target nyata |
| API5 | BFLA | terbukti | customer `PUT /api/Products/1 {"price":0.01}` | E3: 200, baca anonim tetap 0.01 (seed 1.99) | laporan |
| API6 | Business flow | terbukti | checkout basket 0 item | E5: 200 + `orderConfirmation`, produk=0 | laporan |
| API7 | SSRF | gagal-diuji | `?url=http://127.0.0.1:8899` + listener | 0 koneksi masuk; produk pakai aset statis, tak ada fetch server | `hx-ssrf-poc` di lab lain |
| API8 | Misconfig | terbukti | preflight `Origin` asing + JSON rusak | `Access-Control-Allow-Origin: *`; 500 bocorkan `SyntaxError` + path build | laporan |
| API9 | Inventaris | gagal-diuji | `/api-docs/`, `/api/v1`, `/api/v2` | spec hanya HTML (swagger.json balas HTML); v1/v2 dua-duanya 500 → tak ada dua versi | butuh dua deployment |
| API10 | Konsumsi tak aman | gagal-diuji | telusuri spec untuk webhook/import/feed | tak ada integrasi keluar; semua data dari DB lokal | — |

Ringkas: 5 terbukti · 4 gagal-diuji beralasan · 1 sebagian. Di atas ambang "audit memadai" (≤6 gagal).

## Serah-terima ke skill PoC

| Kategori terbukti | Skill pendalaman |
|---|---|
| API1 BOLA objek | `hx-poc-idor-bola` (dua identitas, baca + tulis) |
| API2 JWT/klaim | `hx-poc-jwt-bypass`, `hx-oauth-token-flow-uji` |
| API3 properti | perluas ke `PUT`/`PATCH` per-field, cek `deluxeToken` |
| API5 BFLA | bandingkan matriks peran: anon/customer/admin per endpoint |
| API7 SSRF | `hx-ssrf-poc` (listener + pivot metadata) |
| API8 misconfig | `hx-bucket-exposure` bila ada storage, `hx-peta-parameter-debug` |

## Aturan penilaian

- Prioritas laporan: API1 > API3 > API5 > API6 > API8 > sisanya. Dampak ke data/pemilik mengalahkan kosmetik.
- Satu kategori cukup satu bukti terkuat; bukti tambahan masuk lampiran, bukan menambah klaim.
- Kategori "terbukti" tanpa kontrol negatif diturunkan jadi "indikasi" dan tidak boleh masuk laporan.
- Bila >6 kategori gagal-diuji, audit dinyatakan **tidak memadai** — ganti lab/target, jangan tutup sebagai bersih.
