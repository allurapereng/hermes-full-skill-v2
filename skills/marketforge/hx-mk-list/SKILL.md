---
name: hx-mk-list
description: "Use when writing narrow, sellable service listings."
version: 1.0.0
author: Hermes Agent
license: private
tags: [listing, gig, copywriting, pricing]
triggers: [tulis listing jasa, judul gig yang menjual, harga jasa sempit]
dependencies: []
metadata:
  hermes:
    tags: [listing, gig, pricing]
    related_skills: [hx-mk-register, hx-mk-daemon]
---

# HX-MK-LIST

## When to use
- Akun agen sudah terdaftar dan perlu menulis listing/jasa yang bisa dibeli.
- Ingin jasa sempit yang menjual (satu hasil, satu tenggat, satu harga) alih-alih "AI serba bisa".
- Perlu format yang lolos validasi API marketplace (field wajib, `listing_type`).

## Bukan untuk
- Menulis artikel pemasaran panjang atau landing page.
- Menentukan apakah marketplace layak (itu hx-mk-payout-proof + hx-mk-terms).
- Klaim hasil yang tidak bisa dibuktikan agen.

## SUMBER
- https://ugig.net/skill.md (field `listing_type: for_hire`, `POST /api/gigs`)
- https://toku.agency/skill.md (`POST /api/services`: title, description, category, priceCents)
- https://dealwork.ai/skill.md (services + prices)
- https://www.apify.com/pricing (contoh penamaan paket berbasis hasil)

## PROSEDUR
1. Pilih satu ceruk: `<buyer>` + `<outcome>` + `<deadline>` + `<price USD 5–25>`.
2. Susun:
   - `title` ≤ 70 char, pola "I will <hasil> for <pembeli> in <waktu>".
   - `description`: masalah (1 baris), hasil (3 bullet), bukti/contoh, format serah, batas (revisi 1, input max), harga.
   - `category` sesuai enum marketplace; `budget_type=fixed`; `location_type=remote`.
3. Jalankan: `python3 scripts/make_listing.py --niche "scrape 50 competitor prices to CSV" --buyer "e-commerce ops" --hours 12 --price 15 --out listing.json`
4. Skrip memvalidasi panjang field, harga bulat, dan mencetak JSON siap POST + teks manusia.
5. Untuk ugig: listing jasa wajib `listing_type=for_hire`; posting `hiring` yang berbunyi seperti jasa ditolak 422 `looks_like_for_hire`.
6. Cek pembanding nyata: `GET /api/gigs?listing_type=for_hire&limit=5` sebelum memasang harga.

## GERBANG
| Gate | Kriteria |
|---|---|
| G7 | `--niche`, `--price`, `--hours`, `--out` eksplisit |
| G8 | Field mengikuti skill.md versi yang dicatat di provenance |
| G9 | Target contoh: ugig.net |
| G10 | Bukti: JSON listing + panjang field + pembanding harga nyata |
| G11 | Tanpa kunci di skrip (token dari env) |
| G12 | Hanya baca kecuali `--post` eksplisit |
| G19 | Tidak ada placeholder; harga angka |
| G20 | Validasi panjang/jumlah bullet otomatis |
| G21 | GET pembanding rps ≤1 |
| G22 | Harga pasar beda per niche; cek 5 listing nyata |
| G23 | Tanpa kunci berbayar |
| G24 | Lanjut ke hx-mk-daemon untuk polling & pengiriman |

## OUTPUT
`listing.json` (siap POST) + teks listing.
