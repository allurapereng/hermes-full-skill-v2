# Kelas web 2026 — detail, payload, dan alasan penolakan

Sumber yang diverifikasi langsung (bukan klaim model):
- RFC 9700 (OAuth 2.0 Security BCP): "authorization servers MUST utilize exact
  string matching" saat membandingkan redirect URI, kecuali port pada
  `localhost` untuk native app.
- AWS EC2 User Guide (IMDS): IMDSv2 memakai sesi — `PUT /latest/api/token`
  dengan header `X-aws-ec2-metadata-token-ttl-seconds`, lalu setiap request
  membawa `X-aws-ec2-metadata-token`.
- Data lapangan kami: 4 laporan berbasis absensi dibalas Informative ($0);
  rantai CORS+CSRF dappbay terbukti dengan aksi state-change (logout 201).

---

## 1. OAuth / OIDC

**Sinyal**
- `redirect_uri` dicocokkan dengan prefix, wildcard subdomain, atau `startsWith`.
- `state` opsional/statis; `nonce` tidak diperiksa pada flow OIDC.
- Endpoint token menerima `code` tanpa `code_verifier` (PKCE tidak wajib).
- Ada open redirect di domain yang terdaftar (jalur `/logout?next=`) → jalan
  memutar untuk mengirim `code` keluar.

**Uji minimum**
1. Daftarkan/ubah `redirect_uri` ke `https://<domain-terdaftar>.<penyerang>/cb`
   atau `https://<domain-terdaftar>@<penyerang>/cb`, amati apakah `code` dikirim.
2. Bila ketat: cari open redirect di domain terdaftar, lalu `redirect_uri`
   menunjuk ke path redirect itu dengan `next=` ke origin penyerang.
3. Tukar `code` di endpoint token (tanpa `code_verifier` bila PKCE opsional).
4. Bandingkan: token itu membuka `/me` milik korban (uji dengan akun B sendiri).

**Bukti diterima**: `code`/token benar-benar diterima di origin penyerang
(tangkapan HTTP), lalu dipakai membaca data korban.
**Ditolak**: hanya open redirect (tanpa code/token bocor); "seharusnya bisa
dimanfaatkan" tanpa PoC; butuh interaksi korban yang tidak dibuktikan.

---

## 2. JWT

**Sinyal**: header `alg` dikontrol klien; JWKS publik di `/.well-known/jwks.json`;
`aud`/`iss` tidak diperiksa; klaim (`role`, `sub`, `tenant`) dipakai tanpa
verifikasi ulang di server.

**Uji minimum**
1. Decode token, catat `alg`, `kid`, `aud`, `iss`, `exp`.
2. `alg:none` (dengan/tanpa signature kosong) → endpoint menerima?
3. RS256→HS256 confusion: ambil public key (PEM), pakai sebagai HMAC secret.
   `scripts/jwt_lab.py --confuse --pem pub.pem` melakukan ini lokal.
4. Replay lintas service: token A → API B (beda `aud`) → 200 + data.
5. `kid` traversal/`jku` menunjuk URL penyerang (bila `kid` dibaca sebagai path).

**Bukti diterima**: endpoint mengembalikan data/aksi atas nama subjek palsu.
**Ditolak**: perpustakaan sudah whitelist alg; hanya DoS/panjang token; token
palsu diterima tapi hanya di endpoint yang memang publik.

---

## 3. IDOR / BOLA

**Sinyal**: ID numerik/ULID/UUIDv1 di path atau body; endpoint mengembalikan
objek penuh (bukan hanya boolean); daftar tanpa scoping (`?user_id=`).

**Uji minimum**
1. Dua akun milik sendiri: A dan B, dua sesi terpisah.
2. Dengan token A, baca 10 objek milik B (ID berurutan/dari response daftar).
3. Ulangi 3× di waktu berbeda; simpan isi respons (sha256) sebagai bukti.
4. Uji juga **tulis** (PATCH/DELETE) — dampak lebih tinggi dan sering terlupa.

**Bukti diterima**: isi objek milik B (PII/finansial) terbaca atau berubah.
**Ditolak**: objek milik sendiri; data yang memang publik; hanya 1 objek tanpa
pola; enumerasi tanpa isi sensitif.

---

## 4. SSRF → metadata cloud

**Sinyal**: parameter `url=`, `webhook`, `import-by-URL`, render PDF/HTML,
konversi gambar, `?next=` di sisi server.

**Uji minimum (IMDSv2 lebih dulu, karena IMDSv1 sudah jarang)**
```bash
# 1. Minta token (IMDSv2)
curl -s -X PUT "http://169.254.169.254/latest/api/token" \
  -H 'X-aws-ec2-metadata-token-ttl-seconds: 21600'
# 2. Pakai token untuk membaca identitas
curl -s -H "X-aws-ec2-metadata-token: $TOKEN" \
  http://169.254.169.254/latest/meta-data/iam/security-credentials/
# 3. GCP (header wajib, tanpa header 403)
curl -s -H 'Metadata-Flavor: Google' \
  'http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token'
```
Uji lewat parameter target: `?url=http://169.254.169.254/...` (bukan dari VPS
kita). Bila respons tidak kembali, coba DNS rebinding atau protokol alternatif
(`gopher://`, `file://`) — tapi jangan klaim dampak tanpa isi yang terbaca.

