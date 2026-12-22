---
name: reportlab-security-pdf
description: "Use when building reportlab PDFs for bug bounty."
vendor: impor
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [reportlab, pdf, bug-bounty, poc, platypus, disclosure]
triggers:
  - "bikin PDF laporan bug bounty dengan reportlab"
  - "PDF PoC dilampirkan ke draft email"
  - "atl/style: platypus, Page X of Y, geometry check"
  - "1 temuan 1 PDF 1 draft email"
dependencies: [python3, reportlab, screenshot PoC, pemeriksa geometri laporan]
metadata:
  hermes:
    category: business
---

# Reportlab Security PDF Generation

PDF bukti untuk laporan keamanan: satu temuan per PDF, terformat, terbaca, dan diverifikasi
geometrinya.

## When to use

- Menghasilkan PDF laporan/PoC bug bounty dari satu temuan.
- Melampirkan PDF ke draft email/portal disclosure (satu temuan satu draft satu PDF).
- Membangun ulang generator (att_style.py + att_f1.py) untuk engagement multi-finding.
- Memeriksa layout mepet/overlap, page numbering, atau screenshot yang kebesaran.

**Bukan untuk:** dokumen umum/nota/surat (`pdf`, `docx`); deck (`pptx`); laporan teks tanpa
visual (cukup Markdown); mengirim email sendiri (`email/*` atau gateway).

## RULE 0 (operator-mandated, applies to every disclosure deliverable)

**1 finding = 1 draft e-mail (its own thread/subject) + 1 PDF PoC ATTACHED to that
draft. Never combine two findings into one draft or one PDF, even when they share a
target or a root cause.** A combined draft is a rejected deliverable — the operator
has said this twice, verbatim: *"1 draft 1 temuan ... lengkapi dgn pdf poc"* and
*"kan sy udh blg 1 draft 1 email 1 poc"*. Build the pipeline so the rule is
structural: one findings store → a loop that emits one attachment + one draft per
entry, never a "tidy" bundle. Validate every finding 3x BEFORE drafting. Then keep
going — a new finding gets its own draft + its own PDF immediately, and the deepdive
continues until the surface is exhausted.

**The "secondary observation" trap — this is how the merge actually happens.** The rule
above is easy to agree with and still easy to break, because the violation does not look
like a merge at the time. What it looks like is a *section*: a report that is cleanly
single-finding through sections 1-7, and then closes with

```markdown
## Layout: "readable, not cramped" (user rejected v1/v2 as mepet/overlapping)

Use these as the BASELINE, not the minimum:
- Body: `fontSize=11, leading=17, spaceAfter=8`
- Code style: `Courier, fontSize=9, leading=13.5, spaceBefore=6, spaceAfter=8, backColor=#f2f2f2, borderPadding=6`
- Headings: `Helvetica-Bold, fontSize=13, leading=17, spaceBefore=20, spaceAfter=8`
- Between steps: `Spacer(1,14)` (NOT 4)
- Table cell padding: `TOPPADDING/BOTTOMPADDING=6`, grid 0.5
- Embedded screenshots: cap at `w=400, hmax=240` so they don't dominate pages
- Result: expect ~5-6 A4 pages per finding **when screenshots are embedded**. Fewer pages usually means
  cramped — but the geometry checker is the gate, not the page count. A text+table+code report with no
  screenshots legitimately lands at 3-4 pages and still passes `problems=0` (2026-10: two findings at 3
  and 4 pages, both clean). Never pad a clean report to hit a page target.

## Multi-finding engagements (one PDF per finding)

Package as: one shared style module + one small generator per finding.
```
att_style.py     palette, styles, esc(), C() (boxed code), B() (bullet), tbl() (Paragraph cells),
                 kv() (meta table), KT() = KeepTogether, RULE_LINE(), make_docs() -> run(story)
att_f1.py        imports att_style; builds only Finding 1's story; run() writes its own PDF
att_f2.py        same for Finding 2
```
`make_docs(out, header_left, header_right, title, subject)` returns `run(story)` which does a
**2-pass build** so the footer can print `Page X of Y`. Two non-obvious requirements:
- `copy.deepcopy(story)` for EACH pass. reportlab mutates flowables during build; reusing the same
  objects on the second pass raises `LayoutError: Flowable ... too large on page N`.
- Never put HTML entities in `header_left`/`header_right` — those go to `canvas.drawString`, which
  does not parse markup (rule 7).

Per-finding section order that has held up: 1 Summary, 2 Impact, 3 Affected endpoints/assets,
4 Steps to Reproduce (numbered, paste-ready curl + python), 5 Observed Result / validation,
6 Proof (bypass or comparative evidence), 7 Impact boundary (honest limits), 8 Remediation,
9 References (CWE + program policy section).

