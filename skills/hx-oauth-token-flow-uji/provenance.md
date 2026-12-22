# Provenance

- Spesifikasi (rfc-editor.org, teks resmi):
  - RFC 6749 — The OAuth 2.0 Authorization Framework, §4.4 `client_credentials`, §5.1 respons token:
    `sources/rfc/rfc6749.txt`, sha256 16 `f204fc8661d6c92d`, 163498 byte.
  - RFC 7515 — JSON Web Signature (JWS), struktur tiga bagian & `alg`:
    `sources/rfc/rfc7515.txt`, sha256 16 `ecbf84674118e625`, 131110 byte.
  - RFC 7517 — JSON Web Key (JWK), `kty:"oct"` dan parameter `k`:
    `sources/rfc/rfc7517.txt`, sha256 16 `681c19b92a850687`, 93906 byte.
- Advisory kelas bug: `GHSA-c7hr-j4mj-j2w6` / CVE-2015-9235 — verifikasi JWT dilewati karena `alg`
  dari penyerang dipercaya (dipakai `jsonwebtoken` < 9, di sini dipin 8.5.1). Rujukan silang:
  `https://github.com/advisories/GHSA-c7hr-j4mj-j2w6`.
- Lisensi: MIT (teks RFC: IETF Trust BSD-style; kode lab ditulis sendiri).
- Diubah dan mengapa: RFC hanya mendefinisikan format; ia tidak memberi urutan uji atau lab. Skill ini
  menambah lab Express yang menanam pola verifier lemah nyata (alg dari header), TTL 5 detik supaya
  kedaluwarsa bisa dibuktikan dalam satu menit, JWKS `oct` yang memuat `secret123` agar jalur kunci
  bocor terpisah dari jalur `alg:none`, serta tiga kontrol negatif. Semua keluaran ditempel apa adanya
  di `verification.md`; tidak ada angka yang ditulis tangan.
- Cakupan: hanya `client_credentials` + verifikasi bearer. `authorization_code`/PKCE, refresh token,
  `kid` traversal, dan RS256→HS256 confusion di luar cakupan (yang terakhir ada di `hx-poc-jwt-bypass`).
- Lingkungan & batas: Docker lokal, tanpa rate limit eksternal; port 8885. Kunci di lab (`secret123`,
  `lab-secret`) bukan rahasia produksi, jadi tidak ada kunci privat/API key hardcoded.
