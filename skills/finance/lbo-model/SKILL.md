---
name: lbo-model
description: "Use when building leveraged buyout models with IRR."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [finance, lbo, private-equity, irr, moic, openpyxl]
triggers: ["bangun model LBO", "sources and uses", "hitung IRR dan MOIC", "debt schedule paydown", "sensitivity exit multiple vs leverage"]
dependencies: [excel-author]
metadata:
  hermes:
    category: finance
---

## When to Use

- "Bangun model LBO" / sources & uses + debt schedule + returns analysis.
- Menghitung IRR dan MOIC (exit equity / initial equity), termasuk fee & rollover.
- Sensitivitas: exit multiple × exit year, leverage × EBITDA, rate × IRR.
- Menilai kelayakan kandidat LBO (kas, debt capacity, covenant).

**Bukan untuk:** DCF organik tanpa utang (→ `dcf-model`); comps/multiple saja
(→ `comps-analysis`); 3 laporan biasa tanpa transaksi (→ `3-statement-model`);
deck (→ `pptx-author`); nasihat hukum/pajak transaksi (bukan cakupan skill ini).

## Environment

**openpyxl headless** dengan konvensi `excel-author`. Recalc:
`python ../excel-author/scripts/recalc.py ./out/LBO_Model.xlsx 60`.

## TEMPLATE REQUIREMENT

**Skill ini memakai template LBO bila ada.** Sebelum mulai:

1. **File template dilampirkan** → pakai strukturnya persis: salin dan isi dengan data
   user. Jangan membangun dari nol.
2. **Tidak ada template** → tanya user: *"Ada template LBO tertentu yang ingin dipakai?
   Kalau tidak, saya pakai struktur standar: Sources & Uses, Operating Model, Debt
   Schedule, Returns Analysis."*
3. **Struktur standar** → bangun sheet `Sources_Uses`, `Operating_Model`, `Debt_Schedule`,
   `Returns` sendiri. Catatan: `examples/LBO_Model.xlsx` yang disebut versi lama **tidak
   ada di direktori skill** — jangan menunjuk file itu.

## TEMPLATE ANALYSIS PHASE — DO THIS FIRST

1. **Peta struktur** — seksi mana memberi ke seksi mana.
2. **Timeline** — kolom mana periode apa; ada kolom Closing/Pro Forma? Proyeksi mulai mana?
3. **Input vs formula** — hormati warna/border/pola template.
4. **Label** — baca artinya, jangan menebak.
5. **Formula yang sudah ada** — jangan ditimpa bila bekerja.
6. **Konvensi template** — tanda minus, subtotal, tab terpisah.

## FILLING FORMULAS — GENERAL APPROACH

Untuk tiap sel: (1) cek template — sudah ada rumus? komentar? label jelas? tetangga
menunjukkan pola? (2) cek instruksi user — metode tertentu, asumsi khusus? (3) baru pakai
konvensi standar LBO; dokumentasikan asumsi; bila ragu, tanya.

## COMMON ERRORS TO AVOID

| Error | What Goes Wrong | How to Fix |
|-------|-----------------|------------|
| Hardcoding calculated values | Model doesn't update when inputs change | Formulas that reference source cells |
| Wrong cell references after copying | Formulas point to wrong cells | Verify links, use `$` anchoring |
| Circular reference errors | Model can't calculate | Use beginning balances for interest, break the circle |
| Sections don't balance | Totals that should match don't | One item is the plug (difference) |
| Negative balances where impossible | Paying more than available | `MAX(0, ...)` / `MIN` appropriately |
| IRR/return errors | Wrong signs or incomplete ranges | Check cash-flow signs and full period coverage |
| Sensitivity table shows same value | Formula not varying with inputs | Mixed references (`$A5`, `B$4`) |
| Roll-forwards don't tie | Beginning ≠ prior ending | Verify links between periods |
| Inconsistent sign conventions | Additions become subtractions | Follow template convention throughout |

## Langkah kerja

