# Provenance

- Sumber advisory (osv.dev API, POST `/v1/query` paket npm `jsonwebtoken`):
  - `GHSA-c7hr-j4mj-j2w6` / CVE-2015-9235 — "Verification Bypass in jsonwebtoken": `alg` dispesifikasikan
    penyerang diterima tanpa validasi tipe. Data: `sources/osv-dev/GHSA-c7hr-j4mj-j2w6.json` (sha256 16: `cc1230ecc595b605`).
  - `GHSA-qwph-4952-7xr6` / CVE-2022-23540 (CVSS 3.1 7.4) — default algoritma tidak aman di `jwt.verify()`,
    fixed 9.0.0. Ikut dalam dump pencarian: `sources/osv-dev/jsonwebtoken.json` (sha256 16: `fcb0445a0babee1a`, 4 entri).
  - Pembanding ekosistem `jose`: GHSA-hhhv-q57g-882q (CVE-2024-28176), GHSA-58f5-hfqc-jgch (CVE-2021-29443).
- Lisensi: MIT (advisory GitHub Security Advisory; jsonwebtoken MIT).
- Diubah dan mengapa: advisory hanya menyebut kelas bug tanpa perintah. Versi skill ini menambah lab Node
  yang meniru pola rentan nyata (`alg` dari header, `decode()` tanpa verifikasi) plus jalur kunci lemah
  (kamus + `hmac` Python karena hashcat/john tidak tersedia), kriteria bukti `200` + flag admin, serta
  jebakan terukur: jsonwebtoken 9.0.3 tetap menolak `none` pada `verify(t,secret)` polos, dan `alg` bersifat
  case-sensitive (`None` → 401).
- Batasan: hanya kelas `none` + HS256 lemah; `kid`/JWKS/RS→HS confusion di luar cakupan.
