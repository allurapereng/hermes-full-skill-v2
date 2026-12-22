---
name: pdf
description: 'Use when creating, extracting or filling PDF files.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [pdf, pypdf, pdfplumber, reportlab, acroform, ocr]
triggers:
  - "generate a PDF report or invoice"
  - "extract text or tables from a PDF"
  - "fill, flatten or secure an AcroForm PDF"
  - "merge, split, stamp or OCR PDF pages"
dependencies: [reportlab-security-pdf, ocr-and-documents]
metadata:
  hermes:
    category: productivity
---

# PDF Skill

Create PDFs from structured specs, build and fill AcroForm forms (with layout linting and visual
overlays), extract text/tables/metadata, merge/split/rotate/watermark/stamp pages, export page
images, manage metadata and attachments, and encrypt/decrypt — using pypdf, reportlab, and
pdfplumber. Two absorbed capabilities live in references/ (read the matching file before those
tasks):

- **Scanned/image-only PDFs and OCR** (pymupdf fast path, marker-pdf quality path,
  `scripts/extract_pymupdf.py` + `scripts/extract_marker.py`): `references/ocr-extraction.md`
- **Editing text inside an existing PDF via natural-language prompts** (nano-pdf CLI):
  `references/nano-pdf-editing.md`

## When to Use

- Generate a report, invoice, or multi-page document as PDF.
- Build a fillable AcroForm (text/checkbox/radio/dropdown) from a JSON spec, linting the layout first.
- Pull text, tables (JSON/CSV), metadata, or form-field values out of a PDF.
- Merge, split, rotate, extract page subsets, watermark, stamp text/images at coordinates, bookmark, or compress PDFs.
- Export pages as PNGs for visual review or for OCR hand-off; set/clear document metadata; add/extract file attachments.
- Fill or flatten AcroForm forms; encrypt or decrypt with passwords.
- NOT for scanned/image-only PDFs (use `references/ocr-extraction.md`) and NOT for pixel-perfect
  HTML-to-PDF rendering (use a headless browser).

Bukan untuk: laporan bug bounty yang butuh gate bukti + screenshot (`bug-report-delivery`),
form Word/Excel (`microsoft-office`), atau deck (`powerpoint`). Untuk PDF hasil Mail merge
dengan bookmark, tetap di sini.

## Prerequisites

- Python 3.10+ with `pypdf`, `reportlab`, `pdfplumber`:
  `python -m pip install pypdf reportlab pdfplumber`
- Optional, for page rasterization (`pdf_page_image.py`, overlay rendering): `python -m pip install pypdfium2`,
  or poppler's `pdftoppm` on PATH. Scripts fall back pypdfium2 → pdftoppm and report
  `{"rendered": false, "missing": [...]}` (exit 0) when neither exists.
- Each helper script checks imports lazily and prints an install hint if a dependency is missing.

## Quick Reference

| Task | Tool | Command / API |
|---|---|---|
| Create doc (headings, tables, images) | reportlab platypus | `pdf_create.py spec.json -o out.pdf` |
| Build fillable form | reportlab acroForm | `pdf_make_form.py formspec.json -o form.pdf` |
| Lint form layout / overlay image | pure python + PIL | `pdf_form_layout.py formspec.json [--render-overlay o.png]` |
| Per-page text | pdfplumber | `pdf_read.py f.pdf --text` |
| Tables → JSON/CSV | pdfplumber | `pdf_read.py f.pdf --tables` |
| Metadata / sizes / encrypted / scanned | pypdf + pdfplumber | `pdf_read.py f.pdf --meta` |
| Merge (+ outline) | pypdf | `pdf_merge.py a.pdf b.pdf -o m.pdf` |
| Split / extract / rotate | pypdf | `pdf_split.py f.pdf --pages 2-5 --rotate 90` |
| List / fill / flatten form | pypdf | `pdf_read.py --fields`, `pdf_fill_form.py` |
| Encrypt / decrypt (AES-256) | pypdf | `pdf_secure.py --encrypt/--decrypt` |
| Watermark / stamp PDF page | pypdf | `pdf_watermark.py f.pdf --stamp w.pdf` |
| Stamp text/image at coordinates | reportlab + pypdf | `pdf_stamp.py f.pdf --text "Sign here" --x 400 --y 60` |
| Pages → PNG (review / OCR hand-off) | pypdfium2 or pdftoppm | `pdf_page_image.py f.pdf --pages 1-3 --out-dir imgs/` |
| Set/clear metadata, attachments | pypdf | `pdf_meta.py --set-meta / --attach / --extract-attachments` |
| Compress content streams | pypdf | `pdf_split.py f.pdf --pages 1-N --compress` |

## Langkah kerja

1. Tentukan tugas: buat, baca, isi form, gabung, atau amankan.
2. Pilih helper dari Quick Reference; jalankan `--help` bila flag belum jelas.
3. Untuk form: lint layout → render overlay → ulang sampai bersih → build.
4. Verifikasi dengan `pdf_read.py --meta` / `--fields` dan render halaman yang diubah.
5. Kirim path output; jangan menimpa input.

