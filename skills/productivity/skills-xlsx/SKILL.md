---
name: skills-xlsx
description: 'Use when recalculating xlsx formulas with recalc.py.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [xlsx, openpyxl, recalc, libreoffice, formulas]
triggers:
  - "xlsx berisi formula perlu dihitung ulang"
  - "recalc.py / data_only membaca None"
  - "workbook openpyxl tidak punya cached value"
dependencies:
  - Python 3 + openpyxl
  - LibreOffice (soffice) untuk scripts/recalc.py
  - scripts/recalc.py (timeout default 30 detik)
metadata:
  hermes:
    category: productivity
---

# xlsx: recalc & formula survival

`openpyxl` menulis formula sebagai string dan **tidak menghitung apa pun**. Nilai baru
ada setelah ada mesin kalkulasi yang menghitung: di sini `scripts/recalc.py`, yang
memakai LibreOffice dan menulis ulang berkas di tempat.

## When to use

- Menulis workbook dengan formula lalu harus membuka dengan nilai terisi (bukan `None`).
- Membaca hasil formula yang tersimpan (`data_only=True`) dan perlu memastikan nilainya tidak basi.
- Mengedit workbook yang harus **mempertahankan** formula, bukan menggantinya jadi angka.

Bukan untuk: membuat/membaca/mengedit xlsx tingkat tinggi dengan helper siap pakai -> `xlsx`; dokumen Word -> `docx`/`skills-docx`; presentasi -> `ppt`/`pptx`.

## Langkah kerja

1. Tulis dengan openpyxl memakai formula asli (mis. `ws["B10"] = "=SUM(B2:B9)"`), bukan total hasil Python.
2. Wajib recalc bila ada formula: `python scripts/recalc.py output.xlsx [timeout_detik]`
   (default 30). Baca JSON keluarannya: `status`, `total_errors`, `total_formulas`.
3. Baca dua kali untuk inspeksi:
   `load_workbook(f, data_only=False)` -> formula; `data_only=True` -> nilai cached.
   Nilai `None` setelah recalc berarti belum terhitung atau memang kosong.
4. Simpan hanya dari workbook `data_only=False`. Menyimpan workbook `data_only=True`
   menghapus semua formula dan menggantinya literal.
5. Cek hasil: `total_errors == 0`, `total_formulas` sesuai jumlah formula yang ditulis,
   dan nilai cached bukan `None` untuk sel yang seharusnya berisi.

## Contoh

```python
from openpyxl import load_workbook
fb = load_workbook("model.xlsx", data_only=False)
vb = load_workbook("model.xlsx", data_only=True)
try:
    print("formula:", fb["Model"]["B10"].value)   # '=SUM(B2:B9)'
    print("cached :", vb["Model"]["B10"].value)   # 1234
finally:
    fb.close(); vb.close()
```

```bash
python scripts/recalc.py output.xlsx 60
# {"status":"success","total_errors":0,"total_formulas":5,...}
```

## Edge case

- **Excel What-If Data Table**: `recalc.py` melaporkan `success` tetapi tabelnya ditulis ulang menjadi formula `TABLE(...)` per sel dan record data-table hilang (issues anthropics/skills #2154). Kalau workbook punya Data Table, gambar ulang dari salinan asli setelah recalc dan bandingkan; jangan percaya status saja.
- **`.xlsm`**: tanpa `keep_vba=True` makro hilang saat dibuka/di-simpan.
- **Merged cell**: hanya anchor (kiri-atas) yang bisa ditulis; sel lain `MergedCell` read-only.
- **Nama sheet dengan spasi** harus dikutip di referensi lintas-sheet: `='Assumptions Inputs'!$B$5`.
- **Format angka** tidak diwarisi: tanggal perlu `number_format` sendiri atau tampil `45337`, 30% tampil `0.3`.
- **Sheet name/header persis** seperti permintaan user; jangan mengganti nama tab.
- **Macro/rich text**: teks sebagian bold/italic butuh `load_workbook(rich_text=True)`.
- **Chart DateAxis**: `chart.y_axis.crossAx = 500` untuk mencegah Excel minta repair.

## Guardrail

- Bekerja di salinan; jangan pernah menyimpan tampilan `data_only=True` menimpa berkas asli.
- Jangan menyerahkan workbook yang masih `None` di sel berformula; recalc dan verifikasi ulang.
- Jangan menganggap "success" sebagai bukti: cocokkan jumlah formula dan nilai cached.
- Jangan memakai `scripts/recalc.py` pada berkas yang sedang dibuka aplikasi lain (lock/rename).

## Kriteria selesai

- `scripts/recalc.py` exit 0, `status=success`, `total_errors=0`.
- Dua kali load: formula masih ada (`data_only=False`) dan nilai cached terisi (`data_only=True`) untuk sel yang diharapkan.
- Jumlah formula cocok dengan yang ditulis; tidak ada `None` tak terduga.
- Bila ada Data Table, keberadaannya dicek ulang dan dicatat bila berubah.

## Sumber

- https://github.com/anthropics/skills/issues/2154 (dibuka 2026-12-21) — recalc.py sukses tapi Data Table ditulis ulang sebagai `TABLE()`; repro satu- dan dua-input.
- https://benshort.com/notes/distinguish-excel-formulas-from-cached-results/ (dibuka 2026-12-21) — openpyxl tidak menghitung; `data_only=True` bisa basi/`None`; jangan simpan tampilan value-only.
- https://github.com/anthropics/skills/blob/main/skills/xlsx/scripts/recalc.py (terlihat di hasil pencarian, 2026-12-21).
