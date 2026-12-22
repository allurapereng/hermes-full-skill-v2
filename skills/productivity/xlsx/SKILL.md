---
name: xlsx
description: 'Use when auditing or building .xlsx via openpyxl.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [xlsx, openpyxl, excel, formulas, charts]
triggers:
  - "create or edit an Excel workbook with openpyxl"
  - "read sheets, formulas or cached values"
  - "calculate formulas headlessly with LibreOffice"
  - "insert or delete rows without breaking references"
dependencies: [microsoft-office, skills-xlsx]
metadata:
  hermes:
    category: productivity
---

# Xlsx Skill

Work with Excel .xlsx workbooks using Python and openpyxl: build styled
multi-sheet workbooks with formulas and charts, inspect or dump existing
files, edit cells and structure, and convert to/from CSV. All helper
scripts are argparse CLIs that print JSON and use explicit UTF-8 I/O.

## When to Use

- Creating .xlsx reports: multiple sheets, number formats, styling,
  merged cells, freeze panes, autofilter, conditional formatting,
  charts, data-validation dropdowns, native Excel tables, defined
  names, hyperlinks, cell notes, sheet protection.
- Reading a workbook: sheet inventory, dumping data as JSON or CSV,
  listing formulas vs cached values, notes, defined names, tables.
- Editing existing files: set cells, append rows, insert/delete
  rows/columns (reference-aware via `xlsx_restructure.py`),
  copy/rename sheets, tables, names, notes, protection.
- Recalculating formulas headlessly via LibreOffice (`xlsx_recalc.py`).
- CSV interop with type inference and non-UTF-8 encodings.
- Not for the legacy .xls binary format (use LibreOffice to convert
  first: `soffice --headless --convert-to xlsx old.xls`).

Bukan untuk: satu pass yang juga menulis docx/pptx (`microsoft-office`), output grafik dari data
(`data`/chart skills), atau edit file Excel tanpa openpyxl lewat GUI. Untuk skrip recalc lama,
lihat `skills-xlsx`.

## Prerequisites

- Python 3.10+ with `openpyxl` (`pip install openpyxl`). No other
  third-party packages are needed; everything else is stdlib.
- Optional: LibreOffice (`soffice`) for headless recalculation or
  format conversion.

## How to Run

Run the helper scripts with the `terminal` tool from this skill's
`scripts/` directory (every script supports `--help`):

```bash
python scripts/xlsx_create.py spec.json report.xlsx   # build from JSON spec
python scripts/xlsx_read.py report.xlsx --sheets      # inventory
python scripts/xlsx_read.py report.xlsx --json --sheet Data
python scripts/xlsx_read.py report.xlsx --formulas
python scripts/xlsx_edit.py report.xlsx --sheet Data --set B2=42 --recalc
python scripts/xlsx_restructure.py report.xlsx --sheet Data --insert-rows 3:2
python scripts/xlsx_recalc.py report.xlsx
python scripts/csv_to_xlsx.py data.csv out.xlsx --encoding utf-8
python scripts/xlsx_to_csv.py report.xlsx out.csv --sheet Data
```

Author the JSON spec with `write_file`, inspect script JSON output with
`read_file` or directly from stdout.

## Langkah kerja

1. Tentukan tugas: buat dari spec, baca, edit sel, ubah struktur, atau konversi CSV.
2. Jalankan helper yang cocok; simpan JSON spec lewat `write_file`.
3. Bila menulis formula, jalankan `--recalc` (butuh LibreOffice) atau catat bahwa cache kosong.
4. Untuk insert/delete baris pakai `xlsx_restructure.py`, lalu baca laporan `not_shifted`.
5. Verifikasi dengan `--sheets`, `--json`, dan `--formulas`.

## Converting to PDF

LibreOffice converts headlessly (also works for CSV export of a single sheet):

```bash
soffice --headless --convert-to pdf report.xlsx --outdir out/
soffice --headless --convert-to csv report.xlsx --outdir out/  # 1st sheet only
```

