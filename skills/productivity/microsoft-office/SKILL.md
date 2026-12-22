---
name: microsoft-office
description: 'Use when one pass builds docx, pptx and xlsx outputs.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [docx, pptx, xlsx, python-docx, openpyxl]
triggers:
  - "one request needs Word, PowerPoint and Excel outputs"
  - "build a report pack: docx + xlsx + deck"
  - "fill tokens across formats from one JSON values file"
  - "read back mixed Office files in one script"
dependencies: [docx, powerpoint, xlsx, pptx, pdf]
metadata:
  hermes:
    category: productivity
---

# Microsoft Office Skill

Create, read, edit, and template Word (`.docx`), PowerPoint (`.pptx`), and
Excel (`.xlsx`, `.csv`) files offline with small Python CLIs built on
python-docx, python-pptx, and openpyxl. Office itself is never needed. It does
not open legacy binary formats (`.doc`, `.ppt`, `.xls`) and does not render
pages without LibreOffice.

## When to Use

- Satu permintaan menghasilkan beberapa format sekaligus (mis. laporan `.docx` + data `.xlsx` +
  ringkasan `.pptx`, atau mengisi nilai yang sama ke ketiganya).
- Perlu alur baca balik lintas-format untuk auditar paket dokumen.
- Bukan untuk pekerjaan satu format yang butuh flag mendalam: deck via python-pptx → `powerpoint`;
  edit XML `.pptx`/`.potx` → `pptx`; Word panjang → `docx`; workbook berat → `xlsx`.
- Bukan untuk `.odt`/`.odp`/`.ods`, atau WYSIWYG layout work.

Pick the format, then read its reference with `skill_view` before working:

| File | Reference | Typical asks |
| --- | --- | --- |
| `.docx` | `references/word.md` | reports, letters, contracts, `{{token}}` templates, tracked changes, comments |
| `.pptx` | `references/powerpoint.md` | pitch decks, brand-template decks, chart refreshes, speaker notes, slide PNGs |
| `.xlsx`, `.csv` | `references/excel.md` | styled multi-sheet workbooks, formulas, charts, CSV conversion, row/column restructures |

Deeper notes: `references/revisions-and-comments.md` (Word review markup) and
`references/restructuring.md` (Excel reference shifting).

- Not for `.doc`/`.ppt`/`.xls`: convert first with
  `soffice --headless --convert-to docx|pptx|xlsx old-file` when LibreOffice is installed.
- Not for `.odt`/`.odp`/`.ods`, or WYSIWYG layout work.

Bukan untuk: edit XML mentah slide (`pptx`), form/OCR PDF (`pdf`), atau laporan serah-terima
klien yang formatnya sudah ditentukan (`redteam-report-template`).

## How to Run

Every helper lives in `scripts/`, is an argparse CLI with `--help`, prints
JSON to stdout, and exits non-zero on failure. Run them with `terminal` from
the skill directory. Author JSON specs with `write_file`; read results with
`read_file` or straight from stdout.

```bash
PY=python3   # or the interpreter with python-docx / python-pptx / openpyxl
"$PY" scripts/docx_create.py spec.json out.docx
"$PY" scripts/pptx_create.py deck.json out.pptx
"$PY" scripts/xlsx_create.py spec.json report.xlsx
```

## Quick Reference

| Task | Word | PowerPoint | Excel |
| --- | --- | --- | --- |
| Create from JSON spec | `docx_create.py` | `pptx_create.py` | `xlsx_create.py`, `csv_to_xlsx.py` |
| Read back | `docx_read.py --text/--structure` | `pptx_read.py --outline` | `xlsx_read.py --sheets/--json` |
| Edit | `docx_edit.py` | `pptx_edit.py` | `xlsx_edit.py`, `xlsx_restructure.py` |
| Fill a template | `docx_template.py` | `pptx_from_template.py` | — |
| Review / check | `docx_revisions.py`, `docx_comments.py`, `docx_validate.py` | `pptx_render.py` (slide PNGs) | `xlsx_recalc.py`, `xlsx_to_csv.py` |

The per-format reference has the full flag table.

## Procedure

1. Identify the format from the file extension or the ask, and load its
   reference (`skill_view` with `file_path=references/<format>.md`).
2. Set `PY` with the Prerequisites block once per session.
3. Create, edit, or read with that format's helpers; pass an output path to
   keep the original whenever the helper supports one.
