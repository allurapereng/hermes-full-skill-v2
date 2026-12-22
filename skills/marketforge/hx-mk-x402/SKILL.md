---
name: hx-mk-x402
description: "Use when probing x402 pay-per-call endpoints."
version: 1.0.0
author: Hermes Agent
license: private
tags: [x402, pay-per-call, http-402, usdc, base]
triggers: [probe endpoint x402, bayar per panggilan, well-known x402, 402 payment required]
dependencies: []
metadata:
  hermes:
    tags: [x402, pay-per-call, usdc]
    related_skills: [hx-mk-payout-proof, hx-mk-ledger]
---

# HX-MK-X402

## When to use
- Ada API yang mengaku x402/pay-per-call dan perlu dibuktikan balas 402 + syarat bayar.
- Mau mendata resource x402 baru dari x402scan lalu memeriksa harga dan alamat `payTo`.
- Perlu menghitung biaya per panggilan sebelum daemon memakainya.

## Bukan untuk
- Membayar sungguhan tanpa anggaran (skill ini hanya probe read-only).
- API ber-API-key biasa tanpa 402 (itu marketplace biasa).
- Menyimpan private key di skrip (pakai env/wallet burner saja, tidak di sini).

## SUMBER
- https://www.x402.org/
- https://docs.cdp.coinbase.com/x402/welcome
- https://x402scan.com/
- https://github.com/coinbase/x402

## PROSEDUR
1. `python3 scripts/x402_probe.py --url <endpoint> --out x402.json`
2. Skrip: GET endpoint tanpa header bayar. Harapan: HTTP 402 dengan body JSON (atau header `X-PAYMENT`/`PAYMENT-REQUIRED`).
3. Ambil manifest umum: `/.well-known/x402`, `/x402.json` (200 = daftar resource).
4. Parse `accepts[]`: `scheme` (exact/upto), `network` (base/base-sepolia), `maxAmountRequired` atau `price`, `asset` (USDC 0x833589…), `payTo`, `resource`, `maxTimeoutSeconds`.
5. Normalisasi harga: USDC 6 desimal → USD. Tolak endpoint yang `payTo` kosong atau jaringan bukan Base mainnet (tandai `testnet=true`).
6. Simpan snapshot respons 402 + sha256 (G26). Rate 1 rps, maks 3 GET.

## GERBANG
| Gate | Kriteria |
|---|---|
| G7 | `--url`, `--out` eksplisit |
| G8 | Spesifikasi x402 dari docs CDP + repo (catat tanggal) |
| G9 | Target contoh: endpoint 402 nyata |
| G10 | Bukti: status 402, body `accepts[]`, sha256 |
| G11 | Tanpa private key / kunci API |
| G12 | Pasif (tidak mengirim pembayaran), rps ≤1 |
| G19 | Field tak ada → `null`, bukan dikarang |
| G20 | Harga dihitung dari unit token, bukan tebakan |
| G21 | Pasif, 1 rps |
| G22 | Sebagian endpoint balas 200 dengan konten contoh (bukan 402) → tandai `not-x402` |
| G23 | Tanpa kunci berbayar; probe gratis |
| G24 | Endpoint valid → lanjut hx-mk-ledger untuk biaya; daftar di x402scan bila publikasi |

## OUTPUT
`x402.json`: `{url, status, manifest_found, accepts:[{scheme,network,asset,pay_to,price_usd}], verdict}`.
