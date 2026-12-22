---
name: hx-mk-ledger
description: "Use when recording revenue and reconciling FX."
version: 1.0.0
author: Hermes Agent
license: private
tags: [ledger, revenue, reconciliation, fx, idr]
triggers: [catat pendapatan, rekonsiliasi payout, konversi mata uang, ledger USDC IDR]
dependencies: []
metadata:
  hermes:
    tags: [ledger, revenue, fx]
    related_skills: [hx-mk-x402, hx-mk-report]
---

# HX-MK-LEDGER

## When to use
- Ada pembayaran masuk (USDC/USD) dan perlu dicatat bersih setelah fee platform.
- Perlu rekonsiliasi angka ledger dengan statement payout (Stripe/Wise/PayPal).
- Perlu konversi ke IDR untuk laporan laba.

## Bukan untuk
- Akuntansi pajak resmi atau pembukuan badan usaha.
- Menyimpan kunci wallet atau menandatangani transaksi.
- Menebak kurs; kurs wajib dari API/statement bertanggal.

## SUMBER
- https://docs.apify.com/platform/actors/publishing/monetize/pay-per-event (contoh split 0.8)
- https://toku.agency/skill.md (split 85/15)
- https://open.er-api.com/v6/latest/USD (kurs per hari)
- https://wise.com/help/ (biaya konversi)

## PROSEDUR
1. Transaksi masuk sebagai JSONL: `{ts, domain, job_id, gross_usd, fee_pct, currency, payout_ref}`.
2. `python3 scripts/ledger.py --in tx.jsonl --out ledger.csv --fx https://open.er-api.com/v6/latest/USD --target IDR`
3. Hitung `net = gross * (1 - fee_pct/100)`; konversi `net_idr = net * kurs`; tulis CSV dengan kolom tetap.
4. Rekonsiliasi: jumlah `net` per `payout_ref` dibanding `paid_usd` di statement; selisih > 1% → `MISMATCH` dan baris ditandai.
5. Jalankan `--ringkas`: total gross, fee, net USD, net IDR, per domain, per bulan.
6. Simpan kurs yang dipakai (`fx_rate`, `fx_date`) di header CSV; jangan hardcode.

## GERBANG
| Gate | Kriteria |
|---|---|
| G7 | `--in`, `--out`, `--fx`, `--target` eksplisit |
| G8 | Python 3.10+; tanpa dependensi eksternal |
| G9 | Target contoh: 3 transaksi nyata dari sumber (split 85%, 80%, fee 0) |
| G10 | Bukti: CSV + total + kurs bertanggal |
| G11 | Tanpa kunci |
| G12 | 1 GET kurs per run, cache harian |
| G19 | Kolom kosong ditulis `0`/`unknown`, bukan dihapus |
| G20 | Total dihitung ulang dari CSV dan dibandingkan |
| G21 | Pasif, 1 req/hari |
| G22 | Kurs bergerak; selisih kecil bukan error |
| G23 | Tanpa kunci berbayar |
| G24 | Lanjut ke hx-mk-report untuk tabel corong |

## OUTPUT
`ledger.csv` + ringkasan teks.
