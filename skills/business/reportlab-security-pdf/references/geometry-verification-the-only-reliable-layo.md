## Geometry verification — the only reliable layout check (run `scripts/pdf_layout_check.py`)

Text-layer inspection does NOT reveal overlap; only word rectangles do. This is what caught the
real defects in the shipped report (cell text leaving the page at x1=594.8pt of 595.3pt) after a
visual pass had missed them:

- **Collision**: compare word bounding boxes across *different* text blocks; `ix>1.2 and iy>1.2` ⇒ overlap.
- **Out-of-margin**: any word with `x0 < left_margin-7` or `x1 > page_width-right_margin+7`.
- **Orphan heading**: the last body block on a page matches `^\d{1,2}\.\s+\S` ⇒ heading with no content under it.
- **Wrap sanity**: any word wider than its column ⇒ a non-wrapping cell.
- **Raw entity**: `&[a-zA-Z]+;` present in the extracted text.
- **Tokens**: `Page X of Y`, researcher name, each finding keyword present.
- **Neighbour sanity**: `float(metrics['Page hp']) / hpt ≈ 1.0`, `rate ≈ 1` (0 means a sticky `Fit` size).

**Do NOT rely on an auxiliary vision model to QA PDF renders.** In this session a vision pass on a
correctly-rendered page returned a confident description of a *completely different, unrelated
document* ("Quarterly Report &mdash; Q3", fabricated metrics). Treat vision output on rendered PDFs as
unreliable hearsay; the deterministic geometry/token checks above are the source of truth. Render
pages with PyMuPDF (`get_pixmap(dpi=115).save(...)`) when you need to eyeball something yourself.

