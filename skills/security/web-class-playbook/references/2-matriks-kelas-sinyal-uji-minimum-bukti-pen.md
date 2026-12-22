# 2. Matriks kelas: sinyal → uji minimum → bukti → penolakan

## 2. Matriks kelas: sinyal → uji minimum → bukti → penolakan

Detail payload, header, dan urutan langkah per kelas ada di
`references/classes-2026.md`. Ringkasnya:

| Kelas | Sinyal pengenal | Uji minimum yang sah | Bukti yang diterima | Sebab ditolak |
|---|---|---|---|---|
| OAuth redirect | `redirect_uri` divalidasi prefix/wildcard | daftarkan URI penyerang atau manfaatkan open redirect di path sah | `code`/token benar-benar sampai ke origin penyerang; tukar jadi sesi | "hanya open redirect" tanpa token bocor; butuh korban tanpa bukti |
| PKCE/state | `code_challenge` opsional, `state` tidak dicek | replay `code` tanpa `code_verifier`, atau login CSRF | sesi korban terikat ke akun penyerang / ATO | dianggap hardening tanpa skenario eksploitasi |
| JWT | `alg` dikontrol klien; JWKS publik | `alg:none`, lalu RS256→HS256 dengan public key sebagai secret | endpoint menerima token palsu dan mengembalikan data korban | library sudah whitelist alg; hanya DoS |
| Audience | token layanan A diterima layanan B | replay lintas service/beda `aud` | data beda trust boundary terbaca | kedua layanan satu trust boundary |
| IDOR/BOLA | ID sekuensial/UUID di path, objek dikembalikan di response | dua akun sendiri (A/B), akses objek B dengan token A, ulangi 10 ID | isi objek milik B, bukan hanya status 200 | objek milik sendiri; data publik; 1 objek tanpa pola |
| SSRF→cloud | parameter `url=`, webhook, import-by-URL, generator PDF | `169.254.169.254/latest/api/token` (PUT, IMDSv2) lalu `iam/security-credentials/`; GCP `metadata.google.internal` + header `Metadata-Flavor: Google` | kredensial/role/token yang benar-benar kembali | blind/timeout; hanya `/latest/meta-data/` tanpa isi; IMDSv2 menolak |
| Cache poisoning | header unkeyed tercermin (`X-Forwarded-Host`, `X-Original-URL`) | kirim header + cachebuster, lalu ambil URL sama tanpa header | `X-Cache: HIT` menyajikan isi beracun ke anonim | hanya cache browser sendiri; `Vary` sudah benar |
| Cache deception | path ber-ekstensi statis mengembalikan halaman terautentikasi | `/akun/rahasia.css` di akun sendiri, lalu fetch tanpa cookie | data privat tersaji dari cache publik | `Cache-Control: private`/`no-store` |
| Smuggling | CDN/proxy di depan origin | CL.TE dan TE.CL terpisah; HTTP/2 downgrade (`h2.CL`, `h2.TE`) | request pengguna lain terpengaruh / respons tertukar | hanya timeout, tanpa efek ke request lain; DoS massal |
| GraphQL | `/graphql` menerima POST JSON | introspection, lalu query field sensitif dengan role rendah; alias batching | data terlarang terbaca / rate-limit login tembus | introspection saja (informasional) |
| Upload | validasi MIME/ekstensi di klien | `shell.php.jpg`, ekstensi ganda, SVG ber-script, path dapat ditebak | dieksekusi, atau isi berkas lain terbaca balik | disajikan `text/plain`/`attachment`, di domain CDN terpisah |

