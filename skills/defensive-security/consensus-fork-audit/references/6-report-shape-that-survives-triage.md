## 6. Report shape that survives triage

- Title names the mechanism, not the symptom ("block sealer is not bound to header.Coinbase"),
  and the first paragraph says who can do it and what they gain.
- Cite `file.go:LINE` for both sides: where the field is written and where it is used unverified.
- Paste the harness output verbatim, including the control line.
- CVSS with `PR:H` (a validator key is required) — do not inflate to Critical on a privileged
  actor; offer "High if broken reward accounting counts as full integrity impact" instead, and
  let the triager choose.
- Fix section names the invariant and the regression test, not "sanitize the input".
- If other assets in scope were unreachable, say so in the report body with the block signature
  observed and list the classes that remain untested. A repo finding must never imply web coverage.
- Several findings from one repository may ship as a single submission when the operator asks for
  it: use `report-writing`'s consolidated shape — one numbered section per finding with its own
  severity and CVSS, one reproduction command that runs every test, one attachment, and a closing
  paragraph that lets the triager merge the findings sharing a root cause or split them.

> Dipindah ke `references/pitfalls.md` — detail topik ini tidak lagi memakan konteks tiap muat.