## Api yang dipakai (fakta dari dokumentasi)

```python
from pypdf import PdfReader, PdfWriter

reader = PdfReader("form.pdf")
writer = PdfWriter()
writer.append(reader)
writer.update_page_form_field_values(
    writer.pages[0],
    {"fieldname": "some filled in text"},
    auto_regenerate=False,   # hindari dialog "save changes"
    flatten=True,            # konten field jadi konten PDF biasa
)
writer.remove_annotations(subtypes="/Widget")   # buang field setelah flatten
writer.write("out-filled-form.pdf")
```

- `reader.get_fields()` untuk semua field; `get_form_text_fields()` hanya teks.
- **Flatten butuh dua langkah**: `flatten=True` di `update_page_form_field_values`, lalu
  `remove_annotations(subtypes="/Widget")` agar benar-benar tanpa field.
- pdfplumber: `page.extract_tables()` per halaman mengembalikan list baris; tiap sel string atau
  `None` (sel gabungan). Tabel tanpa garis butuh `table_settings` (`references/forms.md` dan
  dokumen table_settings).
- reportlab: `Table`/`LongTable` adalah `Flowable`; sel bisa string atau `Flowable`; gaya lewat
  `TableStyle`. Dokumen dibangun dengan `SimpleDocTemplate` + `story` berisi Paragraph/Table/Image.

## Verifikasi

- After create/merge/split: `pdf_read.py out.pdf --meta` — confirm `page_count`, and per-page
  `rotation` when you rotated.
- After extraction: check the JSON is non-empty and spot-check a known string or cell.
- Form design loop: `pdf_form_layout.py spec.json` must exit 0; then `--render-overlay boxes.png --pdf form.pdf`
  and review the PNG with `vision_analyze` (red = entry boxes with field names, blue = label boxes)
  asking about overlaps, misalignment, and labels detached from their fields. Iterate spec → lint → overlay until clean.
- After building a form: `pdf_read.py form.pdf --fields` lists every spec field with the right type and options.
- After form fill: `pdf_read.py filled.pdf --fields` and compare values (exact match, including non-ASCII).
- After stamping: re-extract text (pypdf for rotated stamps) or render the page with
  `pdf_page_image.py` and inspect with `vision_analyze`.
- After metadata/attachment edits: `pdf_read.py --meta` / `pdf_meta.py --list-attachments`, and
  re-extract an attachment to byte-compare.
- After encrypt: `--meta` shows `"encrypted": true` and opening without a password fails; after
  decrypt, text extraction matches the original.
- For anything visual (watermarks, flattened forms), render and inspect with `vision_analyze`.
- Jalankan `scripts/_raster.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Pitfalls

- **Field terisi tapi PDF tetap meminta "save changes"** — `auto_regenerate` default `True`;
  selalu set `False`.
- **Form "flatten" masih punya field** — `flatten=True` saja tidak cukup; panggil
  `remove_annotations(subtypes="/Widget")`.
- **pdfplumber mengembalikan sel `None`** — itu sel gabungan, bukan error; normalisasi sebelum
  menulis CSV.
- **Tabel tanpa garis tidak terdeteksi** — atur `table_settings` (strategi text/vertical).
- **Hanya halaman pertama yang di-rotate** — iterasi `pages` dan set `page.rotation` per halaman.
- **Memory besar** untuk PDF ratusan halaman — proses per halaman, jangan menahan semua gambar.

## Guardrail

- Jangan pernah menimpa PDF input; tulis output baru (atau `--out`).
- Jangan memakai OCR untuk PDF bertext layer; buang waktu dan bisa mengubah isi.
- Jangan menganggap visual benar tanpa render + `vision_analyze`.

## Kriteria selesai

- [ ] `pdf_read.py --meta` menunjukkan page_count/rotation sesuai
- [ ] Ekstraksi terisi dan cocok dengan string/sel yang diketahui
- [ ] Form: `--fields` cocok, flatten tidak menyisakan widget
- [ ] Visual dirender dan diperiksa bila ada watermark/stamp/form

## Sumber

- https://pypdf.readthedocs.io/en/stable/user/forms.html — get_fields, update_page_form_field_values, auto_regenerate, flatten, remove_annotations.
- https://pdfplumber.dev/tables/ — extract_tables per halaman, sel None, table_settings untuk tabel tanpa garis.
- https://docs.reportlab.com/reportlab/userguide/ch7_tables/ — Table/LongTable sebagai Flowable, sel string/Flowable, TableStyle.
- https://docs.reportlab.com/reportlab/userguide/ch5_platypus/ — SimpleDocTemplate, story, flowables.

## Detail references

- `references/pitfalls.md` — Pitfalls
- `references/procedure.md` — Procedure
- `references/how-to-run.md` — How to Run
- `references/forms.md` — AcroForm dan table settings
