---
name: powerpoint
description: 'Use when python-pptx builds or edits a slide deck.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [pptx, python-pptx, slides, charts, notes]
triggers:
  - "build a pitch deck from a JSON spec"
  - "extract text, notes, tables or chart data from a deck"
  - "replace text, chart data or images in an existing .pptx"
  - "create an on-brand deck from a company template"
dependencies: [microsoft-office, pptx, pdf]
metadata:
  hermes:
    category: productivity
---

# Powerpoint Skill

Create, inspect, and edit PowerPoint (.pptx) presentations using the
python-pptx library. Five helper scripts cover deck creation from a JSON
spec, structured read-back, in-place edits, template-driven brand decks,
and slide rendering — all offline, no PowerPoint installation required.

## When to Use

- The user asks to build a slide deck, report presentation, or pitch deck.
- You need to extract text, notes, tables, chart data, or images from a
  .pptx someone shared.
- You need to update an existing deck: replace text, refresh or patch
  chart data, swap a logo, duplicate/remove/reorder slides, set
  backgrounds, footers, hyperlinks, or speaker notes.
- You must produce an on-brand deck from a company .pptx template.
- Do NOT use this for .ppt (legacy binary) files — convert them first with
  `soffice --convert-to pptx old.ppt` if LibreOffice is available.

Bukan untuk: edit XML slide/layout atau `.potx` di level paket (`pptx`), satu pass yang juga
menghasilkan docx/xlsx (`microsoft-office`), atau dokumen PDF (`pdf`).

## Prerequisites

- Python 3.10+ with `python-pptx` installed
  (`pip install python-pptx`).
- Optional: LibreOffice (`soffice`) plus poppler (`pdftoppm` or
  `pdftocairo`) for rendering slides to PNGs and for PDF export.
  `pptx_render.py` detects both with `shutil.which` and degrades
  gracefully (reports `{"rendered": false, "missing": [...]}`, exit 0)
  when absent — all create/read/edit operations work without them.
- Check availability via `terminal`:
  `python -c "import pptx; print(pptx.__version__)"` and `which soffice pdftoppm`.

## How to Run

All scripts live in `scripts/`, take `--help`, print JSON to stdout, and
exit non-zero on failure. Run them with `terminal`:

```bash
python scripts/pptx_create.py deck.json out.pptx
python scripts/pptx_read.py deck.pptx --outline      # full JSON outline
python scripts/pptx_read.py deck.pptx --notes        # speaker notes
python scripts/pptx_read.py deck.pptx --images ./img # export pictures
python scripts/pptx_edit.py deck.pptx --replace-text "Old Corp" "New Corp"
python scripts/pptx_edit.py deck.pptx --chart-data update.json
python scripts/pptx_edit.py deck.pptx --duplicate-slide 2
python scripts/pptx_edit.py deck.pptx --remove-slide 3 --move-slide 2 0
python scripts/pptx_from_template.py brand.pptx out.pptx --values vals.json
python scripts/pptx_render.py deck.pptx --outdir ./render  # slide PNGs
```

Author JSON specs with `write_file`; inspect script output and generated
JSON with `read_file`.

## Quick Reference

| Task | Command |
|---|---|
| New deck from spec | `pptx_create.py spec.json out.pptx` |
| 16:9 vs 4:3 | `"slide_size": "16:9"` or `"4:3"` in the spec |
| Outline as JSON | `pptx_read.py deck.pptx --outline` |
| Export images | `pptx_read.py deck.pptx --images DIR` |
| Replace text | `pptx_edit.py deck.pptx --replace-text OLD NEW` |
| Replace chart data | `pptx_edit.py deck.pptx --chart-data spec.json` |
| Patch one series | same flag, spec with `"ops"` (see below) |
| Swap picture | `pptx_edit.py deck.pptx --swap-image N NAME new.png` |
| Duplicate slide | `pptx_edit.py deck.pptx --duplicate-slide N` |
| Remove slide | `pptx_edit.py deck.pptx --remove-slide N` |
| Reorder slide | `pptx_edit.py deck.pptx --move-slide FROM TO` |
| Slide background | `pptx_edit.py deck.pptx --set-background N RRGGBB` |
| Hyperlink runs | `pptx_edit.py deck.pptx --hyperlink N TEXT URL` |
| Slide number on | `pptx_edit.py deck.pptx --enable-slide-number N` |
| Footer text | `pptx_edit.py deck.pptx --set-footer N TEXT` |
| Set notes | `pptx_edit.py deck.pptx --set-notes N TEXT` |
| Append notes | `pptx_edit.py deck.pptx --append-notes N TEXT` |
| Fill template | `pptx_from_template.py tpl.pptx out.pptx --values v.json` |
| Render slide PNGs | `pptx_render.py deck.pptx --outdir DIR` |

