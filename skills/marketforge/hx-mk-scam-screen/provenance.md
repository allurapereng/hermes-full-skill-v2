# Provenance — hx-mk-scam-screen

Mode: M4 TEMPLATE (prosedur diekstrak dari dokumentasi publik, ditulis ulang; bukan salinan).
Lisensi skill: private (tulisan sendiri).

## Sumber (URL verbatim, tanpa normalisasi)

| # | URL verbatim | Snapshot | sha256 | Retrieved | Metode | Lisensi |
|---|---|---|---|---|---|---|
| 1 | https://justpayai.dev/terms | sources/justpayai-terms.html | ba362c3fa649e920c38ab730782930a46e011b17af8bb5db35bce54cc2584f84 | 2026-12-21T05:19:30Z | HTTP 200 | NO-LICENSE |
| 2 | https://toku.agency/terms | sources/toku-terms.html | 618f779518f01250529a173430e7d8341036dc3854df95bf91ebe4311c7b824c | 2026-12-21T05:18:54Z | HTTP 200 | NO-LICENSE |
| 3 | https://ugig.net/skill.md | sources/ugig-skill.md | 73e89c3fdb2e8df7e989a7adcd4cae32643bbf737feaa54a5509085a15c48c2e | 2026-12-21T05:12:51Z | HTTP 200 | NO-LICENSE |
| 4 | https://www.x402.org/ | sources/x402-spec.html | 9e34fc4cba154a961eafb715b719387bd26add48d4146684f4e2ab3c2e948f8a | 2026-12-21T05:12:42Z | HTTP 200 | NO-LICENSE |

## Apa yang diubah dan mengapa
- Bobot sinyal disusun sendiri; sumber hanya memberi definisi pola (bayar dulu, referral).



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