Only the first sheet lands in a CSV; for other sheets use
`xlsx_to_csv.py --sheet NAME`. If `soffice` is missing, install
LibreOffice or hand the file to the user unconverted.

## Pitfalls

- **openpyxl does not calculate.** Formula results are available only via
  `load_workbook(path, data_only=True)` and only when the file was previously saved by
  Excel/LibreOffice; a freshly generated file has no cached values, so `data_only=True`
  returns `None` for formula cells. Solusi: buka dengan `xlsx_recalc.py` di LibreOffice,
  atau baca formulas dengan `--formulas`.
- **`xlsx_edit.py` insert/delete does not shift references** (raw openpyxl behavior). Use
  `xlsx_restructure.py`, which does — but even it cannot move chart anchors, images, or
  conditional-format RULE formulas; read its JSON report's `not_shifted` list and
  `references/restructuring.md`.
- **Sheet protection is NOT security.** `--protect` sets the standard xlsx sheet-protection hash:
  it signals "don't edit this" to well-behaved apps and nothing more. The data is not encrypted;
  anyone can strip it by editing the zip's XML or unchecking it in LibreOffice. The spec itself
  says protection "should not be confused with file security" and is meant only against
  unintentional modification. Never rely on it for confidentiality or integrity.
- **`data_only=True` then save** silently discards all formulas (cached values replace them).
  Never save a workbook loaded that way unless that is the goal.
- **Loading strips charts/images**: openpyxl does not round-trip charts, so editing a charted
  workbook and saving drops the charts. Re-add charts after editing, or avoid re-saving charted files.
- **CSV locale traps**: always pass explicit encodings (the scripts already do) and remember
  European CSVs often use `;` delimiters and decimal commas — use `--delimiter ';'` and expect
  strings like `"12,5"` to stay strings.
- **Dates are datetimes**: Excel stores dates as serial numbers; openpyxl returns
  `datetime`/`date` objects. Dumps here emit ISO strings.
- Sheet names are capped at 31 chars and reject `[ ] : * ? / \`.
- **Chart reference** harus menunjuk sheet yang ada; menghapus sheet sumber membuat chart rusak.

## Guardrail

- Jangan pernah mengandalkan proteksi sheet untuk kerahasiaan; enkripsi file bila perlu.
- Jangan menimpa workbook input; tulis ke path baru.
- Jangan menyimpan workbook yang dibuka `data_only=True` bila formula harus dipertahankan.

## Kriteria selesai

- [ ] `xlsx_read.py --sheets` menunjukkan nama sheet, dimensi, merged range, jumlah chart
- [ ] Data dump `--json` cocok dengan sumber
- [ ] Formula terdaftar di `--formulas` dan `--recalc` dijalankan bila nilai cache penting
- [ ] Laporan `not_shifted` dari `xlsx_restructure.py` dibaca dan dicatat

## Verifikasi

- After creating: `xlsx_read.py out.xlsx --sheets` and confirm sheet
  names, dimensions, merged ranges, and chart counts match intent.
- Dump data with `--json` and compare against the source values.
- After edits: re-dump the touched range; if formulas were written,
  confirm `--formulas` lists them and that `--recalc` was applied.
- After `xlsx_restructure.py`: read its JSON report, then re-run
  `--formulas` and `--sheets` to confirm references and ranges landed
  where expected.
- For a full visual check, open in LibreOffice:
  `soffice --headless --convert-to pdf out.xlsx` and inspect the PDF.

## Sumber

- https://openpyxl.readthedocs.io/en/3.1/protection.html — peringatan bahwa proteksi hanya dasar, data tidak dienkripsi.
- https://openpyxl.readthedocs.io/en/3.1/editing_worksheets.html — `insert_rows`/`delete_cols` perilaku dasar.
- https://python-excel-automation.com/getting-started-with-python-excel-automation/working-with-excel-formulas-in-python/read-formula-results-with-openpyxl-data-only/ — kenapa `data_only=True` mengembalikan None pada file baru.

## Rujukan

- `references/procedure.md`
- `references/quick-reference.md`
- `references/restructuring.md`