## API python-pptx yang relevan

- **Notes**: `slide.has_notes_slide` memeriksa ada/tidak; `slide.notes_slide.notes_text_frame.text = "..."`
  membuat notes slide (dan notes master bila belum ada) pada pemanggilan pertama.
- **Chart**: `chart.replace_data(ChartData(...))` untuk mengganti seluruh workbook data;
  patch satu seri berarti menulis ulang nilai seri lalu membiarkan python-pptx menulis ulang
  cache. `chart.has_title`, `chart.chart_title.text_frame.text` untuk judul.
- **Duplikasi slide**: tidak ada API native. Buat slide dari layout, `copy.deepcopy` elemen shape
  ke `shapes._spTree`, lalu salin relasi (kecuali `notesSlide`) — atau pakai `--duplicate-slide`.
- **Placeholder**: isi lewat `slide.placeholders[i].text_frame.text`; placeholder index tidak
  selalu sama dengan urutan visual.

## Converting to PDF

If LibreOffice is installed, export the finished deck to PDF directly:

```bash
soffice --headless --convert-to pdf --outdir ./out deck.pptx
```

The output lands at `./out/deck.pdf`. Fonts not installed on the host are
substituted, so render-verify (Procedure step 5) before shipping the PDF.
There is no offline pure-Python .pptx→PDF path; if `soffice` is absent,
say so rather than approximating.

## Pitfalls

- **Deck rusak setelah duplikasi slide** — biasanya relasi tidak disalin atau `notesSlide` ikut
  disalin. Salin relasi selain notes, dan jangan pakai `add_slide` layout yang salah.
- **Chart tampak kosong** — data cache tidak ikut tertulis; buka lagi dengan `--outline` dan cek
  nilai seri.
- **Teks tidak ditemukan saat replace** — teks terpecah antar run; helper menggabungkan run
  berformat sama, tetapi kecocokan lintas format memakai format run pertama.
- **Render PNG tidak ada** — `pptx_render.py` melaporkan `{"rendered": false, "missing": [...]}`;
  jangan anggap gagal, verifikasi lewat outline.

## Guardrail

- Jangan menimpa file input; selalu tulis ke path output baru.
- Jangan mengklaim slide terlihat benar tanpa render + `vision_analyze` (atau outline bila
  LibreOffice tidak ada).
- Jangan memakai `.ppt` sebagai input; konversi dulu.

## Kriteria selesai

- [ ] `pptx_read.py OUT.pptx --outline` cocok dengan maksud (jumlah slide, teks, tabel, notes, chart)
- [ ] Gambar yang dimaksud ada (`--images DIR` + cek ukuran file)
- [ ] Render tiap slide dan tinjau bila alat tersedia
- [ ] Path output disebut ke user

## Verifikasi

1. After any create/edit, run `pptx_read.py OUT.pptx --outline` and check
   slide count, texts, tables, notes, and chart values match intent.
2. `--images DIR` then file-size check confirms pictures embedded.
3. Render every slide with `pptx_render.py deck.pptx --outdir ./render`
   and review each PNG with `vision_analyze` — this catches overlapping
   shapes, truncated text, and color problems the outline cannot. If the
   render tools are missing, the script says so; rely on the outline.
4. The bundled test suite is the full contract:
   `python -m pytest tests/ -q` (requires python-pptx + pytest).
- Jalankan `scripts/pptx_create.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.

## Sumber

- https://python-pptx.readthedocs.io/en/latest/user/notes.html — `has_notes_slide`, `notes_slide.notes_text_frame`.
- https://python-pptx.readthedocs.io/en/stable/dev/analysis/cht-chart-data.html — ChartData dan penggantian data chart.
- https://stackoverflow.com/questions/50866634/how-to-copy-a-slide-with-python-pptx — duplikasi slide tanpa API native.

## Detail references

- `references/procedure.md` — Procedure
- `references/pitfalls.md` — Pitfalls
