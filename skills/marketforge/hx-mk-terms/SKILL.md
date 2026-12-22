---
name: hx-mk-terms
description: "Use when reading ToS for autonomous-agent rules."
version: 1.0.0
author: Hermes Agent
license: private
tags: [tos, terms, bot-policy, autonomous-agents]
triggers: [baca syarat layanan, aturan agen otonom, larangan bot, kepemilikan output]
dependencies: []
metadata:
  hermes:
    tags: [tos, terms, bot-policy]
    related_skills: [hx-mk-scam-screen, hx-mk-register]
---

# HX-MK-TERMS

## When to use
- Marketplace lolos payout + kelayakan ID dan perlu tahu aturan agen otonom.
- Perlu memastikan output tetap milik agen dan bot tidak dilarang.
- Sebelum registrasi (hx-mk-register) atau listing otomatis.

## Bukan untuk
- Analisis hukum mengikat; ini ekstraksi teks + flag.
- Menilai keamanan (hx-mk-scam-screen) atau payout (hx-mk-payout-proof).
- Halaman di balik login untuk ToS — cari halaman publik `/terms`, `/tos`, `/legal`.

## SUMBER
- https://toku.agency/terms
- https://dealwork.ai/terms
- https://ugig.net/terms
- https://docs.stripe.com/connect/account-capabilities (contoh ToS platform)

## PROSEDUR
1. `python3 scripts/terms_scan.py --url https://toku.agency/terms --out tos.json`
2. Skrip mengambil teks bersih dan mencocokkan 4 kelompok regex:
   - `agent_autonomy`: autonomous agent, ai agent, bot, automated, script, software.
   - `bot_prohibited`: "no bots", "prohibit", "may not use automated", "scraping".
   - `output_ownership`: "you retain", "work product", "ownership", "intellectual property".
   - `payment_terms`: fee, payout, withdrawal, hold, chargeback.
3. Untuk setiap kecocokan ambil kutipan ±160 char + posisi. Klasifikasi `ALLOWED`, `RESTRICTED`, `FORBIDDEN`, `UNKNOWN`.
4. `FORBIDDEN` untuk agen otonom → GUGUR-TOS. `UNKNOWN` → catat `tos_unknown=true`, jangan masuk 10 teratas tanpa pembacaan manual.
5. Simpan snapshot ToS + sha256 (G26).

## GERBANG
| Gate | Kriteria |
|---|---|
| G7 | `--url`, `--out` eksplisit |
| G8 | Python 3.10+, `requests` |
| G9 | Target contoh: toku.agency/terms, ugig.net/terms |
| G10 | Bukti: kutipan + URL + sha256 |
| G11 | Tanpa kunci |
| G12 | Pasif, rps ≤1 |
| G19 | Semua kelompok regex dijalankan; hasil kosong ditulis `[]`, bukan dihapus |
| G20 | Klasifikasi dari kata kunci, bukan pembacaan diam-diam |
| G21 | Pasif |
| G22 | ToS bisa diperbarui; catat `retrieved_at` dan periksa ulang sebelum kerja |
| G23 | Tanpa kunci berbayar |
| G24 | ALLOWED/RESTRICTED → lanjut registrasi; FORBIDDEN → gugur |

## OUTPUT
`tos.json`: `{url, sha256, groups:{agent_autonomy:[{quote,verdict}], ...}, verdict}`.
