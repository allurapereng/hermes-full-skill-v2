# Markdown-derived reports (MD -> PDF generator)

## Markdown-derived reports (MD -> PDF generator)

When the deliverable already exists as a markdown report (common in code-review engagements), do NOT
hand-transcribe it into the generator — parse the markdown so the PDF cannot drift from the source.
`scripts/md_to_report_pdf.py` is a working reportlab generator (headings, bullets, bold / inline code,
fenced code with automatic wrapping, two-pass "Page X of Y"). Build it, then run the geometry checker.
Three defects it hit, all invisible in a visual read:

1. **Orphan heading caused by a Spacer after the heading.** `keepWithNext=True` binds a heading to the
   *next flowable*. If you emit a `Spacer` for every blank line, the heading binds to the Spacer and can
   still land alone at the page bottom (checker: `ORPHAN HEADING`). Fix: track `last_heading` and never
   emit a blank-line Spacer directly after a heading.
2. **Long unbreakable tokens overflow.** Fenced code containing a long path/identifier has no whitespace
   to wrap on. It surfaces only as `OVERSIZED WORD` / `OUT-OF-MARGIN` in `pdf_layout_check.py`. Fix:
   hard-split any token longer than the code-column width, and for long INLINE code spans insert explicit
   `<br/>` breaks (split after `/`). Courier 9 pt fits ~89 chars between 20 mm margins — set the wrap
   width below that (84).
3. **The literal-markup scan false-positives on quoted source.** The `</?(b|i|u|font|br)>` check flags any
   enrichment tag printed as text — but a report that QUOTES production code whose javadoc contains `<b>`
   (e.g. `/** Temporary, <b>insecure</b> ... */`) is faithful quoting, not a render defect. Print the
   matching line and confirm it sits inside a code block before "fixing" anything.

Gate after every build: `scripts/pdf_layout_check.py <pdf> --tokens "Page 1 of" "<finding-id>"` must report
`problems=0`, plus the rendered-text scans (non-English words absent, `&[a-zA-Z]+;` absent).

### `md_to_report_pdf.py` has NO markdown-table support — that is a silent mangle, not a warning

Confirmed on a live engagement (CodeRabbit VDP, 2026-10): table-heavy reports are the norm once you
include a metadata block, an asset table and a severity table. `build_story()` in
`scripts/md_to_report_pdf.py` matches only `#/##/###`, bullets, `\d+.`, ```` ``` ````, `---` and
`![img]()`. A line starting with `|` falls through to the **paragraph** branch, which then greedily
absorbs every following non-heading line — so a 5-row table renders as one run-on paragraph of
`| Field | Value | | --- | --- | | Program | ... |`. Nothing errors; the page count barely moves;
only a human read of the PDF catches it. The layout checker cannot see it (no geometry violation).

Fix: add a table branch **before** the paragraph branch, and render a real `Table` of `Paragraph`
cells. Copy the `tbl()` discipline from rule 6 — escape plain strings yourself, distribute column
widths proportionally to the longest cell with a floor, `repeatRows=1`, `VALIGN TOP`:

```python
if ln.strip().startswith("|") and _is_sep(lines[i+1]):
    header = _split_row(ln); i += 2; rows = []
    while i < len(lines) and lines[i].strip().startswith("|"):
        rows.append(_split_row(lines[i])); i += 1
    story.append(build_table(header, rows)); last_heading = False; continue
```

Two follow-on traps once tables render:
- the paragraph branch's continuation regex must also refuse to swallow `|` lines
  (`r"^(#|\s*[-*]\s|\s*\d+\.\s|```|---|\|)"`), or a table immediately after a paragraph body merges;
- the token round-trip check must include values that appear **only inside a table or only inside an
  embedded screenshot**. A UUID that lives solely in the evidence PNG is absent from the text layer,
  and the checker reports it as a missing token — that is a true positive. Add a verbatim excerpt
  block (fenced code with the real values) so the exact strings a reviewer greps for are in the text
  layer, rather than relaxing the check.

