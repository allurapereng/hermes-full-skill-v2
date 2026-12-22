# Provenance — hx-mk-liveness

Mode: M4 TEMPLATE (prosedur diekstrak dari dokumentasi publik, ditulis ulang; bukan salinan).
Lisensi skill: private (tulisan sendiri).

## Sumber (URL verbatim, tanpa normalisasi)

| # | URL verbatim | Snapshot | sha256 | Retrieved | Metode | Lisensi |
|---|---|---|---|---|---|---|
| 1 | https://www.x402.org/ | sources/x402-spec.html | 9e34fc4cba154a961eafb715b719387bd26add48d4146684f4e2ab3c2e948f8a | 2026-12-21T05:12:42Z | HTTP 200 | NO-LICENSE |
| 2 | https://raw.githubusercontent.com/punkpeye/awesome-mcp-servers/main/README.md | sources/awesome-mcp.md | eb1446f9946d1b94cc1dc80594f754a81f123de43c3e1cd000d45e7914fc0474 | 2026-12-21T05:18:54Z | HTTP 200 | NO-LICENSE |

## Apa yang diubah dan mengapa
- Dua sumber hanya untuk kandidat dan definisi; logika soft-404 ditulis sendiri dari perilaku HTTP.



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