4. Verify the result as the reference's Verification section says, then give
   the user the exact output path.
5. Untuk paket multi-format: pakai satu `values.json` dan satu spec per format, lalu verifikasi
   ketiganya sebelum menyebut selesai.

## Catatan API yang sering menggigit

- **python-docx styles**: paragraf mewarisi format dari style hierarchy — dokumen → style
  turunan → style paragraf itu sendiri, lalu run. Mengubah atribut di level yang salah tidak
  terlihat di output; pilih style yang tepat (`references/word.md`).
- **Tracked changes**: python-docx belum punya API native untuk `w:ins`/`w:del`. Sel reverifikasi
  memakai `docx_revisions.py` (berbasis lxml); teks yang dihapus harus memakai `w:delText`, bukan
  `w:t`, atau Word akan menolak "Reject" dan menganggap dokumen rusak.
- **openpyxl charts**: chart dibuat dari `Reference` lalu `add_chart(chart, "Sheet1!A1")`;
  openpyxl tidak menghitung formula dan tidak mempertahankan chart saat round-trip penuh.

## Converting to PDF

When LibreOffice is installed, convert headlessly:

```bash
soffice --headless --convert-to pdf --outdir out/ file.docx   # also .pptx, .xlsx
soffice --headless --convert-to csv --outdir out/ report.xlsx # first sheet only
```

Check first with `command -v soffice || command -v libreoffice`. Fonts not on
the host are substituted, so render-check decks before shipping. There is no
pure-Python path to PDF for any of these formats: if `soffice` is missing, say
so rather than approximating. For other sheets use
`xlsx_to_csv.py --sheet NAME`.

## Pitfalls

- **Never unzip-and-edit the XML.** These files are zip packages; raw text
  substitution corrupts them. Edit through the helpers (or the libraries) and
  use `patch`/`write_file` only for JSON inputs. Pengecualian: revisi/komentar
  Word dilakukan lewat `docx_revisions.py`/`docx_comments.py` yang menulis
  elemen OOXML dengan lxml, bukan substitusi teks.
- **Text is split into runs.** Word and PowerPoint fragment text at edit
  boundaries; the replace helpers merge equal-format runs first, but a match
  across differently formatted runs takes the first run's formatting.
- **Nothing computes fields or formulas.** Word TOC/page fields and Excel
  formulas are filled in by the office app on open (or by `xlsx_recalc.py`).
- **Encoding.** Write specs as UTF-8; the helpers read UTF-8 explicitly.
- Format-specific traps are in each reference.

## Guardrail

- Jangan pernah mengklaim file valid sebelum `docx_validate.py` / `pptx_read.py` / `xlsx_read.py`
  membaca ulang output.
- Jangan menimpa file input user; selalu beri `--out` / path output baru.
- Jangan memakai `soffice` untuk mengonversi dan meninggalkan file sementara di direktori user.

## Kriteria selesai

- [ ] Setiap output dibaca ulang oleh helper formatnya dan isinya cocok
- [ ] `docx_validate.py` exit 0 bila ada revisi/komentar
- [ ] Deck dibuka dengan `pptx_render.py` bila LibreOffice tersedia
- [ ] Path output disebut ke user

## Verifikasi

- Re-read every output with the format's read helper and check the expected
  content is there and the old content is gone.
- Word: `docx_validate.py out.docx` exits 0 after revision, comment, or field
  surgery.
- PowerPoint: render with `pptx_render.py` and check each PNG with
  `vision_analyze` when the render tools exist.
- Excel: `xlsx_read.py --formulas` lists written formulas; run
  `xlsx_recalc.py` when cached values matter.
- The bundled tests are the full contract:
  `"$PY" -m pytest tests/ -q` (needs pytest in that interpreter).
- Jalankan `scripts/csv_to_xlsx.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.

## Sumber

- https://python-docx.readthedocs.io/en/latest/user/styles-understanding.html — hierarki style Word.
- https://www.vaquill.ai/engineering/word-tracked-changes-in-python — `w:ins`/`w:del` dan jebakan `w:delText`.
- https://openpyxl.readthedocs.io/en/3.1/charts/line.html — pembuatan line chart via Reference.

## Detail references

- `scripts/docx_common.py` — helper python-docx bersama untuk alur Word
