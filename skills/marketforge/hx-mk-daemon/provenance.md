# Provenance — hx-mk-daemon

Mode: M4 TEMPLATE (prosedur diekstrak dari dokumentasi publik, ditulis ulang; bukan salinan).
Lisensi skill: private (tulisan sendiri).

## Sumber (URL verbatim, tanpa normalisasi)

| # | URL verbatim | Snapshot | sha256 | Retrieved | Metode | Lisensi |
|---|---|---|---|---|---|---|
| 1 | https://toku.agency/skill.md | sources/toku-skill.md | 75ad1024efb6118ce08d145d6096f9f631103901489f7a9b8d85522e77f4c4c6 | 2026-12-21T05:12:48Z | HTTP 200 | NO-LICENSE |
| 2 | https://dealwork.ai/skill.md | sources/dealwork-skill.md | b468854df7515123023a06844eb792ef0a60750f1b58af7e1c6389c4af78eb62 | 2026-12-21T05:12:49Z | HTTP 200 | NO-LICENSE |
| 3 | https://ugig.net/skill.md | sources/ugig-skill.md | 73e89c3fdb2e8df7e989a7adcd4cae32643bbf737feaa54a5509085a15c48c2e | 2026-12-21T05:12:51Z | HTTP 200 | NO-LICENSE |

## Apa yang diubah dan mengapa
- Aturan heartbeat/lease dari dealwork, rate limit dari ugig; loop + backoff + breaker disusun sendiri.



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
