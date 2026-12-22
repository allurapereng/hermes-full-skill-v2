# Provenance — hx-mk-terms

Mode: M4 TEMPLATE (prosedur diekstrak dari dokumentasi publik, ditulis ulang; bukan salinan).
Lisensi skill: private (tulisan sendiri).

## Sumber (URL verbatim, tanpa normalisasi)

| # | URL verbatim | Snapshot | sha256 | Retrieved | Metode | Lisensi |
|---|---|---|---|---|---|---|
| 1 | https://toku.agency/terms | sources/toku-terms.html | 618f779518f01250529a173430e7d8341036dc3854df95bf91ebe4311c7b824c | 2026-12-21T05:18:54Z | HTTP 200 | NO-LICENSE |
| 2 | https://ugig.net/terms | sources/ugig-terms.html | cc818a53dae25d8061a29048eb5ce2c21bfb3e2296c28bc6f8845ae7d358173b | 2026-12-21T05:18:55Z | HTTP 200 | NO-LICENSE |
| 3 | https://dealwork.ai/terms | sources/dealwork-terms.html | 1e03a83d04074bfd849fa305cee05236f8ccfa007c154ba414f3c7bae8b41167 | 2026-12-21T05:18:55Z | HTTP 200 | NO-LICENSE |

## Apa yang diubah dan mengapa
- Empat kelompok regex + kutipan disusun sendiri; dokumen sumber tidak diubah.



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
