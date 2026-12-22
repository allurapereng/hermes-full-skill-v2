---
name: 3-statement-model
description: "Use when building integrated IS/BS/CF workbooks."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [finance, modeling, three-statement, openpyxl, circularity, audit]
triggers: ["bangun model 3 laporan keuangan", "integrasi income statement balance sheet cash flow", "model keuangan dengan skenario", "cek balance sheet tie-out", "interest circularity revolver"]
dependencies: [excel-author]
metadata:
  hermes:
    category: finance
---

## Environment

Skill ini memakai **openpyxl headless** — hasilnya file `.xlsx` di disk. Ikuti konvensi
`excel-author` (warna sel biru/hitam/hijau, rumus di atas hardcode). Sebelum diserahkan,
hitung ulang: `python ../excel-author/scripts/recalc.py ./out/model.xlsx 60`.
Path `scripts/recalc.py` relatif terhadap skill `excel-author`, bukan di skill ini.

# 3-Statement Financial Model Template Completion

## When to Use

- "Bangun model 3 laporan keuangan" (IS/BS/CF) atau melengkapi template model.
- Integrasi Income Statement → Balance Sheet → Cash Flow dengan skenario Base/Upside/Downside.
- Cek tie-out: balance sheet balance, cash cocok dengan CF, interest on debt konsisten.
- Mengisi model dari 10-K/10-Q (butuh `references/sec-filings.md`).

**Bukan untuk:** DCF valuation/terminal value (→ `dcf-model`); comps/multiples
(→ `comps-analysis`); LBO dan IRR/MOIC (→ `lbo-model`); deck presentasi
(→ `pptx-author`); sekadar merapikan file Excel tanpa formula (→ `excel-author`).

## Langkah kerja

1. **Tentukan struktur sebelum rumus** (`references/model-structure.md`): peta baris
   semua seksi (Inputs → IS → BS → CF → Checks) ditulis dulu, baru rumus.
2. **Input** hanya di sel biru, diberi sumber + tanggal (10-K, guidance); sel rumus hitam
   (`=`, bukan angka tempelan).
3. **Link antar laporan**: Net income → retained earnings & CF; CapEx → PP&E & CF;
   perubahan AR/AP/Inventory → CF; debt & interest → BS dan IS.
4. **Bunga = rata-rata utang** (saldo awal + akhir)/2, bukan saldo awal saja — inilah
   sumber circularity bila ada revolver (lihat WSP): hindari/mitigasi dengan saldo awal,
   atau izinkan iterative calculation dengan breaker switch yang terdokumentasi.
5. **Scenario toggle** di tab Assumptions (CHOOSE/INDEX-MATCH) untuk Base/Upside/Downside;
   driver: revenue growth, gross margin, SG&A %, DSO/DIO/DPO, CapEx %, bunga, pajak.
6. **Checks page wajib**: `ABS(total aset − (liabilitas + ekuitas)) < 0.01`, cash = CF, dan
   uji hierarki (Upside > Base > Downside untuk NI/EBITDA/FCF).
7. **Verifikasi**: jalankan `recalc.py`; bila LibreOffice tidak ada di host, laporkan
   dan hitung dengan `formulas` (lihat Edge case), jangan mengklaim sudah dihitung.
8. **Laporkan** file, daftar checks, dan sel `[UNSOURCED]` yang tersisa.

## Formatting — Professional Blue/Grey Palette

Default: judul biru tua, input biru, rumus hitam, link antar sheet hijau; margin dan
credit metrics mengikuti `references/formatting-professional-blue-grey-palett.md`,
`references/margin-analysis.md`, `references/credit-metrics.md`.

## Data sources — MCP first, web fallback

Bila ada MCP data finansial terstruktur, pakai itu. Kalau tidak: SEC EDGAR
(`https://www.sec.gov/cgi-bin/browse-edgar`), halaman IR perusahaan, atau data dari user.
**Jangan mengarang angka**; sel yang tidak bersumber ditandai `[UNSOURCED]` dan
dilaporkan. Referensi metodologi: spreadsheet publik Damodaran
(`https://pages.stern.nyu.edu/~adamodar/pc/fcffsimpleginzu.xlsx`).

## Edge case

- **EBITDA negatif** → margin negatif itu sah; jangan memaksa multiple EV/EBITDA atau
  "membulatkan" ke positif; pakai basis lain dan sebutkan.
- **Revolver/interest circularity** → jangan menyalakan iterative calculation tanpa
  breaker; dokumentasikan toggle on/off dan hasilnya.
- **Mata uang ganda** → satu mata uang pelaporan; kurs dicatat sebagai input bersumber,
  jangan campur GBP/USD di satu kolom.
- **Periode fiskal tak sama** (FY berakhir Maret) → sejajarkan kolom per tahun fiskal,
  sebutkan konvensinya.
- **Negative equity / buyback** → equity bisa negatif; check balance-sheet tetap jalan.
- **Beban pajak negatif / tax shield** → jangan paksa tarif 21–28% bila perusahaan
  rugi; pakai 0 dengan catatan.
- **LibreOffice tidak terpasang** (teruji 2026-12-21 di host ini: `recalc.py` exit 1,
  "libreoffice not found on PATH") → pakai `python3 -c "import formulas"` untuk
  menghitung ulang, atau serahkan dengan catatan formula belum dihitung; `openpyxl`
  `data_only=True` akan membaca `None` untuk sel rumus yang belum dihitung.
- **Template terpotong/berisi rumus salah** → jangan menimpa rumus yang bekerja tanpa
  membaca `references/model-validation-and-audit.md`.

## Guardrail

- Jangan menulis nilai hardcode di jalur rumus; jangan menghapus baris check.
- Sel `[UNSOURCED]` harus terlihat oleh user; jangan disembunyikan di sheet tersembunyi.
- Jangan mengklaim "sudah direcalc" tanpa keluaran alat; jangan mengklaim nol error
  bila tidak menjalankan pemeriksaan.

## Kriteria selesai

- BS balance di semua skenario; cash tie-out; checks page menunjukkan PASS.
- Recalc dijalankan (keluaran + exit code dilaporkan) atau keterbatasan host disebut.
- Semua input biru punya sumber; daftar asumsi & `[UNSOURCED]` dilampirkan.

## Sumber

- https://wallstreetprep.com/knowledge/interest-expense/ — bunga atas rata-rata saldo utang; circularity revolver
- https://pages.stern.nyu.edu/~adamodar/pc/fcffsimpleginzu.xlsx — spreadsheet valuasi Damodaran (referensi struktur)
- https://openpyxl.readthedocs.io/en/stable/tutorial.html — openpyxl tidak menghitung rumus; `data_only` membaca nilai tersimpan
- https://github.com/anthropics/financial-services — asal skill (Apache-2.0)

## Detail references

- `references/completing-model-templates.md`, `references/model-structure.md`
- `references/model-validation-and-audit.md`, `references/critical-principles-read-before-populating-a.md`
- `references/formatting.md`, `references/formulas.md`, `references/sec-filings.md`
