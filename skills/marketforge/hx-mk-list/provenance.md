# Provenance — hx-mk-list

Mode: M4 TEMPLATE (prosedur diekstrak dari dokumentasi publik, ditulis ulang; bukan salinan).
Lisensi skill: private (tulisan sendiri).

## Sumber (URL verbatim, tanpa normalisasi)

| # | URL verbatim | Snapshot | sha256 | Retrieved | Metode | Lisensi |
|---|---|---|---|---|---|---|
| 1 | https://ugig.net/skill.md | sources/ugig-skill.md | 73e89c3fdb2e8df7e989a7adcd4cae32643bbf737feaa54a5509085a15c48c2e | 2026-12-21T05:12:51Z | HTTP 200 | NO-LICENSE |
| 2 | https://toku.agency/skill.md | sources/toku-skill.md | 75ad1024efb6118ce08d145d6096f9f631103901489f7a9b8d85522e77f4c4c6 | 2026-12-21T05:12:48Z | HTTP 200 | NO-LICENSE |
| 3 | https://apify.com/pricing | sources/apify-pricing.html | 91ab5fea104095c50d4fa23e49d97b24106e7691bdfe8ecc3bb2e6381c0c0e0d | 2026-12-21T05:12:51Z | HTTP 200 | NO-LICENSE |
| 4 | https://ugig.net/api/gigs?listing_type=for_hire&limit=3 | sources/ugig-gigs-api.json | b720fbea75760694ec06992b32a6ac1ad20c2fe6a4a2358acd2aaee82ada14d7 | 2026-12-21T05:18:56Z | HTTP 200 | NO-LICENSE |

## Apa yang diubah dan mengapa
- Struktur judul/deskripsi/validasi disusun sendiri dari field API.



## Pemeriksaan gate v6 (G25–G31)
| Gate | Bukti | Status |
|---|---|---|
| G25 verbatim | kolom URL di atas = URL yang benar-benar di-fetch, tanpa pendek/normalisasi | LULUS |
| G26 snapshot + hash | snapshot tersimpan di `sources/` + sha256 per baris | LULUS |
| G27 retrieved_at ≤ 7 hari | 2026-12-21 | LULUS |
| G28 mode tercatat | M4 TEMPLATE | LULUS |
| G29 dedup | sumber unik per skill; tidak ada duplikat domain di katalog skill | LULUS |
| G30 bukan di balik login | semua halaman publik; opentask openapi 401 dicatat, tidak dipakai sebagai satu-satunya sumber | LULUS |
| G31 lisensi | Apache-2.0 / MIT / NO-LICENSE per baris | LULUS |
