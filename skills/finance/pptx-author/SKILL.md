---
name: pptx-author
description: "Use when building a .pptx deck headless with python-pptx."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [finance, powerpoint, python-pptx, pitch-deck, artifact, openpyxl]
triggers: ["build a pptx file", "make a pitch deck with python", "python-pptx table and chart", "generate deck from the model", "bikin deck pptx dari excel"]
dependencies: [python-pptx]
metadata:
  hermes:
    category: finance
---

# pptx-author

Produce a `.pptx` on disk with `python-pptx` — a file artifact, not a live
PowerPoint session. Tuned for model-backed decks (pitch books, IC memos, earnings
notes) where every number must trace to a source workbook.

## When to use

- "Build a deck / pitch book / IC memo as `.pptx`".
- A model workbook exists and slides must quote its numbers.
- Batch or template-driven deck generation from Python.

**Bukan untuk:** live PowerPoint with an Office MCP (drive that session
instead); general slideware with speaker notes, heavy animation, or media
(→ `powerpoint` / `pptx`); building the underlying model (→ `merger-model`,
`dcf-model`, `lbo-model`); fetching company data or writing the investment thesis.

## Output contract

- Write to `./out/<name>.pptx`; create `./out/` if missing.
- Return the relative path and the slide count.
- Never email, upload, or post — delivery is the orchestrator's job.

## Setup

```bash
pip install "python-pptx>=1.0"   # 1.0.2 on this host (2026-12-21)
```

`Presentation()` ships an 11-layout default template: `slide_layouts[0]` title
slide, `[1]` title + content, `[5]` title only. Layout indices differ in a firm
template — inspect before using.

## Core conventions

### One idea per slide
The title states the takeaway, not the topic. "Revenue growth accelerated to
14% Y/Y in Q3" beats "Q3 Revenue". If the title needs a comma-spliced second
point, split the slide.

### Every number traces to the model
Footnote sheet and cell: `Revenue: $1,250M (Source: model.xlsx, Inputs!C3)`.
Bind values by reading the workbook; never transcribe from memory or a chat
summary.

### Firm template only when present
```python
from pathlib import Path
from pptx import Presentation

template = Path("./firm-template.pptx")          # ship/point your own; optional
prs = Presentation(str(template)) if template.exists() else Presentation()
```
Do not pretend a template exists. If branding is required and none is mounted,
ask for it or use the default and say so.

### Charts: PNG-from-model beats native charts
Render the chart to PNG from the workbook and embed it when fidelity matters;
native `pptx.chart` is fragile and often mismatches firm styling.

```python
slide.shapes.add_picture("./out/charts/football_field.png",
                         Inches(1), Inches(2), width=Inches(8))
```

### Tables
Cells hold **text only** — no images, shapes, or nested tables. `cell.text` is
the simple read/write path; `merge()` moves content to the merge-origin cell and
is not reversed by un-merge.

## Skeleton (smoke-tested on python-pptx 1.0.2)

```python
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches

prs = Presentation()
s = prs.slides.add_slide(prs.slide_layouts[0])
s.shapes.title.text = "Project Aurora — Strategic Alternatives"
s.placeholders[1].text = "Preliminary Discussion Materials"

s = prs.slides.add_slide(prs.slide_layouts[5])
s.shapes.title.text = "Valuation implies $38–$52 per share"

tbl = s.shapes.add_table(5, 4, Inches(0.5), Inches(1.5),
                         Inches(9), Inches(3)).table
for c, h in enumerate(["Methodology", "Low ($)", "Mid ($)", "High ($)"]):
    tbl.cell(0, c).text = h
for r, row in enumerate([("Trading comps", "35", "41", "48")], start=1):
    for c, val in enumerate(row):
        tbl.cell(r, c).text = val

s = prs.slides.add_slide(prs.slide_layouts[5])
s.shapes.title.text = "Football field — current price $42"
s.shapes.add_picture("./out/charts/football_field.png",
                     Inches(1), Inches(1.8), width=Inches(8))

Path("./out").mkdir(exist_ok=True)
prs.save("./out/pitch-aurora.pptx")
```

## Binding deck numbers to the workbook

```python
from openpyxl import load_workbook

wb = load_workbook("./out/model.xlsx", data_only=True)
rng = wb.defined_names["RevenueFY24"]
sheet, coord = next(rng.destinations)
value = wb[sheet][coord].value          # None if never recalculated
```

`data_only=True` returns cached values only. Recalculate first — on this host
LibreOffice is absent, so run the `formulas` fallback documented in
`excel-author`, or compute the handful of slide numbers directly from inputs.

## Slide-type checklist (pitch deck)

1. Cover · 2. Disclaimer · 3. Contents · 4. Situation overview · 5. Target
snapshot · 6. Market context · 7. Valuation summary (football field) ·
8. Trading comps · 9. Precedent transactions · 10. DCF summary · 11. Illustrative
LBO · 12. Process considerations · 13. Appendix.

## Edge case

- **Template lacks layout index 5** → iterate `prs.slide_layouts` by name; do
  not assume indices.
- **Placeholder missing** (`placeholders[1]`) → guard with
  `if len(s.placeholders) > 1`; title-only layouts have no body placeholder.
- **Number `None`** (uncalculated workbook) → fail loudly or show `n.a.`; never
  format `None` as `0`.
- **Merged cells** → read/write the merge-origin cell; spanned cells hidden.
- **Long tables** → split across slides or reduce columns; PowerPoint does not
  auto-shrink cell text reliably.
- **Fonts/colors from template** → prefer template theme; setting RGB per cell
  fights branding.
- **Large decks** → save once at the end; repeated save cycles on big files are
  slow and can corrupt.

## Guardrail

- A deck number without a cell reference is a defect. Mark unverified figures
  `[UNSOURCED]`.
- Do not use the deck to launder a model error — if the model is wrong or stale,
  fix/recalc it first.
- Disclose template absence rather than silently shipping an unbranded deck.

## Kriteria selesai

- [ ] File opens (re-open with `Presentation(path)`), expected slide count.
- [ ] Every numeric slide has a source footnote; no `None`/`0` placeholders.
- [ ] Tables and images render; no overflow past slide bounds.
- [ ] Path under `./out/` returned to the user.

## Sumber

- python-pptx quickstart / presentations:
  https://python-pptx.readthedocs.io/en/latest/user/quickstart.html
- python-pptx tables (text-only cells, merge semantics):
  https://python-pptx.readthedocs.io/en/latest/user/table.html
- Anthropic financial-services (pptx-author path confirmed by API listing):
  https://github.com/anthropics/financial-services/tree/main/plugins/agent-plugins/pitch-agent/skills/pptx-author
- Y Combinator — how to design a better pitch deck:
  https://www.ycombinator.com/library/4T-how-to-design-a-better-pitch-deck
- Local smoke test 2026-12-21: python-pptx 1.0.2, 11 layouts, 29,296-byte deck.
