# 11. Verify the RESULT, not the shell exit code

## 11. Verify the RESULT, not the shell exit code

A finding that comes out of a one-liner must be confirmed from the actual OUTPUT, never from the
command's exit status — the two diverge constantly and the divergence manufactures false positives.

Classic trap seen live this session:
```bash
grep -o '<b>BOLD</b>' page.html | head -3 && echo "RAW TAG PRESENT"   # ALWAYS prints
```
A pipeline's exit status is the LAST command's (`head` → 0 even when `grep` matched nothing), so
the `&&` branch fires on an empty result. That nearly produced a fabricated "stored XSS / HTML
injection" report — the page in fact stripped the tags (`<div>Bugcrowd QA marker BOLD END</div>`).

Rules:
- Never chain a finding-claiming `&& echo` off a pipeline. Capture and test explicitly:
  `n=$(grep -c PATTERN file); [ "$n" -gt 0 ] && echo present`.
- Prefer `grep -c` / `grep -q` / explicit count compare over exit-status chaining.
- **Presence in source ≠ rendered ≠ executes.** Finding the payload string in the HTML does not
  prove the sink is unescaped, let alone that it runs. Confirm the sink (read the rendered DOM /
  the actual response field) before claiming any injection.
- Empty file / "0 findings" / blank screenshot is more often a SILENT tool failure than a clean
  target. Re-run with a positive control before concluding "not vulnerable".
- Same discipline for screenshots: a "successful" capture can be blank or a WAF page. Check it
  (non-uniform pixels; dump the DOM) before attaching it as PoC evidence — a blank screenshot in a
  report is worse than no screenshot.

