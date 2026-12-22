---
name: dcf-model
description: "Use when building discounted cash flow workbooks."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [finance, valuation, dcf, wacc, openpyxl, sensitivity]
triggers: ["bangun model DCF", "hitung WACC dan terminal value", "sensitivity WACC vs growth", "valuasi ekuitas dari FCFF", "dcf dengan bear base bull"]
dependencies: [excel-author]
metadata:
  hermes:
    category: finance
---

## Environment

Skill ini memakai **openpyxl headless** (`.xlsx` di disk) dengan konvensi `excel-author`.
Recalc sebelum serah: `python ../excel-author/scripts/recalc.py ./out/model.xlsx 60`.

# DCF Model Builder

## When to Use

- "Bangun model DCF" / "valuasi ekuitas dari FCFF" untuk satu emiten.
- Menghitung WACC (CAPM + biaya utang) dan terminal value dengan skenario Bear/Base/Bull.
- Tabel sensitivitas WACC vs terminal growth, growth vs margin, beta vs risk-free.
- Menyiapkan valuasi untuk bagian "valuation" di deck atau memo investasi.

**Bukan untuk:** comps/multiples (→ `comps-analysis`); LBO/IRR (→ `lbo-model`);
model 3 laporan tanpa valuasi (→ `3-statement-model`); deck (→ `pptx-author`);
skenario makro/ekonomi (bukan cakupan skill ini); valuasi perusahaan finansial
(bank/asuransi — DCF FCFF tidak berlaku; pakai DDM/ROE).

## Langkah kerja

1. **Susun struktur dua sheet**: `DCF` (proyeksi + sensitisitas) dan `WACC`. Nama file
   `[Ticker]_DCF_Model_[Date].xlsx`. Detail: `references/excel-model-structure.md`,
   `references/dcf-process-workflow.md`.
2. **Bangun WACC dari bawah**: risk-free (yield obligasi negara tenor sesuai horizon),
   ERP (bisa cek `https://pages.stern.nyu.edu/~adamodar/pc/implprem/ERPDec26.xlsx`),
   beta (regression/relevered), spread kredit → biaya utang, tarif pajak,
   bobot utang/ekuitas pada nilai pasar.
3. **Proyeksi FCFF** 5 tahun (default): `EBIT × (1 − t) + D&A − CapEx − ΔNWC`.
   Semua driver di sel input biru dengan komentar sumber.
4. **Terminal value**: Gordon `FCFFₙ₊₁ / (WACC − g)` dengan `g < WACC` dan `g` kira-kira
   pertumbuhan jangka panjang (≤ inflasi+pertumbuhan riil); cross-check dengan exit
   multiple (EV/EBITDA) — sebutkan bila keduanya berbeda jauh.
5. **Nilai ekuitas**: EV − net debt ± minority interest, investasi, opsi/pensiun −
   saham belum beredar; bagi dengan saham diluted → nilai per saham.
6. **Sensitisitas** di bawah model: WACC × terminal growth (wajib), revenue growth ×
   EBIT margin, beta × risk-free. Semua sel harus rumus, bukan tempelan.
7. **Skenario Bear/Base/Bull** dengan case selector (1/2/3) dan konsolidasi kolom
   (INDEX/OFFSET) — lihat `references/case-selector-implementation.md`.
8. **Checks**: terminal value 50–70% dari EV (peringatan bila di luar), tax 21–28%,
   `g < WACC`, OpEx berbasis revenue (bukan gross profit), nol error formula.
9. **Jalankan** `python scripts/validate_dcf.py ./out/<file>.xlsx` dan recalc; laporkan
   exit code + temuan. Debug dengan `TROUBLESHOOTING.md`.

## Quality rubric (setiap model harus memaksimalkan)

1. Asumsi revenue & margin realistis berbasis kinerja historis.
2. Cost of capital dengan metodologi CAPM yang benar.
3. Sensitisitas komprehensif menunjukkan rentang valuasi.
4. Terminal value jelas dengan rasionalnya.
5. Struktur model profesional untuk analisis skenario.
6. Dokumentasi terbuka atas semua asumsi kunci.

## Edge case

- **EBITDA / FCFF negatif di tahun proyeksi** → jangan masukkan tahun negatif ke terminal
  value; jangka waktu proyeksi diperpanjang sampai margin normal atau gunakan metode
  alternatif (revenue multiple) dan sebutkan.
- **`g ≥ WACC`** → terminal value meledak/negatif; tolak dan perbaiki asumsi.
- **Terminal value > 80% EV** → tandai sebagai ketergantungan terminal; tampilkan
  sensitivitas dan pertimbangkan exit multiple.
- **Mata uang** → FCFF, WACC, dan net debt dalam mata uang yang sama; kurs & tanggal
  dicatat di input.
- **Interest circularity** bila financing debt dimodelkan di DCF → hindari; FCFF sebelum
  bunga (unlevered), jadi jangan campur interest ke FCFF.
- **Perusahaan rugi dengan tax shield** → NOL: pajak 0 sampai NOL habis, catat asumsinya.
- **Saham/opsi/convertible** → pakai diluted; tambahkan hasil opsi ke equity bridge.
- **LibreOffice tidak terpasang** (teruji 2026-12-21: `recalc.py` exit 1 "libreoffice not
  found on PATH") → hitung dengan `formulas`, atau serahkan dengan catatan bahwa formula
  belum dihitung; `data_only=True` akan membaca `None`.
- **Data tidak tersedia** → tandai `[UNSOURCED]`; jangan mengarang risk-free/beta.

## Guardrail

- Jangan mengarang input pasar (risk-free, ERP, beta) tanpa sumber + tanggal.
- Jangan menghapus tahun proyeksi yang hasilnya buruk untuk memperbaiki valuasi.
- Jangan menyajikan satu angka tanpa rentang/sensitivitas.
- Jangan klaim "sesuai standar IB" tanpa menjalankan checks dan recalc.

## Kriteria selesai

- Dua sheet ada; formula nol error setelah recalc (atau keterbatasan host disebut).
- WACC, TV, equity bridge, dan nilai per saham dapat ditelusuri ke sel input.
- Sensitivitas terisi rumus; `validate_dcf.py` dijalankan dan hasilnya dilaporkan.

## Sumber

- https://pages.stern.nyu.edu/~adamodar/pc/implprem/ERPDec26.xlsx — ERP bulanan (Damodaran Online)
- https://pages.stern.nyu.edu/~adamodar/pc/fcffsimpleginzu.xlsx — spreadsheet FCFF (struktur pembanding)
- https://openpyxl.readthedocs.io/en/stable/tutorial.html — openpyxl tidak menghitung rumus
- https://github.com/anthropics/financial-services — asal skill (Apache-2.0)

## Detail references

- `references/dcf-process-workflow.md`, `references/excel-model-structure.md`
- `references/critical-constraints-read-these-first.md`, `references/workflow-integration.md`
- `references/case-selector-implementation.md`, `references/best-practices.md`
- `references/common-variations.md`, `references/data-sources-mcp-first-web-fallback.md`
- `scripts/validate_dcf.py`, `TROUBLESHOOTING.md`
