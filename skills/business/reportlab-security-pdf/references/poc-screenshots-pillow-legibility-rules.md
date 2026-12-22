# POC screenshots (Pillow) — legibility rules

## POC screenshots (Pillow) — legibility rules

Overlap happened because font 15 with 26px line pitch crammed 100+ char lines. Fix:
- Width 1400, font ~15, line pitch 34, title height ~58, generous top/bottom pad.
- WRAP long lines (110-120 chars) instead of clipping; put a small gap (0.5*line) between logical blocks.
- Verify after build: screenshot pixel height should scale with line count (~34px/line + header).
- `scripts/make_evidence.py` implements this (batch: `python scripts/make_evidence.py raw/` renders
  every `raw/*.txt` to `img/*.png`). Use it rather than re-writing a renderer.

**Strip ANSI before you filter the transcript.** vitest/jest colourise `console.log` output
(`\x1b[33mtrue\x1b[39m`). Those escapes are not whitespace, so `line.strip()` leaves them in place
and a filter like `line.startswith("PoC TL-")` then matches *nothing* — you get a screenshot that is
just a title bar, or `lines=0`, and it looks like the PoC produced no output. Run
`re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", line)` first (the script does).

**`make_evidence.py`'s `extract()` DROPS plain shell transcripts.** The filter keeps only lines
starting with `PoC `, `[`, `RESULT`, `-----`, or `test test::...ok` — it is tuned for a test
runner's stdout. Feed it a hand-written curl/CLI transcript (commands beginning with `$`, raw output)
and it keeps just the two or three `RESULT` lines, producing a title bar with almost no body while
still reporting a successful render (`lines=2`). Symptom: a plausible-looking PNG whose byte size is
barely above an empty image, and `lines=` much lower than the transcript's real line count.

Do not mangle the transcript to satisfy the filter. Either append explicit `RESULT:`-prefixed lines
to a PoC script (correct when the PoC *is* a script), or render the transcript in full — for a shell
transcript the commands and their real output **are** the evidence, so a verbatim render is the
honest artefact. A minimal renderer: same legibility constants (W=1500, font 17, pitch 31, WRAP=118,
dark terminal), colour `$` command lines, `RESULT:` lines and `#` comments distinctly, and scale the
image height with the line count. Verify by pixel height (`~31px/line`) and by a non-uniform size
spread across the set — uniform sizes mean blank renders.


**Embedding:** the report markdown uses one line, `![Figure 1 — caption](path/to.png)`.
`scripts/md_to_report_pdf.py` renders it as a scaled image + caption (absolute paths and Windows
paths with spaces are fine). Check the built PDF actually contains it — count embedded images with
pypdf/PyMuPDF (`sum(len(p.images) for p in reader.pages)`), because a silently-missing image is
invisible in a text-layer read.