**Bukti diterima**: kredensial/token/role name benar-benar kembali ke respons.
**Ditolak**: blind/timeout; hanya `/latest/meta-data/` (daftar direktori) tanpa
kredensial; IMDSv2 menolak dan tidak ada jalur lain.

**Batas etis**: jangan memakai kredensial yang terbaca. Cukup buktikan
keterbacaan (prefix + panjang + sha8), lalu laporkan.

---

## 5. Cache poisoning & web cache deception

**Sinyal poisoning**: header tak dikenal (`X-Forwarded-Host`, `X-Forwarded-Scheme`,
`X-Original-URL`, `X-Rewrite-URL`) muncul di body/redirect; `Age`/`X-Cache` ada.
**Sinyal deception**: path berakhiran `.css`/`.js`/`.jpg` mengembalikan halaman
terautentikasi; CDN meng-cache berdasarkan ekstensi.

**Uji minimum**
```bash
# poisoning: cachebuster unik supaya tidak merusak cache nyata
curl -si "https://TARGET/?cb=$RANDOM" -H 'X-Forwarded-Host: evil.example' | head -20
curl -si "https://TARGET/?cb=$RANDOM" | grep -i 'x-cache\|age'
# deception: halaman akun dengan ekstensi statis, lalu ambil tanpa cookie
curl -si "https://TARGET/akun/rahasia.css" -b cookies.txt | grep -i 'cache-control\|x-cache'
curl -si "https://TARGET/akun/rahasia.css" | grep -c 'email-korban'
```

**Bukti diterima**: respons beracun tersaji ke permintaan anonim lain (`HIT`),
atau data privat terbaca tanpa cookie.
**Ditolak**: hanya cache browser sendiri; `Vary: Cookie`/`Cache-Control: private`;
tidak ada `HIT`; butuh interaksi korban tanpa bukti cache bersama.

---

## 6. Request smuggling

**Sinyal**: CDN/proxy di depan origin berbeda vendor; respons aneh saat
`Transfer-Encoding` dan `Content-Length` dikirim bersama; HTTP/2 di depan
origin HTTP/1.1.

**Uji minimum (hati-hati: bisa merusak; hanya di program yang mengizinkan)**
- CL.TE: `Content-Length` lebih kecil dari body, body memuat `0\r\n\r\nGET /404 …`
- TE.CL: `Transfer-Encoding: chunked` dengan chunk pertama lebih besar.
- H2: pseudo-header `:path` dengan `\r\n`, atau `content-length` ganda.
- Deteksi: permintaan berikutnya (dari sesi sendiri) mendapat respons aneh,
  atau endpoint 404 yang di-smuggle muncul di respons kita.

**Bukti diterima**: request pengguna lain terpengaruh (prefix poisoning) atau
respons tertukar — dibuktikan dengan dua koneksi.
**Ditolak**: hanya timeout/desync teoretis; memicu error massal (dianggap DoS).

---

## 7. GraphQL

**Sinyal**: `/graphql` menerima POST JSON; introspection hidup; error
"Did you mean …" membocorkan field; batching array diterima.

**Uji minimum**
1. `{"query":"{__schema{types{name fields{name}}}}"}` — catat field sensitif.
2. Dengan token role rendah, query field itu langsung (nested) — authz per-field?
3. Alias batching: 50 alias `a1:login(...)` untuk menembus rate-limit.
4. Mutation yang mengubah state: uji dengan 1 objek milik sendiri sebagai kontrol.

**Bukti diterima**: field/objek terlarang terbaca, atau rate-limit login tembus
dengan bukti percobaan ke-N berhasil.
**Ditolak**: introspection saja; error message tanpa data; field publik.

---

## 8. Upload → eksekusi / baca balik

**Sinyal**: validasi hanya di klien; nama berkas dipakai apa adanya; direktori
unggah dapat diakses langsung; ada konversi (SVG/PDF/Office) di server.

**Uji minimum**
1. Baseline: path acak → 404. Lalu POST multipart; tuntut JSON + kata kunci.
2. Coba `shell.php.jpg`, `shell.pHp`, `shell.php%00.jpg`, `.htaccess`, SVG
   ber-`<script>`, dan polyglot gambar+PHP.
3. GET balik URL hasil (kalau ada) — apakah dieksekusi, atau disajikan
   `text/plain`/`attachment`?

**Bukti diterima**: dieksekusi (RCE), atau berkas lain terbaca balik (path
traversal pada nama berkas), atau stored XSS pada domain aplikasi.
**Ditolak**: disimpan di object storage non-eksekusi; disajikan sebagai
attachment; hanya "file tersimpan".

---

## Triager: lima alasan penolakan yang paling sering (gabungan 4 model + lapangan)

1. **Tidak ada dampak** — "bisa" tanpa bukti kehilangan.
2. **Self-only** — merugikan akun pelapor sendiri.
3. **Sudah publik / by design** — endpoint publik, spec publik, header memang begitu.
4. **Tidak dapat direproduksi** — hasil tidak stabil, tanpa kontrol negatif.
5. **Duplikat** — kelas sama sudah dilaporkan; sebelum menulis laporan kontrak/kode,
   cek dulu apakah kelasnya sudah pernah dilaporkan ke program itu.

Angka pengingat: di satu program, 288 submission → 4 valid → $550 total. Kelas
"absen" yang kami kirim 4× semuanya Informative. Bukti > cerita.