## Langkah kerja

1. **Satu temuan, satu artefak.** Kunci `finding_id`; tolak generator yang menerima list >1.
2. **Kumpulkan bukti**: request/response, screenshot (cap `w=400,hmax=240`), timestamp, versi target.
3. **Bangun story**: `Paragraph`, `Table` (cell `Paragraph`, padding 6, grid 0.5), `C()` untuk blok kode,
   `Spacer(1,14)`, `KeepTogether` untuk pasangan gambar+keterangan.
4. **Render 2-pass** dengan `copy.deepcopy(story)` per pass; footer `Page X of Y` di `onPage`
   (`canvas.drawString`, teks polos — tanpa entity HTML). `SimpleDocTemplate` + `doc.build(story, onFirstPage=..., onLaterPages=...)`.
5. **Jalankan pemeriksa geometri**; target `problems=0`. Jangan menambah halaman untuk mengejar angka.
6. **Baca PDF hasil** (jumlah halaman, teks terpotong, gambar) sebelum melampirkan.
7. **Lampirkan ke draft email** yang sesuai; nama file memuat `finding_id`.

## Contoh

```python
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
import copy

def run(story, out="finding-01.pdf"):
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=18*mm, rightMargin=18*mm,
                            topMargin=16*mm, bottomMargin=16*mm)
    first = copy.deepcopy(story); second = copy.deepcopy(story)   # 2-pass: reportlab mutates flowables
    def footer(canv, _doc):
        canv.setFont("Helvetica", 8)
        canv.drawString(18*mm, 10*mm, "Finding 01 — confidential")
        canv.drawRightString(192*mm, 10*mm, f"Page {_doc.page}")
    doc.build(second, onFirstPage=footer, onLaterPages=footer)
    return out

story = [
    Paragraph("Finding 01 — IDOR on /api/invoices", getSampleStyleSheet()["Heading1"]),
    Spacer(1, 14),
    Table([["Severity", "High"], ["Endpoint", "GET /api/invoices/{id}"]],
          style=TableStyle([("GRID", (0,0), (-1,-1), 0.5, "#999"),
                            ("TOPPADDING", (0,0), (-1,-1), 6),
                            ("BOTTOMPADDING", (0,0), (-1,-1), 6)])),
]
run(story)
```

## Edge case

- **`LayoutError: Flowable ... too large`** → alur di-pass kedua; sudah pakai `deepcopy`? Cek gambar lebih
  tinggi dari area cetak, kecilkan `hmax`.
- **`&amp;` muncul mentah di header** → header via `drawString` tidak parse markup; pakai teks biasa.
- **Halaman terakhir hampir kosong** → `KeepTogether` mendorong blok; kurangi ukuran gambar sebelum
  menambah `PageBreak`.
- **Screenshot membuat 2 halaman berantakan** → cap ukuran + `KeepTogether` dengan caption.
- **Teks kode terpotong** → `C()` harus membungkus per baris (`Paragraph` dengan `<br/>`), bukan satu
  `Paragraph` panjang tanpa wrap.
- **Dua temuan berbagi root cause** → tetap dua PDF; jelaskan relasinya di masing-masing, bukan digabung.
- **PDF >10 MB** → gizip screenshot/JPEG kualitas 80; jangan kirim PNG mentah 4K.

## Guardrail

- Jangan menggabungkan dua temuan dalam satu PDF/draft — walau diminta "praktis".
- Jangan mengklaim dampak di PDF yang belum dibuktikan di bagian Observed Result.
- Jangan menaruh token/kredensial asli di PoC; redaksi sebelum render.
- Jangan mengejar jumlah halaman; gerbang geometri yang menentukan.

## Kriteria selesai

- [ ] Satu PDF per `finding_id`; nama file memuat id.
- [ ] Pemeriksa geometri `problems=0`; tidak ada teks/gambar terpotong.
- [ ] Footer `Page X of Y` benar di pass kedua; tidak ada entity HTML mentah.
- [ ] PDF dilampirkan ke satu draft email dengan subjek yang sesuai.

## Verifikasi

- Jalankan generator pada satu contoh, cek exit code 0 dan PDF nyata (halaman, teks, gambar).
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.

## Detail references
- `references/detail-references.md` — Detail references

## Rujukan lanjutan

- `references/pgp-required-programs-encrypt-the-submission.md`
- `references/tooling-notes.md`
- `references/geometry-verification-the-only-reliable-layo.md`

## Sumber

- https://docs.reportlab.com/reportlab/userguide/ch2_graphics/
- https://docs.reportlab.com/reportlab/userguide/ch5_platypus/