1. **Sources & Uses balance**: sumber (senior, mezzanine/PIK, equity sponsor, rollover) =
   penggunaan (purchase price, refinance, transaction fee, financing fee, minimum cash);
   selisih harus `0`. Pakai satu item sebagai plug, bukan hardcode.
2. **Operating Model**: revenue, EBITDA, margin, CapEx, ΔNWC, pajak — driver berbasis
   historis; jangan mengarang growth agar IRR terlihat baik.
3. **Debt Schedule**: opening, draw/repay (cash sweep), interest (rata-rata saldo →
   circularity), amortization wajib, covenant (leverage/coverage). PIK menambah pokok.
4. **Returns**: exit EBITDA × exit multiple = exit EV; − net debt akhir = exit equity;
   `MOIC = exit equity / initial equity`; `IRR` dari arus kas (fungsi `IRR()` atau
   `(exit/initial)^(1/n) − 1`); fee & manajemen masuk arus kas awal.
5. **Sensitivity tables** (exit multiple × exit year; leverage × EBITDA; rate × IRR),
   semua rumus.
6. **Checks**: sources = uses; debt tak negatif; cash ≥ minimum; covenant flag; IRR
   konsisten dengan arus kas manual.
7. **Verifikasi**: recalc; laporkan exit code & temuan.

## Data sources — MCP first, web fallback

Bila ada MCP data finansial terstruktur, pakai. Kalau tidak: SEC EDGAR
(`https://www.sec.gov/cgi-bin/browse-edgar`), halaman IR, data dari user. **Jangan
mengarang**; tandai `[UNSOURCED]` dan laporkan.

## Edge case

- **EBITDA negatif / tidak menutup bunga** → tampilkan covenant FAIL; jangan
  "memperbaiki" proyeksi; keuangan seperti ini butuh PIK/equity cure.
- **Leverage awal sangat tinggi (>6–7×)** → tandai; cek debt schedule masih feasible.
- **Interest circularity** → putuskan basis (saldo awal vs rata-rata) dan konsisten; bila
  iterative calculation mati, pakai saldo awal dan sebutkan.
- **Exit multiple > entry multiple** → butuh alasan (multiple arbitrage) + sensitivitas.
- **Fee belum masuk** → transaction/financing fee mengurangi equity; management fee
  mengurangi FCF.
- **Management rollover** → bagian equity sources, bukan utang.
- **Mata uang** → satu mata uang; kurs + tanggal di input.
- **LibreOffice tidak terpasang** (teruji 2026-12-21: `recalc.py` exit 1) → hitung via
  `formulas` atau serahkan dengan catatan; `data_only=True` → `None`.

## Guardrail

- Jangan mengarang harga beli, multiple, atau syarat utang; tiap asumsi bersumber.
- Jangan menaikkan exit multiple/proyeksi untuk menutupi IRR rendah.
- Jangan menghapus covenant test atau baris yang FAIL.
- Jangan klaim "IRR 25%" tanpa arus kas yang menghasilkannya.

## Kriteria selesai

- Sources = Uses; debt schedule konsisten; cash ≥ minimum.
- IRR & MOIC dihitung dari arus kas, plus sensitivitas terisi.
- Recalc dijalankan (atau keterbatasan host disebut); checks & asumsi dilaporkan.

## Sumber

- https://corporatefinanceinstitute.com/resources/valuation/lbo-model/ — definisi LBO, IRR, debt capacity
- https://pages.stern.nyu.edu/~adamodar/ — Damodaran Online (biaya modal/pajak)
- https://openpyxl.readthedocs.io/en/stable/tutorial.html — openpyxl tidak menghitung rumus
- https://github.com/anthropics/financial-services — asal skill (Apache-2.0)

## Detail references

- `references/critical-instructions-read-first.md`
- `references/verification-checklist-run-after-completion.md`
- `references/common-problem-areas.md`
- `references/working-with-the-user-section-by-section-che.md`
- Skill terkait: `excel-author`, `dcf-model`, `3-statement-model`
