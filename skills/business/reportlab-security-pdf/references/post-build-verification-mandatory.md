# Post-build verification (mandatory)

## Post-build verification (mandatory)

```python
try:
    from pypdf import PdfReader
except ImportError:
    from PyPDF2 import PdfReader
r = PdfReader(path)
full = "\n".join((p.extract_text() or "") for p in r.pages)
assert not re.findall(r'&[a-zA-Z]+;', full), "URL artifact / raw entity!"
assert "watermark" not in full.lower()
assert researcher in full and ip_prefix in full
imgs = sum(len(p.images) for p in r.pages)   # screenshots actually embedded
```
Also confirm exact query strings appear correctly (`full.count("&startDate=") >= 1`).

#### Technical tokens can break MID-WORD inside a narrow cell — the geometry checker does NOT catch it

**First suspect on any fresh generator: `tbl()` feeding millimetre integers straight into `colWidths`.**
reportlab sizes columns in POINTS, so a `[30, 136]` "mm" list renders as 10.6 mm + 48 mm — every label
wraps mid-word (`Prog/ram`, `Findi/ng`, `Seve/rity`, `Asse/t`) and long URLs break at `http/s://`, while
`pdf_layout_check.py` still reports `problems=0` (each fragment fits its column, nothing leaves the
margin). Confirmed live 2026-10-13 on a shipped finding PDF. Fix inside the helper —
`colWidths=[w * mm for w in widths]` — then re-extract the rendered text and assert the labels survive
intact (`all(t in full for t in ["Program","Severity","Asset","Egress IP"])`; do not test single words
that also occur in body prose, e.g. "Program" matches "Programme" and gives a false PASS). A table that
looks plausible in a viewer can be silently mangling every label in it.

Found 2026-10 (Todoist DCR v2). A `Result` column 26 mm wide was too narrow for
`invalid_client_metadata`, so reportlab wrapped it as **`invalid_clien t_metadata`** across two lines.
`pdf_layout_check.py` reported `problems=0`: each fragment fits its column, so the `OVERSIZED WORD`
rule never fires, and nothing leaves the margin. It is invisible to geometry, to the entity scan and
to a visual read — but a triager grepping for that token finds nothing, and it looks careless in a
document whose credibility rests on exact values.

Add a token round-trip assertion to the verify pass. Choose the strings a reviewer will search for —
error codes, identifiers, hostnames, endpoint paths, credential ids — and require each to appear
**intact**:

```python
TOKENS = ["invalid_client_metadata", "client_secret_expires_at", CLIENT_ID,
          "api.target.com/oauth/register", "app.target.com/oauth/authorize",
          "todoist.com/oauth/authorize"]
for t in TOKENS:
    assert t in full, f"token broken or missing in rendered text: {t}"
```

**`--tokens` matching is CASE-SENSITIVE, and a case mismatch is YOUR check failing, not a document defect.**
Session case: `pdf_layout_check.py --tokens ... "Taiko"` reported `REQUIRED TOKEN MISSING: 'Taiko'` on a
report that prints `taiko (167000)` — the document was correct and the check was wrong. Two rules follow:
(i) take each token's exact casing from the rendered text, not from how you would write it in prose —
proper nouns, chain names and product names are routinely lowercased inside generated tables and code
blocks; (ii) when a token check fails, **grep the extracted text for a case-insensitive match before
"fixing" anything.** Rewriting the document to satisfy a broken assertion is how a correct report acquires
a defect.

### Verify RULE 0 compliance by GREPPING, never by recall

Before stating that a report bundles two findings (or before splitting one "for safety"), extract the PDF
text and grep for the *other* finding's distinctive tokens:

```python
for kw in ("dangling", "approve", "amounts[i]", "secondary"):
    print(kw, full.lower().count(kw.lower()))
```

Session case: a confession that a staged PDF violated 1-finding-1-draft was made **without checking** —
the counters came back `dangling 0x / approve 0x / secondary 0x`. The report was already compliant. A
false self-accusation is as damaging as a missed defect: it triggers unnecessary rebuilds, re-staging and
re-sends (each of which is its own risk — see the stale-send race in rule 13). The rule is symmetric:
**verify before claiming a violation, exactly as you verify before claiming a finding.**

