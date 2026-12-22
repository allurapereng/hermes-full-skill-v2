---
name: docx
description: "Use when creating, reading, or editing Word .docx files."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- docx
- word
- python-docx
- office
triggers:
- membuat laporan/kontrak/surat dalam format Word
- membaca teks, tabel, gaya, atau gambar .docx
- mengedit templat {{token}}, revisi, atau komentar Word
dependencies:
- python3 + python-docx
- LibreOffice (opsional, untuk PDF)
metadata:
  hermes:
    category: productivity
---

# Docx Skill

Create, read, edit, and template Microsoft Word `.docx` files with
python-docx via small CLIs. It handles text, styles, lists, tables,
images, headers/footers, `{{token}}` templating, tracked changes
(list/accept/reject), comments (list/add/delete), TOC and page-number
fields, and package health checks. It does not render documents itself
(PDF needs LibreOffice — see Converting to PDF) or edit legacy `.doc`.

## When to Use

- The user asks to generate a Word document (report, letter, contract).
- You need the text, outline, styles, or embedded images of a `.docx`.
- You must change an existing `.docx`: replace text, edit table cells,
  insert/delete paragraphs, apply styles, merge fragmented runs.
- You have a `.docx` template with `{{placeholders}}` to fill from data.
- The document has tracked changes to review, accept, or reject.
- You need to read reviewers' comments, or add/delete comments.
- A `.docx` won't open or behaves oddly and you need corruption triage.
- The document needs a table of contents or "Page X of Y" footers.
- Not for: `.doc` (legacy), `.odt`, or WYSIWYG layout work.

- Bukan untuk: `.doc` lama atau `.odt` (konversi dulu), mengedit PDF langsung (`nano-pdf`/`skills-pdf`), `.xlsx`/`.pptx` (`xlsx`/`powerpoint`), atau tata letak WYSIWYG rumit yang butuh Word asli; juga bukan untuk memanipulasi XML `.docx` dengan sed.

## Prerequisites

- Python 3.10+ with `python-docx` installed:
  `pip install python-docx` (import name is `docx`; lxml comes with it).
- Comments `add` uses the native API on python-docx >= 1.2 and an XML
  fallback on older versions — both are automatic.
- For image blocks: the image files must exist locally (PNG/JPEG).

## Alur kerja

1. **Tentukan operasi** — baca (`docx_read.py`), buat (`docx_create.py`), edit (`docx_edit.py`), templat (`docx_template.py`), revisi, atau komentar.
2. **Inspeksi dulu** untuk file yang ada: `--structure`, `--styles`, `--revisions`.
3. **Siapkan spec/values JSON** (UTF-8) untuk create/template; gaya kustom harus dideklarasikan.
4. **Jalankan skrip** di `scripts/` lewat `terminal`; tiap skrip mendukung `--help` dan mencetak JSON.
5. **Tangani revisi/komentar** hanya setelah membaca kondisi file (list → accept/reject → validate).
6. **Verifikasi** dengan `docx_read.py --text` dan `docx_validate.py` sebelum melapor.
7. **Konversi PDF** dengan LibreOffice bila tersedia; jangan mengaku bisa render PDF tanpa itu.

## How to Run

All helpers live in `scripts/` next to this file. Run them with the
`terminal` tool; each supports `--help` and prints JSON to stdout.

```bash
python scripts/docx_create.py spec.json out.docx
python scripts/docx_read.py out.docx --text
python scripts/docx_edit.py replace out.docx --find old --replace new
python scripts/docx_template.py tpl.docx values.json filled.docx
python scripts/docx_revisions.py list out.docx
python scripts/docx_comments.py list out.docx
python scripts/docx_validate.py out.docx
```

## Quick Reference

| Task | Command |
| --- | --- |
| Create from JSON spec | `docx_create.py spec.json out.docx` |
| Full text (body+tables+headers/footers) | `docx_read.py f.docx --text` |
| Heading outline + table shapes | `docx_read.py f.docx --structure` |
| Styles actually used | `docx_read.py f.docx --styles` |
| Extract embedded images | `docx_read.py f.docx --images outdir/` |
| Detect tracked changes/comments | `docx_read.py f.docx --revisions` |
| Find/replace (formatting kept) | `docx_edit.py replace f.docx --find A --replace B -o out.docx` |
| Set a table cell | `docx_edit.py set-cell f.docx --table 0 --row 1 --col 2 --text X` |
| Insert paragraph before index N | `docx_edit.py insert f.docx --index N --text X --style Normal` |
| Delete paragraph N | `docx_edit.py delete f.docx --index N` |
| Apply style to paragraph N | `docx_edit.py style f.docx --index N --style "Heading 1"` |
| Merge equal-format adjacent runs | `docx_edit.py normalize f.docx -o out.docx` |
| Insert TOC field before para N | `docx_edit.py toc f.docx --index N -o out.docx` |
| "Page X of Y" footer fields | `docx_edit.py page-numbers f.docx` |
| Fill `{{tokens}}` | `docx_template.py tpl.docx values.json out.docx --strict` |
| List revisions (id/author/date/text) | `docx_revisions.py list f.docx` |
| Accept / reject all revisions | `docx_revisions.py accept-all f.docx -o out.docx` (or `reject-all`) |
| Accept / reject one revision | `docx_revisions.py accept f.docx --id 3 -o out.docx` |
| List comments (+anchored text) | `docx_comments.py list f.docx` |
| Add comment anchored to text | `docx_comments.py add f.docx --target "phrase" --text "note" --author You` |
| Delete comment by id | `docx_comments.py delete f.docx --id 0` |
| Health-check the package | `docx_validate.py f.docx` (exit 1 on errors) |

