# Provenance — hx-mk-dir-discovery

Mode: M4 TEMPLATE (prosedur diekstrak dari dokumentasi publik, ditulis ulang; bukan salinan).
Lisensi skill: private (tulisan sendiri).

## Sumber (URL verbatim, tanpa normalisasi)

| # | URL verbatim | Snapshot | sha256 | Retrieved | Metode | Lisensi |
|---|---|---|---|---|---|---|
| 1 | https://raw.githubusercontent.com/punkpeye/awesome-mcp-servers/main/README.md | sources/awesome-mcp.md | eb1446f9946d1b94cc1dc80594f754a81f123de43c3e1cd000d45e7914fc0474 | 2026-12-21T05:18:54Z | HTTP 200 | NO-LICENSE |
| 2 | https://raw.githubusercontent.com/e2b-dev/awesome-ai-agents/main/README.md | sources/awesome-ai-agents.md | e41b2bd4276448c2d275ab6f711bac319ea175288e2dd47dd68aa8b964117877 | 2026-12-21T05:18:54Z | HTTP 200 | NO-LICENSE |
| 3 | https://registry.modelcontextprotocol.io/ | sources/mcp-registry.html | 5f07af33e0ec85ca8a8c6fdbf919349cde47d09636cade04ed6e99f76e86bff6 | 2026-12-21T05:12:46Z | HTTP 200 | NO-LICENSE |
| 4 | https://x402scan.com/ | sources/x402scan.html | 22b5e2de4fa5391a600fbd200d10766bd544f6bd175857b5a5b949735b9f3519 | 2026-12-21T05:12:44Z | HTTP 200 | NO-LICENSE |

## Apa yang diubah dan mengapa
- Daftar awesome hanya memberi URL; skrip menambah filter domain noise, skor sinyal, dan dedup.
- Prosedur 'raw list → domain → skor → dedup' disusun sendiri.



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