Widen the offending column rather than shortening the token — these are the exact values the reader
needs, so the token is not the thing to compromise. Rule of thumb: a Courier 8.3 pt cell needs about
`len(longest_token) * 5 pt` ≈ `len(longest_token)/5.6 mm` of width.

#### THE UNIT TRAP — `colWidths` is in POINTS, so a "mm" table is silently ~2.8x too narrow

The most common cause of mid-word breaking is not a badly chosen width, it is a **unit mix-up inside the
`tbl()` helper**. Every hand-written width list is naturally authored in millimetres (the skill's own
budget is "sum ≤ 168 mm"), but `Table(colWidths=...)` takes **points**. Passing the mm numbers straight
through renders each column at `mm/2.835`, so the label column collapses to ~30 pt (10.6 mm) and every
label breaks mid-word.

Observed 2026-10-12 (Blink F1): `tbl(META, [30, 136], head=False)` produced

```
Prog     Findi     Seve      Asse      Foun
ram      ng        rity      t         d
```

and `pdf_layout_check.py` still reported **`pages=4 problems=0`** — each fragment fits its now-tiny
column, so the OVERSIZED-WORD rule never fires and nothing leaves the margin. Invisible to geometry and
to the entity scan; only a read of the extracted text shows it. It also survived one whole "fix" round
where the label column was widened from 30 to 34 *while still being points*.

Fix once, inside the helper — then every caller's mm list is correct by construction:

```python
assert sum(widths) <= 168, "colWidths sum %s mm exceeds frame" % sum(widths)
t = Table(wrapped, colWidths=[w * mm for w in widths], repeatRows=1 if head else 0, hAlign="LEFT")
```

Detection (add to the post-build pass, since the geometry checker cannot see it):

```python
# every label / heading word that lives in a table must appear INTACT in the rendered text
LABELS = ["Program", "Finding", "Severity", "Asset", "Egress IP", "Researcher", "Status"]
broken = [w for w in LABELS if w not in full]
# and check the residue shape explicitly, because a word can also appear elsewhere in prose:
residue = [p for p in ("Prog\nram", "Seve\nrity", "Affec\nted", "Findi\nng", "Egre\nss") if p in full]
assert not broken and not residue, f"table cell mid-word break (units?): {broken} {residue}"
```

Beware the false pass in `w in full`: `"Program"` matched because the body prose contained
"Programme", so a broken label still looked present. Check the **residue pattern** (the split form) or
scope the search to the extracted text of the table's own page — do not treat a bare substring hit as
proof the label rendered intact.

#### Patching a generator with masked literals silently no-ops

When the harness masks a token-shaped literal in your tool arguments (`***`-shaped strings, session
tokens, `Bearer …` fragments), a `str.replace()` whose **pattern** contains that shape never matches, so
the "fix" reports success while the file is unchanged — and a follow-up build reproduces the same defect.
Observed three times in one session on the same two transcript files. Workaround: never type the masked
shape as a literal. Build it (`STAR = chr(42) * 3`) and run the replacement from a Python heredoc in
`terminal` rather than `execute_code`, then **read the file back** and print the line counts of the
matched lines (`"stars-left:", text.count(STAR)`) as the assertion. Same rule as the tripwire note at the
top of this skill: fragment the literal, or derive it.

**Substring traps (use word boundaries).** `if "confidential" in text.lower()` fires on the CVSS word
*confidentiality* and on `"draft"` inside prose. Check with regex word boundaries, e.g.
`re.search(r'\bconfidential\b', text, re.I)` — otherwise you "fix" a watermark that does not exist.

### Literal markup tags — the entity scan does NOT catch these (add to every verify pass)

