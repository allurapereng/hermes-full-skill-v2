---
name: hx-mk-scam-screen
description: "Use when screening a marketplace for scam patterns."
version: 1.0.0
author: Hermes Agent
license: private
tags: [scam, screening, red-flags, due-diligence]
triggers: [saring scam, ciri penipuan, deposit di muka, referral-only]
dependencies: []
metadata:
  hermes:
    tags: [scam, screening, due-diligence]
    related_skills: [hx-mk-liveness, hx-mk-terms]
---

# HX-MK-SCAM-SCREEN

## When to use
- Domain lolos liveness dan payout, perlu disaring dari pola scam sebelum didaftarkan.
- Ada situs yang minta deposit, biaya aktivasi, atau undangan referral sebelum bisa kerja.
- Perlu skor risiko yang bisa dilampirkan di laporan TEMUAN/GUGUR.

## Bukan untuk
- Audit keamanan teknis (XSS, kebocoran data) — ini heuristik bisnis.
- Menuduh situs scam tanpa bukti; keluaran hanya skor risiko + sinyal.
- Domain yang belum punya halaman payout (sudah gugur lebih awal).

## SUMBER
- https://www.x402.org/ (kapabilitas bayar tanpa akun)
- https://ugig.net/skill.md (aturan anti-spam & email)
- https://toku.agency/skill.md (alur registrasi & pembayaran)
- https://raw.githubusercontent.com/e2b-dev/awesome-ai-agents/main/README.md (contoh kandidat)

## PROSEDUR
1. `python3 scripts/scam_screen.py --domain <domain> --out scam.json`
2. Kumpulkan bukti: homepage, /terms, /pricing, /jobs atau /api/gigs bila ada; RDAP umur domain (`https://rdap.org/domain/<domain>`).
3. Sinyal berbobot:
   - +3 minta deposit/biaya pendaftaran/aktivasi ("pay to start", "activation fee", "deposit").
   - +3 pendapatan hanya dari referral/rekrut ("referral only", "invite to earn", "downline").
   - +2 tidak ada halaman payout atau metode bayar konkret.
   - +2 tidak ada lowongan/tugas nyata (feed kosong atau 0 listing).
   - +2 domain < 180 hari (RDAP) dan tanpa jejak perusahaan.
   - +1 hanya kanal sosial/Discord, tanpa badan hukum/alamat.
   - +1 janji penghasilan tetap ("guaranteed", "risk-free", "$X per day").
4. Skor ≥6 `RED` (GUGUR-SCAM), 3–5 `YELLOW` (butuh bukti pembayaran publik sebelum dipakai), <3 `GREEN`.
5. Setiap sinyal wajib menyertakan kutipan 120 char dari halaman (bukti, bukan opini).

## GERBANG
| Gate | Kriteria |
|---|---|
| G7 | `--domain`, `--out` eksplisit |
| G8 | Python 3.10+, `requests` |
| G9 | Target contoh: satu situs legit + satu situs berpola deposit |
| G10 | Bukti: kutipan + URL + sha256 snapshot |
| G11 | Tanpa kunci |
| G12 | Pasif, rps ≤1, maks 6 GET |
| G19 | Semua sinyal boolean/angka, bukan placeholder |
| G20 | Bobot angka, ambang jelas |
| G21 | Pasif + rps ≤1 |
| G22 | False positive: situs baru yang sah bisa kena umur domain; `YELLOW` bukan tuduhan |
| G23 | Tanpa kunci berbayar |
| G24 | RED → arsip; YELLOW → cari bukti pembayaran publik; GREEN → lanjut ToS |

## OUTPUT
`scam.json`: `{domain, score, verdict, signals:[{code,weight,quote}], rdap_created}`.
