# Harness traps that cost a build cycle (aekktn engagement, 2026-10)

## Harness traps that cost a build cycle (aekktn engagement, 2026-10)

**Inline-code markup in prose leaks as literal tags when the paragraph helper escapes.** The pattern
`P("use <font face='Courier'>xc</font> here")` with a `P()` that calls `esc()` renders the tags as
text — 17 occurrences in one build. Do not fix it by dropping `esc()` (that re-opens the `&` bug) and
do not "fix" it by passing pre-built `Paragraph` objects for prose (the layout checker's literal-markup
scan still flags it, because it scans rendered text, not source). Use a **sentinel pair**: write
`[[C]]…[[/C]]` in the content module, have `P()`, `C()` and `B()` do `esc()` FIRST and then
`.replace("[[C]]", "<font face='Courier'>")`. The escapeth order matters — sentinel after escape, never
before, or the escape mangles the injected tag. Add a build gate:
`assert not re.findall(r'</?(?:b|i|u|font|br)\b[^>]*>', rendered_text)` and
`assert "[[C]]" not in rendered_text`.

**`WL="/d/some path/file.txt"` handed to a native .exe resolves to `C:\d\some path\file.txt`.** MSYS
path translation is disabled on this host, so a bash variable holding an MSYS-style path is passed to
`ffuf.exe`/`gobuster.exe` verbatim and the scan dies with
`CreateFile C:\d\data hermes\...: The system cannot find the path specified` — while the script still
exits 0 and writes a 7 KB *help text* into the output file. Always `cp` the wordlist to a native
`D:/…` path first and use that literal in the tool command; verify by line count
(`wc -l < wl`) and check the output file is not the tool's usage text.

**A background batch script whose tools write 0-byte outputs is not "running long", it is stalled.**
After ~25 min, `ls -la` on the evidence dir is the cheapest progress check: zero-byte output files
plus a live PID means a tool is waiting on something, not working.

**A *rebuild* re-leaks the tags if you only fixed the first content module.** The per-finding generators
written after the sentinel fix copied the old literal `<font face='Courier'>` into their own content
dicts, so the layout checker passed (it does not scan markup) while the rendered text carried 2–4 literal
tags. Whenever a finding gets its own generator file, run the literal-markup scan over the **whole
`pdf/` directory**, not just the PDF you were editing — and re-run it after every rebuild, because the
corrected draft's attachment changes size (9 513 → 9 478 B) and must be re-staged with the new file.