The `&[a-zA-Z]+;` scan above catches *unescaped* entities. It does **not** catch the opposite defect:
a cell that genuinely needed markup was passed as a plain string, so `esc()` converted it and the tags
printed **as text**. Observed in a shipped report: 12 tags rendered literally in the body
(`<b>7.5 (High)</b>`, `<font face='Courier'>`, `<font color="#1155cc">`), i.e. the reader saw the
markup instead of bold/monospace. `pdf_layout_check.py` stays at `problems=0` because geometry and
entities are both fine — only a tag scan finds it.

```python
tags = re.findall(r'</?(?:b|i|u|font|br)\b[^>]*>', full)
assert not tags, f"literal markup rendered as text: {tags[:5]}"
```

Root cause is always the same two-way branch: `tbl()`/`ktv()` escape plain strings, so **any cell
containing `<b>`/`<font>` must be handed in as a pre-built `Paragraph`**, and the helper must
pass a flowable through instead of re-wrapping it:

```python
def ktv(k, v):          # WRONG: Paragraph(Paragraph(...)) crashes; esc(v) prints tags
    return [Paragraph(esc(k), CELLH), Paragraph(esc(v), CELL)]
def ktv(k, v):          # RIGHT: flowables pass through, strings get escaped
    return [Paragraph(esc(k), CELLH), (v if hasattr(v, "wrap") else Paragraph(esc(v), CELL))]
```

Then call it with a Paragraph for markup cells only:
`ktv("CVSS 3.1", P(f'<b>{CVSS_SCORE}</b> — <font face="Courier">{CVSS_VEC}</font>'))`.
Also remember `esc()` must **not** be applied to strings inside `P()` — those keep raw `<` `>` `&`.
Because fixing this changes the rendered text, the PDF byte size changes — so **re-stage the email
draft** and re-verify the attached size against the newly built file (a stale draft carrying the
broken render is exactly the class the replace-not-append rule exists for). 

**Confirmed live, and the trap is worse than "stale draft": the operator can SEND the old version
while you are still fixing it.** Observed 2026-10-02 (TimbSwap F1): a report PDF with 12 literal
markup tags was staged; the operator sent that draft; the defect was found afterwards, the PDF
regenerated (88,033 -> 87,918 B) and the draft folder entry replaced — but the mailbox already held
the broken copy. Two habits follow, and both are cheap:

1. **The send can race your fix. After ANY correction to a PDF that was ever staged, read the SENT
   folder and compare the sent attachment's decoded byte size against the corrected local file.**
   Do not infer "the draft was replaced, so the send is fine" — the operator may have pressed send
   minutes earlier. Verified sizes were the only thing that revealed it:
   `sent F1 att ... = 88033 bytes <== MISMATCH (local 87918)`.
2. If the sent copy is the stale one, the remedy is a **short threaded correction** (reply on the
   captured Message-ID) attaching the corrected file and stating plainly that only the rendering
   changed — never a silent resend, and never a second un-threaded copy of the same finding.
   Reconcile by listing the Sent folder per message (subject + date + Message-ID + attachment
   sizes); that list is the deliverable to the operator, not a claim about what "should" be there.

### Sum of `colWidths` must fit the FRAME, not the page (caught 2026-10-07)

`Table(colWidths=[...])` is sized in points/mm and is **not** auto-clamped to the frame. A table
whose column widths sum to more than the frame width silently overflows the right margin — every
cell in the last column is reported `OUT-OF-MARGIN` by `pdf_layout_check.py` while the document
looks plausible in a viewer that clips at the page edge.

Budget for A4 with the 20 mm margins this skill's generator uses:

```
frame width = A4 width - left margin - right margin
            = 210 mm - 20 mm - 20 mm
            = 170 mm        <- keep sum(colWidths) <= 168 mm for headroom
```

Session case: an "affected asset" table used `[30, 36, 28, 86] mm = 180 mm` → checker reported
`p OUT-OF-MARGIN 'remoteAddress=::ffff:100.64.0.x' x0=444.9 x1=565.1 (page W=595)`.
Reducing the same table to `[26, 32, 24, 86] mm = 168 mm` gave `problems=0`. The same pass also
had to shrink `[42,130]` → `[40,128]` and `[34,20,116]` → `[32,20,116]`.

