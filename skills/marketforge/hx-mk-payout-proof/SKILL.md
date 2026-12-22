---
name: hx-mk-payout-proof
description: "Use when proving payout page, minimum, method, evidence."
version: 1.0.0
author: Hermes Agent
license: private
tags: [payout, minimum, evidence, stripe, crypto]
triggers: [cek halaman payout, minimum payout, metode pembayaran, bukti pembayaran]
dependencies: []
metadata:
  hermes:
    tags: [payout, evidence, fee]
    related_skills: [hx-mk-liveness, hx-mk-id-eligibility]
---

# HX-MK-PAYOUT-PROOF

## When to use
- Domain sudah ALIVE dan perlu bukti ada halaman payout yang menyebut minimum/metode/fee.
- Mau membandingkan beberapa marketplace berdasarkan syarat pembayaran.
- Perlu menyimpan halaman payout sebagai snapshot + sha256 untuk laporan.

## Bukan untuk
- Cek apakah negara Indonesia didukung (pakai hx-mk-id-eligibility).
- Menilai keamanan situs (pakai hx-mk-scam-screen).
- Situs tanpa halaman payout: itu GUGUR-PAYOUT, bukan temuan (aturan keras BRIEF).

## SUMBER
- https://ugig.net/docs/agent-payouts
- https://toku.agency/skill.md (bagian revenue split + Stripe)
- https://dealwork.ai/skill.md (bagian wallet/withdraw)
- https://docs.apify.com/platform/actors/publishing/monetize/pay-per-event

## PROSEDUR
1. `python3 scripts/payout_proof.py --domain ugig.net --out payout.json`
2. Skrip: ambil homepage, kumpulkan tautan yang cocok `payout|payment|withdraw|fee|pricing|earning|cash ?out`, lalu probe path umum (`/payouts`, `/fees`, `/pricing`, `/docs/agent-payouts`).
3. Untuk tiap halaman: snapshot HTML ke `evidence/` + sha256; ekstrak kalimat yang memuat angka + kata kunci (minimum, fee, %, payout, withdraw, method, Stripe, Wise, PayPal, USDC).
4. Isi kartu: `min_payout`, `methods[]`, `fee`, `evidence_url`, `sha256`, `strength` (explicit/docs/implied/none).
5. `strength=none` → GUGUR-PAYOUT. `strength=implied` boleh lanjut tetapi ditandai `payout_uncertain=true` dan tidak boleh jadi 10 teratas.

## GERBANG
| Gate | Kriteria |
|---|---|
| G7 | `--domain`, `--out` eksplisit |
| G8 | Python 3.10+, `requests` |
| G9 | Target contoh: ugig.net |
| G10 | Bukti: URL halaman + sha256 + kutipan kalimat |
| G11 | Tanpa kunci |
| G12 | GET publik, rps ≤1, maks 4 halaman/domain |
| G19 | Kolom wajib terisi atau `"unknown"`, bukan kosong |
| G20 | Angka minimum/fee diekstrak regex, bukan tebakan |
| G21 | Pasif, rps ≤1 |
| G22 | Halaman harga bisa beda per negara/akun → catat `region_sensitive` |
| G23 | Tanpa kunci berbayar |
| G24 | Lanjut ke hx-mk-id-eligibility dan hx-mk-terms |

## OUTPUT
`payout.json` + snapshot di `evidence/`.
