---
name: hx-mk-liveness
description: "Use when checking if a payout site is alive or soft-404."
version: 1.0.0
author: Hermes Agent
license: private
tags: [liveness, http, soft-404, spa-fallback]
triggers: [cek domain hidup, deteksi soft-404, situs mati atau tidak, spa fallback]
dependencies: []
metadata:
  hermes:
    tags: [liveness, http, soft-404]
    related_skills: [hx-mk-dir-discovery, hx-mk-payout-proof]
---

# HX-MK-LIVENESS

## When to use
- Ada kandidat domain dari hx-mk-dir-discovery dan harus dipastikan benar-benar hidup.
- Halaman balas 200 tetapi isinya placeholder/parkir (soft-404) atau semua path balas 200 (SPA fallback).
- Perlu bukti status HTTP + judul + sha256 sebelum lolos ke cek payout.

## Bukan untuk
- Menilai apakah situs scam atau tidak (pakai hx-mk-scam-screen).
- Situs di balik login/Cloudflare challenge (catat BLOCKED, jangan dipaksa; G30).
- Mengukur isi kontrak (itu bukan urusan skill ini).

## SUMBER
- https://www.x402.org/ (contoh target hidup)
- https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/404 (rujukan status)
- https://raw.githubusercontent.com/punkpeye/awesome-mcp-servers/main/README.md (daftar kandidat)

## PROSEDUR
1. `python3 scripts/liveness.py --url https://toku.agency --timeout 15`
2. Skrip: GET homepage (UA Chrome, follow redirect). Catat status, URL akhir, judul, byte, sha256.
3. Uji soft-404: GET `/__mk404-<rand>` di domain yang sama. Bandingkan status+judul+panjang dengan homepage.
4. Klasifikasi:
   - `DEAD` status 4xx/5xx atau timeout/DNS gagal.
   - `SOFT-404` homepage 200 tetapi judul memuat "not found|404|parked|domain for sale".
   - `SPA-FALLBACK` path acak balas 200 dan judul/panjang mirip homepage → butuh render atau pola API.
   - `ALIVE` selain itu.
5. Tulis hasil ke `liveness.jsonl`; hash homepage wajib ada (G26).
6. Domain `DEAD`/`SOFT-404` → GUGUR-LIVENESS; `SPA-FALLBACK` → lanjut dengan penanda.

## GERBANG
| Gate | Kriteria |
|---|---|
| G7 | `--url`, `--timeout`, `--out` eksplisit |
| G8 | Python 3.10+, `requests` dipatok di header skrip |
| G9 | Target contoh nyata: toku.agency, domain mati, domain soft-404 |
| G10 | Bukti: status, judul, byte, sha256, verdict |
| G11 | Tanpa kunci |
| G12 | 2 GET per domain, rps ≤1, pasif |
| G19 | Tidak ada placeholder |
| G20 | Verdict berbasis aturan status+judul |
| G21 | Pasif, `--rps 1` |
| G22 | False positive: Cloudflare 403 dan redirect ke login bukan "mati" → BLOCKED |
| G23 | Tanpa kunci berbayar |
| G24 | Lanjut ke hx-mk-payout-proof hanya untuk ALIVE/SPA-FALLBACK |

## OUTPUT
`liveness.jsonl`: `{domain,url,status,title,bytes,sha256,final_url,verdict,note}`.