Rule: **add up every `colWidths` list before building and assert the total ≤ 168 mm.** Widening a
column to stop mid-word token breaks (`invalid_clien t_metadata`) *adds* to that total, so re-check
the sum whenever you widen one — those two fixes fight each other.

#### `colWidths` are POINTS — a table built with "mm numbers" shreds every label and still reports `problems=0`

Confirmed live 2026-10 (Blink F1). The generator's `tbl()` helper took human-sized numbers
(`tbl(META, [30, 136])`, meaning mm) and passed them straight to
`Table(..., colWidths=widths)`. reportlab reads `colWidths` in **points**, so the label column was
30 pt ≈ 10.6 mm and the value column 48 mm: every key in the meta table broke **mid-word** —
`Prog` / `ram`, `Findi` / `ng`, `Seve` / `rity`, `Asse` / `t`, `Foun` / `d`, `Egre` / `ss` — and URLs
split as `http` / `s://www.blink.sv/en/bounty-terms`. `pdf_layout_check.py` reported
`problems=0`: nothing left the margin, each fragment fit its (tiny) column, and the ORPHAN/OVERSIZED
rules never fired. It reads as the "mepet" defect the operator rejects, and only a text-layer read
catches it.

Fix it once, inside the wrapper, never per call site:

```python
def tbl(rows, widths, head=True, fs=8.4):
    ...
    assert sum(widths) <= 168, "colWidths sum %s mm exceeds frame" % sum(widths)  # keep the check on mm
    t = Table(wrapped, colWidths=[w * mm for w in widths], repeatRows=1 if head else 0, hAlign="LEFT")
```

Then assert the labels survived — this is the check the geometry script cannot do for you:

```python
full = "\n".join((pg.extract_text() or "") for pg in PdfReader(pdf).pages)
for k in ("Program", "Severity", "Egress IP", "Researcher"):      # every meta key, exact casing
    assert k in full, "meta label shredded or missing: " + k
assert not re.search(r"(Prog|Seve|Findi|Asse|Foun|Egre)\s*\n\s*(ram|rity|ng|t|d|ss)\b", full)
```

Keep the ≤168 mm assertion on the **mm** list (it runs before the conversion); a table that is now
correct can still overflow the frame if the widened column pushed the sum over.

### `colWidths` are POINTS, not mm — and the geometry checker cannot see the damage (2026-10-13)

`Table(colWidths=[30, 136])` is **30 pt and 136 pt** (≈ 10.6 mm and 48 mm), not 30/136 mm. A helper that
takes widths "in mm" per the frame budget above must multiply:

```python
def tbl(rows, widths, head=True, fs=8.4):        # widths listed in mm, as the budget above assumes
    ...
    t = Table(wrapped, colWidths=[w * mm for w in widths], repeatRows=1 if head else 0, hAlign="LEFT")
```

Symptoms of forgetting it, all of which survive a visual glance and **all** of which
`pdf_layout_check.py` reports as `problems=0` (narrow columns are not out-of-margin, and each fragment
fits its cell):

- meta/label cells break **mid-word**: `Prog` / `ram`, `Findi` / `ng`, `Seve` / `rity`, `Asse` / `t`;
- long URLs in a value cell split at `http` / `s://www.example.com/...`;
- tables look cramped/"mepet" in a way no numeric check flags.

Detection that actually works: extract the rendered text and **assert the label words survive intact**
(`assert "Program" in full and "Severity" in full`), or read the first ~20 extracted lines and look for a
2-line fragment where one word should be. Do NOT trust a `"Program" in full` check that can be satisfied by
an unrelated body string ("…Disclosure **Program**me") — pick tokens that appear ONLY in the table, or print
the extracted lines and read them.

**Two-way trap:** the fix changes the rendered text, so a PDF that was already staged is stale — re-stage
the draft and re-verify the attachment (`%PDF-` + sha256) after any column-width change.

