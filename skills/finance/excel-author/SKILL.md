---
name: excel-author
description: "Use when building auditable workbooks via openpyxl."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [finance, excel, openpyxl, audit, recalc, conventions]
triggers: ["bangun workbook xlsx dari python", "model keuangan headless", "recalc xlsx sebelum kirim", "warna biru hitam hijau sel", "audit workbook formula"]
dependencies: []
metadata:
  hermes:
    category: finance
---

# excel-author

## When to Use

- Membuat `.xlsx` dari Python (openpyxl) untuk model keuangan yang harus bisa diaudit
  orang lain: biru = input, hitam = rumus, hijau = link antar sheet.
- Butuh konvensi model banker-grade (formula di atas hardcode, named range,
  sensitivity table, checks page) tanpa Excel hidup.
- "Recalc xlsx sebelum kirim" / memastikan `data_only=True` mengembalikan angka.

**Bukan untuk:** dashboard interaktif/BI (→ tool BI); sesi Excel hidup dengan Office MCP
(→ kendali workbook user); ekspor tabel murni tanpa rumus (`csv`/`pandas.to_excel`);
model 3 laporan/DCF/LBO (→ `3-statement-model`, `dcf-model`, `lbo-model`); presentasi
(→ `pptx-author`).

## Output contract

- Tulis ke `./out/<name>.xlsx`; buat `./out/` bila belum ada.
- Kembalikan path relatif di pesan akhir.
- Satu model logis per file; jangan append ke workbook yang ada tanpa diminta.

## Setup

```bash
pip install "openpyxl>=3.0"   # teruji 3.1.5 di host ini
which libreoffice || echo "TIDAK ADA LibreOffice: recalc.py akan exit 1"
```

## Skeleton: typical financial model

```python
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.comments import Comment
from pathlib import Path

BLUE, BLACK, GREEN = Font(color="0000FF"), Font(color="000000"), Font(color="006100")
HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
HEADER_FONT = Font(color="FFFFFF", bold=True)

wb = Workbook()
inp = wb.active; inp.title = "Inputs"
inp["A1"] = "MARKET DATA & KEY INPUTS"; inp["A1"].font = HEADER_FONT
inp["A1"].fill = HEADER_FILL; inp.merge_cells("A1:C1")
inp["B3"], inp["C3"] = "Revenue FY2024", 1_250_000_000
inp["C3"].font = BLUE
inp["C3"].comment = Comment("Source: 10-K FY2024 p.47", "model")

calc = wb.create_sheet("DCF")
calc["B2"] = "Projected Revenue"
calc["C2"] = "=Inputs!C3*(1+Inputs!C4)"      # rumus, hitam

chk = wb.create_sheet("Checks")
chk["A2"], chk["B2"] = "BS balances", "=ABS(BS!D20-BS!D21-BS!D22)<0.01"

Path("./out").mkdir(exist_ok=True)
wb.save("./out/model.xlsx")
```

## Section headers with merged cells

openpyxl quirk: saat merge, isi nilai di sel kiri-atas lalu gaya seluruh rentang.

```python
ws["A7"] = "CASH FLOW PROJECTION"
ws["A7"].font = HEADER_FONT
ws.merge_cells("A7:H7")
for col in range(1, 9):   # A..H
    ws.cell(row=7, column=col).fill = HEADER_FILL
```

## Recalculating before delivery

openpyxl **tidak menghitung** formula; ia hanya menulis string. `load_workbook(...,
data_only=True)` mengembalikan nilai terakhir yang disimpan penghitung (Excel/LibreOffice)
atau `None` bila belum pernah dihitung. Jadi pipeline headless wajib recalc eksplisit:

```bash
# LibreOffice headless
libreoffice --headless --calc --convert-to xlsx ./out/model.xlsx --outdir ./out/
# atau helper skill ini
python scripts/recalc.py ./out/model.xlsx 60
```

Terverifikasi 2026-12-21 di host ini: **LibreOffice tidak terpasang** → `recalc.py`
mengembalikan `{"status":"error","error":"libreoffice not found on PATH"}` dan exit 1;
`data_only=True` memberi `None`. Alternatif tanpa LibreOffice — pakai library `formulas`:

```python
import formulas
xl = formulas.ExcelModel().loads("out/model.xlsx").finish()
sol = xl.calculate()   # {'[model.xlsx]DCF'!C2': ...}
```
(teruji: `A3 = A1+A2` → 5.0). Pilih satu jalur, laporkan mana yang dipakai.

## Model layout planning

Sebelum menulis rumus: (1) tetapkan posisi baris semua seksi, (2) tulis semua header &
label, (3) tulis divider/baris kosong, (4) baru tulis rumus. Ini mencegah pergeseran
referensi saat baris header disisipkan setelah rumus ada.

## Verify step-by-step with the user

Untuk model besar (DCF, 3-statement, LBO), tunjukkan artefak antara: setelah Inputs →
konfirmasi input; setelah proyeksi revenue → konfirmasi top line; setelah FCF/WACC →
konfirmasi; setelah valuation → konfirmasi equity bridge; baru sensitivity tables.

## When NOT to use this skill

- User sedang di Excel hidup dengan Office MCP — kendalikan workbook mereka.
- Ekspor tabel murni tanpa rumus — `csv`/`pandas.to_excel` lebih sederhana.
- Dashboard/chart interaktif berat — pakai tool BI.

## Edge case

- **Formula belum dihitung** → semua `data_only` `None`; jangan menyerahkan file
  seolah berisi angka.
- **Sheet name dengan spasi** → kutip di rumus: `='My Sheet'!A1`.
- **Circular reference** (mis. interest on average debt) → LibreOffice/Excel perlu
  iterative calculation; di openpyxl tidak ada; tandai dan hindari.
- **Baris/kolom tersembunyi atau sheet tersembunyi** → checks yang "lulus" bisa jadi
  tidak terlihat; pastikan checks page terlihat.
- **Formula lintas workbook** → jangan; semua dalam satu file.
- **Angka besar/format lokal** → set `number_format` eksplisit; koma desimal beda lokal.
- **File dikunci/dibuka user** → `PermissionError`; tulis nama lain dan laporkan.

## Guardrail

- Jangan menaruh hardcode di sel rumus; jangan "membetulkan" checks dengan mengubah
  ambang.
- Jangan klaim "sudah direcalc" tanpa keluaran alat; laporkan exit code.
- Input biru harus punya sumber (komentar sel / sel keterangan); `[UNSOURCED]` terlihat.
- Jangan menghapus sheet/baris yang tidak diminta.

## Kriteria selesai

- File ada di `./out/`, bisa dibuka `load_workbook`, formula/angka sesuai permintaan.
- Recalc dijalankan (LibreOffice, `formulas`, atau catatan eksplisit bila tak ada).
- Checks page PASS; daftar asumsi & `[UNSOURCED]` dilaporkan.

## Sumber

- https://openpyxl.readthedocs.io/en/stable/tutorial.html — openpyxl tidak menghitung formula
- https://openpyxl.readthedocs.io/en/stable/api/openpyxl.reader.excel.html — `data_only`, `read_only`
- https://help.libreoffice.org/latest/en-US/text/shared/guide/start_parameters.html — `--headless --convert-to`
- https://formulas.readthedocs.io/en/latest/ — mesin hitung alternatif tanpa Excel
- https://github.com/anthropics/financial-services — asal konvensi (Apache-2.0)

## Detail references

- `references/core-conventions-non-negotiable.md` — konvensi inti
- `references/sensitivity-tables.md` — tabel sensitivitas
- `scripts/recalc.py` — recalc via LibreOffice (exit 1 bila tidak ada)
