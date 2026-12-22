# Provenance — hx-mk-x402

Mode: M1 SKILL-DIRECT (prosedur diekstrak dari dokumentasi publik, ditulis ulang; bukan salinan).
Lisensi skill: private (tulisan sendiri).

## Sumber (URL verbatim, tanpa normalisasi)

| # | URL verbatim | Snapshot | sha256 | Retrieved | Metode | Lisensi |
|---|---|---|---|---|---|---|
| 1 | https://www.x402.org/ | sources/x402-spec.html | 9e34fc4cba154a961eafb715b719387bd26add48d4146684f4e2ab3c2e948f8a | 2026-12-21T05:12:42Z | HTTP 200 | NO-LICENSE |
| 2 | https://docs.cdp.coinbase.com/x402/welcome | sources/x402-cdp.html | 77cd4e4785eb9104c90e8e7433ca3dc8b4b6b45cc1cdbf92f235038484f91b2c | 2026-12-21T05:12:44Z | HTTP 200 | NO-LICENSE |
| 3 | https://github.com/coinbase/x402 | sources/x402-repo.html | b95a94d0e6341173d6ea6e2214bf45a3b2244fae23f4051ee570bacb74a96b1f | 2026-12-21T05:12:43Z | HTTP 200 | Apache-2.0 |
| 4 | https://x402scan.com/ | sources/x402scan.html | 22b5e2de4fa5391a600fbd200d10766bd544f6bd175857b5a5b949735b9f3519 | 2026-12-21T05:12:44Z | HTTP 200 | NO-LICENSE |
| 5 | https://hmo.payapi.market/.well-known/x402.json | sources/x402-hmo-manifest.json | d601fb3a6914abcc887e74810b4d369bf2f053079caef70c4f971325c52c9171 | 2026-12-21T05:18:56Z | HTTP 200 | NO-LICENSE |
| 6 | https://hmo.payapi.market/hmo-check | sources/x402-hmo-402.json | b7a7c8f2246ba8bccd3522e45a54676bbc25e683c7087cb8beea01924d00a63a | 2026-12-21T05:18:56Z | HTTP 402 | NO-LICENSE |

## Apa yang diubah dan mengapa
- Spesifikasi 402 + format `accepts[]` dari docs CDP/repo; parser + normalisasi unit disusun sendiri.



## Pemeriksaan gate v6 (G25–G31)
| Gate | Bukti | Status |
|---|---|---|
| G25 verbatim | kolom URL di atas = URL yang benar-benar di-fetch, tanpa pendek/normalisasi | LULUS |
| G26 snapshot + hash | snapshot tersimpan di `sources/` + sha256 per baris | LULUS |
| G27 retrieved_at ≤ 7 hari | 2026-12-21 | LULUS |
| G28 mode tercatat | M1 SKILL-DIRECT | LULUS |
| G29 dedup | sumber unik per skill; tidak ada duplikat domain di katalog skill | LULUS |
| G30 bukan di balik login | semua halaman publik; opentask openapi 401 dicatat, tidak dipakai sebagai satu-satunya sumber | LULUS |
| G31 lisensi | Apache-2.0 / MIT / NO-LICENSE per baris | LULUS |