## Perintah kunci

```bash
python3 -m pip show python-docx | head -3          # cek dependensi
python3 scripts/docx_read.py in.docx --structure   # inspeksi sebelum edit
python3 scripts/docx_edit.py normalize in.docx -o norm.docx
python3 scripts/docx_validate.py out.docx          # exit 1 bila ada error
command -v soffice || command -v libreoffice       # cek jalur PDF
soffice --headless --convert-to pdf --outdir outdir/ file.docx
```

## Converting to PDF

No script needed. When LibreOffice is installed, convert headlessly:

```bash
soffice --headless --convert-to pdf --outdir outdir/ file.docx
```

Check availability first (`command -v soffice || command -v
libreoffice`). If neither exists, tell the user PDF conversion is
unavailable in this environment rather than improvising — python-docx
cannot render PDFs, and layout fidelity requires a real renderer.

## Jebakan

- **Token terpecah antar run.** Word memecah teks jadi beberapa run; `replace` menggabungkan run yang cocok (format run pertama dipakai). Jalankan `docx_edit.py normalize` dulu.
- **Cakupan revisi.** `docx_revisions.py` menangani insertion/deletion level run; paragraph-mark, table-row, format-change, dan move hanya terdeteksi `--revisions`, bukan di-resolve otomatis.
- **Threading komentar.** `commentsExtended.xml` (balasan/resolved) diabaikan; komentar baru bersifat top-level.
- **Hasil field dihitung Word.** `toc`, `page-numbers`, `toc`/`footer_page_numbers` hanya menulis field code; teks placeholder muncul sampai dibuka di Word/LibreOffice.
- **Validasi = health check, bukan XSD.** `docx_validate.py` memeriksa zip, part, rel, magic bytes gambar, style; file bisa lolos tapi tetap bermasalah di Word.
- **Nama gaya harus ada.** Gaya yang tidak terdefinisi menaikkan `KeyError`; gaya kustom harus dideklarasikan di spec create dulu.
- **Numbered list restart.** `List Number` bergantung numbering bawaan Word; daftar terpisah bisa melanjutkan nomor.
- **`set-cell` menghapus format.** `cell.text = ...` mereset run di sel jadi polos.
- **Jangan unzip-and-sed XML.** Edit lewat skrip/python-docx; substitusi teks mentah di `document.xml` merusak file.
- Semua spec/values JSON dibaca UTF-8 eksplisit; jangan bergantung pada locale.

## Guardrail

- Jangan pernah mengedit `.docx` dengan sed/editor teks mentah; selalu lewat skrip.
- Jangan pernah mengklaim PDF terkonversi bila `soffice`/`libreoffice` tidak ada.
- Jangan pernah menyimpan file output menimpa input tanpa `-o` yang jelas; gunakan file baru.
- Jangan pernah menganggap `docx_validate.py` lolos berarti dokumen pasti tampil sempurna di Word.
- Jangan pernah mengabaikan `--strict` atau token kosong pada templat.

## Kriteria selesai

- [ ] `docx_read.py out.docx --text` menunjukkan string yang diharapkan dan string lama hilang.
- [ ] `docx_validate.py out.docx` exit 0 dengan `"ok": true`.
- [ ] Revisi/komentar: `list` mencerminkan perubahan; `--text` tidak berubah tak sengaja.
- [ ] Templat `--strict` atau `unfilled_tokens == []`.
- [ ] `--structure` menunjukkan outline heading dan bentuk tabel yang benar; `--styles` mengonfirmasi gaya kustom.

## Detail references

- `references/procedure.md` — Procedure
- `references/pitfalls.md` — Pitfalls
- `references/revisions-and-comments.md` — cakupan revisi dan komentar
- `scripts/docx_common.py` — helper bersama

## Sumber

- https://python-docx.readthedocs.io/en/latest/
- https://learn.microsoft.com/en-us/office/open-xml/open-xml-sdk
- https://pypi.org/project/python-docx/
- https://www.libreoffice.org/
