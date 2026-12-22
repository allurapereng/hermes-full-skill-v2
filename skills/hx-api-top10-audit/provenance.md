# Provenance

| Field | Nilai |
|---|---|
| Nama | `hx-api-top10-audit` |
| Mode | M4 TEMPLATE (ekstraksi prosedur dari sumber; dieksekusi ulang penuh di lab) |
| retrieved_at | 2026-12-19T22:42:28Z |
| Lisensi skill | CC-BY-4.0 |
| Uji tembak | 5/5 pemicu · 0/3 mirip |

## Sumber (URL verbatim, tanpa normalisasi)

1. `https://owasp.org/API-Security/` — daftar resmi 10 kategori + deskripsi tiap kategori.
   Snapshot: `references/evidence/owasp.org_API-Security_.html`, sha256
   `f1855dac4ed40fe6531aa04bc0ab3beed3cbbc79200a715bfaccc0afbc54522a`, 31 172 B, HTTP 200.
   Lisensi: CC BY 4.0 (footer halaman) — turunan wajib atribusi.
2. `https://graphql.security` — pembanding kelas API (GraphQL) untuk memisahkan yang masuk skill ini dan
   yang diserahkan ke `hx-graphql-introspection`.
   Snapshot: `references/evidence/graphql.security.html`, sha256
   `be049636c06745a0175e4aac3009b0ee267f2f251e915d8fbe29afdbe423cad6`, 5 265 B, HTTP 200.
   Lisensi: **NO-LICENSE** (SPA statis, teks "Loading...", tanpa berkas lisensi di root).
3. `https://portswigger.net/web-security/api-testing` — urutan uji per kategori dan pola bukti.
   Snapshot: `references/evidence/portswigger.net_web-security_api-testing.html`, sha256
   `53c6b59ae7f51efb8e9bc80069328a4a78c5dc9e4183bfab1e3e407d72d06521`, 86 595 B, HTTP 200.
   Lisensi: **NO-LICENSE** (materi Web Security Academy, hak cipta PortSwigger; ditulis ulang, bukan disalin).

Semua sumber publik, **tidak di balik login** (G30 lulus). Tidak ada kunci API/pribadi.

## Yang diubah

- Kerangka 10 kategori OWASP ditulis ulang jadi **urutan eksekusi** (pemetaan → otorisasi objek → properti →
  konsumsi → flow → misconfig) dengan perintah `curl` konkret; OWASP menyusun per kategori, bukan per putaran.
- Ditambahkan gerbang bukti dan kontrol negatif per kategori; sumber hanya menyebut "how to test".
- Ditambahkan matriks kegagalan + serah-terima ke skill `hx-poc-*`; tidak ada di sumber.
- Angka lab (26 user, 5 item, `UnauthorizedError`, 7 474 B) berasal dari eksekusi sendiri, bukan dari sumber.
- Bagian GraphQL sengaja diringkas jadi rujukan karena sudah punya skill sendiri (dedup L4/L5, G29).

## Dedup

- L4 (kelas): `hx-poc-idor-bola` = satu kelas sedalam mungkin; skill ini kerangka audit, hanya menyentuh BOLA
  sebagai langkah 3 dan menyerahkan pendalaman.
- L5 (domain): `hx-peta-permukaan-api` = pemetaan tanpa uji, jadi langkah 0 skill ini; `hx-graphql-introspection`
  = GraphQL; `hx-ssrf-poc` = SSRF. Tidak ada deskripsi kembar (`benturan.py` tanpa pasangan >0.86).
