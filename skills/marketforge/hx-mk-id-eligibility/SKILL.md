---
name: hx-mk-id-eligibility
description: "Use when checking Indonesia eligibility for payouts."
version: 1.0.0
author: Hermes Agent
license: private
tags: [indonesia, eligibility, stripe, wise, paypal, usdc]
triggers: [cek kelayakan indonesia, jalur payout ID, USDC ke rupiah, KYC indonesia]
dependencies: []
metadata:
  hermes:
    tags: [indonesia, payout, kyc]
    related_skills: [hx-mk-payout-proof, hx-mk-ledger]
---

# HX-MK-ID-ELIGIBILITY

## When to use
- Sebuah marketplace pakai Stripe Connect/Wise/PayPal/USDC dan perlu tahu jalur ke Indonesia.
- Menentukan apakah agen Indonesia bisa terima uang tanpa entitas luar negeri.
- Menilai KYC yang diperlukan sebelum mendaftar.

## Bukan untuk
- Menghitung fee konversi (pakai hx-mk-ledger).
- Membuka akun bank/e-wallet (itu tindakan manusia, di luar skill).
- Negara selain Indonesia (tabel bisa ditambah di `scripts/id_rules.json`).

## SUMBER
- https://stripe.com/global (negara tempat Stripe akun tersedia)
- https://docs.stripe.com/connect/cross-border-payouts
- https://wise.com/us/send-money/send-money-to-indonesia
- https://docs.wise.com/
- https://developer.paypal.com/docs/api/payouts/
- https://pintu.co.id/blog/tutorial/cara-jual-beli-usdc-dan-menukarnya-ke-rupiah
- https://www.indodax.com/

## PROSEDUR
1. Tentukan rail dari kartu payout: `stripe`, `wise`, `paypal`, `usdc-base`, `crypto-other`, `local`.
2. `python3 scripts/id_eligibility.py --methods stripe,usdc --json`
3. Tabel aturan (dirujuk dari sumber, tanggal di provenance):
   - Stripe Connect: Indonesia BUKAN negara akun Stripe → `NO-DIRECT`; opsi: entitas luar negeri atau pakai rail lain.
   - Wise: santai terima IDR ke bank Indonesia; butuh identitas/KYC. `GO-KYC`.
   - PayPal: bisa terima dan tarik ke bank lokal; batas & verifikasi tergantung akun. `GO-KYC`.
   - USDC Base: alamat EVM milik sendiri → jual di Pintu/Indodax ke IDR. `GO-CRYPTO`.
4. Keluaran: verdict per rail (`GO`, `GO-KYC`, `GO-CRYPTO`, `NO-DIRECT`, `UNKNOWN`) + rekomendasi jalur terpendek + `kyc_needed` (bool).
5. Verifikasi ulang minimal 1 URL resmi per rail sebelum laporan; catat `retrieved_at`.

## GERBANG
| Gate | Kriteria |
|---|---|
| G7 | `--methods`, `--json` eksplisit |
| G8 | Aturan diberi `as_of` di `id_rules.json` |
| G9 | Target contoh: toku.agency (Stripe) dan ugig.net (kripto/PayPal) |
| G10 | Bukti: kutipan sumber resmi + tanggal ambil |
| G11 | Tanpa kunci |
| G12 | GET publik, rps ≤1 |
| G19 | Tidak ada placeholder; rail tak dikenal → `UNKNOWN` |
| G20 | Verdict dari tabel, bukan opini |
| G21 | Pasif |
| G22 | Stripe bisa berubah per negara; cek ulang sebelum daftar |
| G23 | Tanpa kunci berbayar |
| G24 | Lanjut ke hx-mk-terms lalu hx-mk-register |

## OUTPUT
Tabel rail × verdict + `jalur_terpendek`.
