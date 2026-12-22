# Hard rules (violating any of these caused rework)

## Hard rules (violating any of these caused rework)

1. **Escape `&` in every Paragraph/Table string.** reportlab treats `&` as the start of an HTML entity: `&startDate=2026` renders as `&startDate;=2026` in the PDF. Curl/repro URLs become un-copy-pasteable and reviewers fail reproduction.
   ```python
   def esc(s):
       return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
   # use esc() on EVERYTHING passed to Paragraph / Table cells
   # for code blocks use a dedicated code_para() that builds Paragraph(esc(text), CodeStyle)
   ```
   VERIFY after build (see below) — `re.findall(r'&[a-zA-Z]+;', full_text)` must be empty.

   **Two-way trap when your `tbl()` helper auto-escapes.** If `tbl()` calls `esc()` on plain-string
   cells, then a cell that needs **markup** (`<b>`, `<font>`) must be passed as a ready `Paragraph`
   object instead (the helper can detect this with `hasattr(c, "wrap")`), or the tags render
   literally. And a cell whose *text* contains an HTML entity (`&lt;empty&gt;`, `&lt;tenant&gt;`) gets
   double-escaped into a visible `&lt;` — write the literal `<` `>` in that cell and let `esc()` do
   the conversion. Both defects survive a visual read and are caught only by the geometry checker's
   `RAW ENTITY` check (this session: 2 problems, both this class). Conversely, `Paragraph(...)`
   strings that are NOT passed through `esc()` — narrative prose, code blocks built by hand — must
   keep their entities as-is. Rule of thumb: **entities belong only in strings that skip `esc()`;
   everything else gets raw `<` `>` `&`.**

2. **No watermark.** User requirement for this user's reports. Pillow screenshot style from the reference generator includes a "Reporter @ Bugcrowd | Timestamp" watermark footer — remove it. Keep evidence authentic, not decorated.

3. **Single-source-of-truth constants.** Define ALL target values (endpoints, IDs, cookies, dates, prices) as Python constants at the top of ONE generator script; drive PDF text, code blocks, AND screenshots from the same constants. Never hardcode different values in different generators — triagers catch mismatches instantly.

4. **Mandatory report metadata.** Include in the header meta table (and fill into the Bugcrowd form):
   - Date/time found + timezone (e.g. `2026-09-27 17:37–18:37 (UTC+07:00 / Asia/Jakarta)`) — many VDP programs (RACV) REQUIRE this.
   - IP address used when found (check via `curl api.ipify.org` + `ip-api.com/json`).
   - Researcher name (for this user: **Mr Fz** — see user memory).

5. **Severity honesty built-in.** Include an explicit severity-justification table with "What I proved" vs "What I argue (not proven)" and a "Scope honesty / appeal foundation" paragraph. If triager downgrades, that paragraph is the appeal basis. Also state the manual CVSS math (Impact/Exploitability → score) so the number isn't just asserted.

6. **Wrap EVERY table cell in `Paragraph` — never pass a raw string.** This is the #1 cause of the overlap defect the user calls *"tulisan tertimpa"* (text printed on top of itself / running off the page). A raw `str` in a `Table` does NOT word-wrap: a long value (a URL, a hostname list, `400 INVALID_ARGUMENT — "API key not valid"`) overflows its column and physically leaves the paper (measured at x1=594.8pt on a 595.3pt-wide A4 page). It reads as struck-through/collided text in any viewer that clips at the frame.
   ```python
   CELL   = ParagraphStyle("CELL", fontName="Helvetica", fontSize=8.3, leading=10.6, alignment=TA_LEFT)
   CELL_H = ParagraphStyle("CELLH", parent=CELL, fontName="Helvetica-Bold")
   def tbl(rows, widths, head=True, fs=8.3):
       cs = ParagraphStyle("cellx", parent=CELL,   fontSize=fs, leading=fs*1.28)
       hs = ParagraphStyle("cellh", parent=CELL_H, fontSize=fs, leading=fs*1.28)
       # esc() HERE, inside the helper. See the warning below — this is the one place the
       # escaping is easy to forget, and forgetting it silently corrupts every URL in a table.
       wrapped = [[ (c if hasattr(c, "wrap") else
                     Paragraph(esc(str(c)).replace("\n", "<br/>"), hs if (head and ri == 0) else cs))
                    for c in row] for ri, row in enumerate(rows)]
       # colWidths are POINTS in reportlab: a bare millimetre-number list gives microscopic columns.
    t = Table(wrapped, colWidths=[w * mm for w in widths], repeatRows=1 if head else 0, hAlign="LEFT")
       # ... GRID / VALIGN TOP / padding only — do NOT add ("FONTSIZE", ...): it is ignored
       #     once cells are Paragraphs, and misleads you into thinking sizes are applied.
       return t
   ```
   **The `tbl()` helper must call `esc()` itself.** A helper that does
   `Paragraph(str(c), style)` looks harmless and passes every visual review, but every `&` in a
   table cell then reaches reportlab unescaped — and reportlab appends the missing `;`, so
   `/download?blobId={blobId}&name={name}` renders on the page as
   `...&blobId={blobId}&name;={name}`. It is not visible in a screenshot and not visible in a
   page count; it is caught only by the `&[a-zA-Z]+;` scan in the verification script, so **run
   that scan on every build**. Curl/repro/endpoint-map cells are exactly where the `&`s live.
   **The `hasattr(c, "wrap")` escape hatch is a two-edged sword:** a pre-built `Paragraph` cell
   bypasses `esc()`, which is what you want for a cell that needs markup
   (`Paragraph("<b>control</b> AIza…", SMALL)`) and a silent injection risk otherwise. Rule of
   thumb: strings go in raw and get escaped; only cells that genuinely need `<b>`/`<font>` become
   `Paragraph` objects, and those cells must `esc()` their own data by hand.
   Also wrap key/value cells: `[Paragraph(k, KEY), Paragraph(v, SMALL)]`. Passing a *style object* where text belongs (e.g. `P("x", SMALL)`) raises `'Paragraph' object has no attribute 'name'` — use the style directly.
   **The wrapper and escaping must agree — decide per cell.** Symptom seen in a shipped report: a
   cell holding `/download?blobId={blobId}&name={name}&accountId={accountId}` rendered as
   `/download?blobId={blobId}&name;={name}&accountId;={accountId}`, because the local `tbl()`
   wrapper built `Paragraph(str(c))` and never ran the module-level `esc()`. `pdf_layout_check.py`
   reports it as `RAW ENTITY &accountId; present in rendered text` — that check is why you always
   run it before delivering. Fix in the wrapper once:

   ```python
   wrapped = [[(c if hasattr(c, "wrap") else
                Paragraph(esc(str(c)).replace("\n", "<br/>"), hs if (head and ri == 0) else cs))
               for c in row] for ri, row in enumerate(rows)]
   ```

   **Follow-on trap:** once the wrapper escapes, every cell that intentionally used markup
   (`<b>bold</b>`) renders the tags literally. Pass those as **pre-built `Paragraph` objects** —
   the `hasattr(c, "wrap")` branch exists for exactly that, so a single row can mix both safely:

   ```python
   [Paragraph("403: <b>(gate passed)</b>", SMALL), "plain text cell"]   # markup cell + escaped cell
   ```
   Apply the same rule to every `KV()`-style helper. Note: unlike rule 1 (`&` escaping), HTML entities like `&mdash;` / `&ldquo;` ARE safe inside `Paragraph` — they are parsed. They are NOT safe on a canvas (rule 7).

7. **Canvas header/footer draws plain text — no HTML entities.** `canvas.drawString` does not parse markup, so `header_left="Atmail Bug Bounty &mdash; Finding 2"` prints the literal string `&mdash;` in the running header. Use ASCII/unicode escapes instead: `"Atmail Bug Bounty Program: Finding 1"` or `"\u2014"`. Same for the footer string. (Text-layer checks for `&[a-zA-Z]+;` catch this only if you scan the *rendered* PDF, so put it in the verify script — see below.)

8. **One finding per PDF.** This user requires a separate PDF per finding, not one combined document. Build a shared style module (`att_style.py`: palette, styles, `tbl()`, `kv()`, `C()`, `B()`, `KT()`, `make_docs()`) and one small generator per finding that imports it. Share the module, never the story list.

   **The same applies to the delivery: 1 finding = 1 PDF = 1 draft = 1 email = 1 PoC.** Do not bundle
   twelve findings into one email with one combined PDF "to keep it tidy" — the operator rejected that
   (2026-10-04: *"perbaiki draftnya dulu, kan sy udh blg 1 draft 1 email 1 poc"*). Stage N separate
   drafts, each carrying its own PDF attachment, and give every attachment a finding-scoped filename
   (`TrustLend-TL-07-Medium.pdf`) so nothing gets mismatched.

   **The count is irrelevant — even TWO findings on the same asset are two drafts.** A later session
   combined two low-severity disclosure findings (same product, same evidence bundle) into a single
   draft and the operator rejected it again (*"kalau buat draft email, itu 1 draft 1 temuan dan lengkapi
   dgn pdf poc"*, 2026-10). "They are the same class of bug / the same asset" is NOT a reason to merge.
   Two findings → two drafts → two attached PDFs. When in doubt, split. The generator should loop a shared
   findings list to emit all N, so the story and the attachment can never diverge.

   **The single exception — a genuine CHAIN — restated by the operator 2026-10-07:** *"pastikan 1
   temuan 1 draft lengkap dgn poc, jgn gabung temuan dalam satu draft email kecuali ada kaitan dgn
   chain attack."* So the rule is now: **default = 1 draft per finding; group ONLY when the findings
   are dependent links of ONE chain** — B needs A, and the final impact (C/I/A/ATO/RCE) is reachable
   only through that sequence. Legal: `open-redirect + OAuth misconfig → ATO` as a single draft
   ("chain" in the subject, body walking A→B→C, one PDF PoC recording the whole chain). Illegal:
   three unrelated IDORs at three endpoints = **three separate drafts**. Anything not part of the
   chain stays in its own draft. Do not treat "related topic" or "same target" as a chain — only
   demonstrated dependency counts.

9. **A PDF whose PoC is one line of "ok" is not evidence — make the PoC print the values.** The
   operator's follow-up on the same engagement was *"perbaiki pocnya supaya menjelaskan detail
   langkah2 reproduksi nya, jgn hanya keterangan singkat, lengkapi dgn ss evidence"*. Two changes
   cover it: (a) the PoC itself prints the exploited values (balances before/after, the stored
   record, the counter that got zeroed) so the transcript is self-explaining; (b) the PDF embeds a
   rendered screenshot of that transcript (see the Pillow section below). A finding's PDF then reads
   3 pages: summary, impact, asset **plus vulnerable-code excerpt**, root cause, environment,
   numbered reproduction steps, expected/observed output, **the screenshot**, impact boundary,
   remediation, references.

9. **No orphan headings.** A section heading landing as the last flowable on a page (content spilled to the next page) is a defect. Set `keepWithNext=True` on every heading style, and wrap short whole sections in `KeepTogether([...])`. `keepWithNext` alone does not bind a heading to a *list of bullets* — wrapping the section is what actually fixes it. Verify by scanning the last body block per page for a heading pattern (script below).

    **Two ORPHAN HEADING reports that are self-inflicted, not layout bugs — both hit on a live
    multi-finding build, and both are checker-signature problems:**
    - **A numbered list matches the heading pattern.** The checker matches the last body block
      against `^\d{1,2}\.\s+\S`, so a remediation list emitted as `1. … 2. … 3. … 4. …` trips it
      whenever item 4 lands last on a page (observed: `p2 ORPHAN HEADING '4. Publish MTA-STS +
      TLS-RPT to protect the transport as wel'`). `keepWithNext` does not help, and a
      `KeepTogether` around the *items only* does not help. Fix the marker shape: emit
      remediation / step items as `(1) … (2) …` — the regex stops matching and the checker
      returns `problems=0`.
    - **`KeepTogether` must contain the HEADING, not just its content.** `A(Paragraph("6.
      References", H2))` followed by `A(KeepTogether(refs))` still orphans the heading: the
      heading is its own flowable and `keepWithNext` binds it only to the next flowable, which
      can be the page break. Put the heading inside the group —
      `A(KeepTogether([Paragraph("6. References", H2)] + refs))` — and do the same for every
      short section (remediation, references).
    Both leave the document visually correct. Fix the source, never relax the checker — the
    checker is what catches the real overlap defects.

    **Two refinements from a live build (2026-10, CISO360AI) — both cost a rebuild cycle:**

    - **The orphan rule false-positives on numbered prose.** `pdf_layout_check.py` flags any *last body block on a page* matching `^\d{1,2}\.\s+\S`. So a numbered remediation list whose final line is `4. Publish MTA-STS ...` is reported as `ORPHAN HEADING` even though it is ordinary body text. Do **not** chase it by shoving content around — that just moves which item lands last. Change the in-body list marker to `(1)`, `(2)`, … so the block stops matching the heading pattern. Keep the real section headings numbered (`1. Summary`) — only the in-body lists need to differ.
    - **Put the heading INSIDE the `KeepTogether`, not beside it.** `KeepTogether([Paragraph("5. Remediation", H2), *items])` is what actually binds the two. A heading left outside as its own `Paragraph(..., keepWithNext=True)` still orphaned on the live build — the heading sat alone at the bottom of page 2 with its content stranded on page 3. The checker caught it both times; a visual read would not have.

10. **Constant quotation/typography.** Don't mix en-dash in code comments, em-dash in prose, and a raw entity in the header. Normalise on one convention per document; it is the same root cause as rule 7.

    **Concrete fix for the `esc()`'d paths.** In any string that goes through `esc()` — every
    table cell, every `kv()` value — an HTML entity gets DOUBLE-escaped (`&` → `&amp;`) and
    renders as literal text; the geometry checker reports it as `RAW ENTITY &mdash; present in
    rendered text`. Use the raw Unicode character there instead; reportlab passes Unicode
    straight through:

    | entity | write instead |
    |---|---|
    | `&mdash;` / `&ndash;` | `—` U+2014 / `–` U+2013 |
    | `&lsquo;` / `&rsquo;` | `‘` / `’` U+2018 / U+2019 |
    | `&ldquo;` / `&rdquo;` | `“` / `”` |
    | `&hellip;` | `…` U+2026 |
    | `&rarr;` | `→` U+2192 |
    | `&middot;` | `·` U+00B7 |
    | `&bull;` | `•` U+2022 |

    Exception — entities you inject AFTER escaping, or markup you intend reportlab to parse,
    must stay as they are: `code()` appending `&nbsp;` for indentation, and `<br/>` / `<b>` /
    `<font>` tags. Cheapest pre-build sweep: `grep -nE '&[a-zA-Z]+;' gen_*.py` and check which
    hits sit inside an `esc()`d argument (a hit inside a hand-built `Paragraph(...)` is fine).
    Note the reportlab-side trap this creates: `&gt;` inside a hand-built `Paragraph` renders
    `>`, but the same `&gt;` inside an `esc()`d cell renders the literal `&gt;`.

11. **Vendor-facing documents are ENGLISH — including every string that is not body prose.** This
    operator's working notes, briefs and evidence files are Indonesian and that is expected; nothing
    that leaves the machine for a target/vendor is. That covers the PDF title, running header/footer,
    the email subject, the email body and the attachment filename — all of them, in the same language.
    The observed failure: a fully English body shipped with an **Indonesian subject and PDF**, because
    the internal-language filename was reused as the subject and the PDF had been drafted with the
    internal heading conventions. Derive the subject from the deliverable first and name the file after
    it; keep any internal-language copy under an `_INTERNAL_id_` prefix so it cannot be attached by
    accident; and add the language check to the same post-build pass as the entity scan —
    `re.search(r"\b(yang|tidak|adalah|dengan|untuk|pajak)\b", text, re.I)` must be `None` on the
    rendered PDF text, and re-check every staged draft's subject/body the same way.

12. **A disclosure e-mail OPENS WITH AN INTRODUCTION — the operator rejected a draft that went straight
    into the technical content** (*"draft email nya tidak ada perkenalan, lengkapi dulu"*, 2026-10-03).
    A technically complete body is still a rejected deliverable. Required shape, in this order:

    1. Greeting + **who is writing**: name, "independent security researcher", and the channel
       ("I am writing to you through your Responsible Disclosure Program", with its URL).
    2. **Context**: how it was found (assessment of the in-scope asset), that only the operator's own
       test account/data was used, and that nothing is published before remediation.
    3. **"In short:"** — two or three sentences of the issue in plain language, *before* any numbered
       section. The reader must be able to triage from the first screen.
    4. The numbered technical sections (summary, affected asset, root cause, reproduction, evidence,
       impact, remediation).
    5. A closing that offers the reproduction scripts / exact values / a walkthrough, states the
       confidentiality commitment, then signature and contact address.

    The attached PDF does not replace this — the e-mail body must stand alone, because some triage
    queues read the body before they open an attachment.

    **Two additions to that shape, both from an operator rejection (2026-10-12).** Verbatim:
    *"kamu perkenalan, terus jelaskan temuannya, tutup dgn sopan, tanpa tanya reward, kasih nama saya …
    pakai skill humanizer"*. So: (a) the body **never asks for a reward** — no bounty, credit,
    Hall-of-Fame or swag mention anywhere, the programme handles that; (b) the signature is the
    operator's **real name** (this operator: Fauzi Susanto, fzsusanto@gmail.com), not a handle and not
    a bare "researcher".

    **Never ship the staging script's default body.** A generator that still carries a generic stub
    ("Hi, / Findings attached…") produces a rejected deliverable even when the PDF is perfect and every
    verification passed. Fix the *generator*, not just the prose rule: `bug-report-delivery` now makes
    `--body` a required argument and refuses to stage a body missing the intro/channel/signature
    markers, or containing a reward word or an AI-ism. Skeleton to copy:
    `bug-report-delivery/templates/disclosure-email-body.md`. Generalises — when the operator corrects
    an *output shape*, embed the correction in the default the tool falls back to; a rule the agent can
    forget will be forgotten, a required argument it cannot omit will not be.

    **The body has ONE required shape, and the default stub from `stage_finding_draft.py` is NOT it.**
    Operator correction, 2026-10-12, verbatim: *"kamu perkenalan, terus jelaskan temuannya, tutup dgn
    sopan, tanpa tanya reward, kasih nama saya … jgn lupa pdf pocnya yg lengkap dan rapi, pakai skill
    humanizer"*. Staging with the script's generic body ("Hi, / Findings attached. / … / Fauzi
    Susanto") is a rejected deliverable even when the PDF is perfect. Required order:

    1. greeting, who you are, and the channel: "My name is <operator's real name>. I am an independent
       security researcher, and I am sending this report through your responsible disclosure programme
       at <policy URL>."
    2. what you found, with the exact command and the exact value it returned.
    3. an explicit sentence that nothing was changed and the report is not shared with anyone else.
    4. a polite close offering the raw evidence / a walkthrough / to retest a fix, then the operator's
       **real name and contact address** as the signature.

    Hard bans in the body: no reward, bounty, credit or Hall-of-Fame request; no "I hope this helps";
    no placeholder identity. Pass every body through the `humanizer` skill and assert it mechanically
    before staging — `[t for t in ["\u2014","\u2013","delve","pivotal","leverage","seamless"] if t in body] == []`.
    **Run the banned-word list against the body with the program's own URLs removed first.** A scanner over
    the raw body flags `bounty` inside the policy URL every time (`…/en/bounty-terms`), and a naive fix
    (dropping the channel sentence) removes the very reference the introduction is required to carry. Strip
    URLs before the assertion — `scan = re.sub(r"https?://\\S+", "<url>", body)` — then require the intro's
    channel sentence separately (`"responsible disclosure programme" in flat`). Same rule for `credit`
    (matches "credits" in a product name) and `reward` (matches "rewarding"): scope the check to
    *request-shaped* phrasing, not the substring.
    The signature is the operator's real name (this engagement: **Fauzi Susanto**, fzsusanto@gmail.com),
    never a handle and never the word "researcher" on its own.

    **The reward gate must scan a URL-STRIPPED copy with WORD BOUNDARIES — the naive substring version
    rejects the most common correct body (false positive caught 2026-10-13).** Bare `in body.lower()`
    matching made the gate fire on the program's own policy URL:

    ```
    BODY REJECTED (rule 0c) — banned tokens: ['bounty', 'swag']
    # ...the "bounty" was inside https://public-jsmd.s3.eu-central-1.amazonaws.com/Bug-Bounty-Policy-1.3.pdf
    # ...and "swag" was inside the product name "Swagger UI"
    ```

    Strip URLs first, then match whole words:

    ```python
    scan = re.sub(r"https?://\S+", " ", body.lower())
    reward = [t for t in ("bug bounty", "bounty", "reward", "hall of fame", "swag", "credit")
              if re.search(r"\b" + re.escape(t) + r"\b", scan)]
    ```

    Then re-run the same check over every body already written — it must come back `NONE` on all of them.
    When a gate rejects your own correct work, **fix the gate and validate the fix**; do not anonymise the
    policy citation to appease it. A gate that forces you to delete the program's own URL is broken, and
    leaving it broken costs the next session the same detour.

13. **Attach the PoC PDF to the staged draft, and verify the ATTACHMENT — not just the body.**
    (2026-10-03: an operator asked for the PoC as a PDF and it had to be attached to the *existing*
    draft, so staging must be repeatable.)

    **A read-back that checks the attachment but NOT the recipient is incomplete.** The verification
    list for every staged draft must include `To:` (see rule 13's sibling note above) alongside
    filename, `%PDF-` magic, sha256 and size — the operator caught a correct-attachment /
    empty-recipient draft that had passed all four attachment checks.

    - Add one sentence to the body pointing at the attachment ("The full proof of concept, with
      reproduction steps, evidence and impact, is attached as a PDF."). The operator noticed when it
      was missing; the body must not silently omit the deliverable it is covering.
    - Stage as `multipart/mixed`: `msg.set_content(body)` then
      `msg.add_attachment(pdf.read_bytes(), maintype="application", subtype="pdf", filename=pdf.name)`.
      Attachment filename in English (rule 11).
    - **Read the draft back** and compare `sha256(attached bytes)` against the local file, and assert the
      attachment begins with `%PDF-`. Equal sizes are not enough; a `%PDF-` magic check plus hash equality
      is the cheap pair that catches a stale attachment.
    - **Two readback traps that both look like a passing verification.**
      (a) `email.message_from_bytes(...)` returns an `email.message.Message`, **not** an `EmailMessage`,
      so `msg.get_body(...)` raises `AttributeError: 'Message' object has no attribute 'get_body'`.
      Walk the parts instead:
      ```python
      body = ""
      for part in got.walk():
          if part.get_content_type() == "text/plain" and not part.get_filename():
              body = part.get_payload(decode=True).decode("utf-8", "replace")
      ```
      (b) The body is **hard-wrapped** (~95 cols), so a phrase assertion silently fails when the phrase
      straddles a line break — e.g. `"accounts and data I created myself"` came back `FAIL` on a body that
      contains it verbatim. Collapse whitespace first and run every phrase check on that:
      ```python
      flat = " ".join(body.split())
      assert "accounts and data I created myself" in flat
      ```
      Report the readback as a per-check `OK/FAIL` list (greeting, intro, VRT path, attachment mention,
      signature, english-only, no placeholders) rather than one aggregate — the single-aggregate version
      hid which assertion failed and cost a re-run.
    - **A transient `imaplib` failure is a retry, not a verdict.** Connecting to `imap.gmail.com` a few
      times in quick succession returned `imaplib.IMAP4.abort: socket error: EOF`. Wrap login in a small
      retry loop (4 attempts, ~20 s apart) before concluding anything about the mailbox.
    - **Two traps inside the read-back step itself** (both hit 2026-10, Octopus engagement):
      (a) `email.message_from_bytes()` returns a `Message`, which has **no `.get_body()`** — calling it
      raises `AttributeError`. Walk the parts yourself:
      `for part in m.walk(): if part.get_content_type() == "text/plain" and not part.get_filename():`
      (b) the body is **hard-wrapped at ~95 chars**, so a phrase assertion like
      `"accounts and data I created myself" in txt` returns a **false FAIL** when the phrase straddles a
      wrap. Collapse whitespace first — `flat = " ".join(txt.split())` — and run every body check against
      `flat`; keep `txt` only for the character count. Otherwise you will "fix" a draft that was correct.
    - `IMAP4_SSL(...).append()` can raise `socket error: EOF` from Gmail when several logins happen
      back-to-back (stage → verify → re-verify). Wrap the connect in a small retry with a delay instead of
      treating it as a failed draft.
    - A staged draft with an **empty `To:` is a FALLBACK, not the default** — and the operator rejects it
      as one. Before leaving `To:` empty, go and look for a published address on the program's own page;
      a "web-form" program almost always also publishes a `mailto:`. **Correction from the operator
      (2026-10-08), verbatim: *"alamat email tujuannya mana, gkad d draft nya"*** — a draft was staged
      with an empty `To:` because the brief pointed at a Google Form, while the same brief page carried
      `support@<domain>` in its security section. The operator does not read an unsent draft with no
      recipient as "paste-ready"; he reads it as unfinished.
      ```bash
      curl -sL "<program-page>" | grep -oiE "(mailto:[^\"'<>) ]+|[a-zA-Z0-9._%+-]+@<domain>)" | sort -u
      ```
      Set `To:` to that address and keep the form URL in the BODY as the alternate channel — both
      channels are real and saying so costs one line. Only leave `To:` empty when the page genuinely
      publishes no address (a pure Bugcrowd/H1 web submission), and then say so explicitly in the
      hand-over.
    - Rebuild-and-replace (delete the old draft, append the new) whenever the PDF changes: a fixed build is
      a different byte size (16002 -> 16016 B in the session that found this).
    - **Stage idempotently from a KEYED state file, and self-heal by subject.** Keep one JSON state
      file mapping `finding-id -> {draft_id, subject, to, attachment}` and upsert per id, so re-running
      the whole batch updates drafts *in place* instead of appending duplicates. Two failure modes this
      fixes, both seen live: (a) if the state file is ever lost or rewritten, a blind upsert mints a
      **second** draft for every finding — so before creating, look the subject up
      (`drafts().list(userId="me", q='subject:"<exact subject>"')`) and ADOPT the existing draft id;
      (b) an autonomous loop that re-runs on a schedule otherwise accumulates duplicates silently.
      Print one line per finding on write —
      `[F1] draft=<id> att=<name> bytes=<n> magic=True hash=True` — so a partial run is visible in the
      transcript instead of inferred.
    - **"One finding = one draft + one PDF" is a structural property, not a habit.** Drive the batch from
      the findings store and have the renderer SKIP severities the operator excludes (e.g. skip INFO
      entirely, logging it only as a coverage note), so the rule cannot be broken by hand. The same loop
      emits one PDF per finding and attaches each to its own draft.
    - **When a scheduled loop feeds this pipeline:** a generic `schedule: '15m'`-style value can be read
      as a ONE-SHOT — the job runs once and reports `state=completed`. For a recurring autonomous audit
      pass, give an explicit cron expression (`*/15 * * * *`) and check the created job's
      `schedule`/`repeat` fields in the response before trusting it.

14. **A literal ampersand in a hand-built `Paragraph` needs `&amp;`.** `tbl()` escapes cells for you;
    `P()` / hand-built narrative paragraphs do **not**. Session case: the prose cell
    "the key SHARED_SECRET&CLIENT_SECRET" rendered as `SHARED_SECRET&CLIENT;` — reportlab appended the
    missing semicolon — and it was the *only* defect the validator found (the `&[a-zA-Z]+;` scan).
    It is invisible in a visual read, so treat it as the expected first failure on any new generator:
    write `&amp;` in hand-built strings, rebuild, re-run the scan until it reports `NONE`.

15. **Check the program's accepted report FORMAT before attaching anything, and render a PNG
    supplement when PDFs are rejected.** Some briefs state it outright: *"Reports must be PLAIN TEXT
    (images/videos ok as supplement). PDF/DOCX → rejected."* In that case the plain-text body **is**
    the submission and the PDF is only an internal record — attaching the PDF as the deliverable
    risks rejection for format, not for content. Produce per-page PNGs of the same PDF, which is the
    artifact such a program explicitly accepts, and state in the handoff which file goes where:

    ```python
    import pymupdf                      # NOT pdf2image - see Tooling notes
    doc = pymupdf.open(pdf_path)
    for i, page in enumerate(doc, 1):
        page.get_pixmap(dpi=150).save(f"{pdf_path.stem}-p{i}.png")   # A4 @150dpi = 1241x1754
    ```

    Sanity-check the renders by file size spread (a uniform-size set or a near-zero page means a
    blank render); do not use a vision model to QA them (see the geometry section).

16. **Draft read-back has three traps — all three produced a FALSE failure in one session.**
    Verifying a staged IMAP draft is mandatory (rule 13), but the verification script itself lies if
    written naively:
    - **`email.message_from_bytes` returns `Message`, not `EmailMessage`.** Calling
      `m.get_body(preferencelist=("plain",))` on it raises
      `AttributeError: 'Message' object has no attribute 'get_body'`. Walk the parts instead:
      `next(p for p in m.walk() if p.get_content_type()=="text/plain" and not p.get_filename())`.
    - **Collapse whitespace before phrase assertions.** A body wrapped at ~95 columns splits
      `"accounts and data I created myself"` across a newline, so a literal `in` test reports FAIL on
      a complete body. Assert against `" ".join(txt.split())`, not `txt`.
    - **IMAP throttling on rapid repeat logins.** Several back-to-back `IMAP4_SSL` login/logout
      cycles returned `imaplib.IMAP4.abort: socket error: EOF`. Wrap connect+login in a retry with a
      ~20 s backoff; do not conclude the mailbox is unreachable, and do not re-`append` (rule 13's
      replace-not-append exists for exactly this).
    Also verify the body carries what the program needs, not just that it exists: an external
    submission body must open with an introduction (rule 12), name the channel/program, and — when
    the platform rates by taxonomy — carry the category path, variant and default priority verbatim.

17. **Gmail draft mechanics — three traps that each look like a failed delivery.**

    - **`drafts().update()` can return `"Message not a draft"` (HTTP 400).** That means
      the id you stored is a *message* id, not a *draft* id — it happens when one code
      path records `messages().send/get` output into the same state file the draft path
      reads. Catch the 400 and fall through to `drafts().create()`, then write the new
      draft id back. Only ever persist the `id` returned by `drafts().create()/update()`.
    - **`format="metadata"` does NOT expose attachment parts.** Auditing a draft with
      `drafts().get(format="metadata")` and counting `payload.parts[].filename` returns
      **0** for a draft that genuinely carries the PDF — it reads as "attachment missing"
      and sends you chasing a non-bug. Attachment presence is only visible on
      **`format="raw"`**: base64-decode `message.raw`, walk the parts, compare
      `sha256(part.get_payload(decode=True))` against the local file, and check the
      `%PDF-` magic. That raw check is authoritative; use metadata for subjects only.
    - **Do not mix the two shapes.** `format="raw"` + `email.message_from_bytes()` is
      correct, but the result is a `Message` with no `.get_body()`.

    **State-loss self-heal (required for any multi-draft pipeline).** Before creating a
    draft, query the mailbox for one already carrying the same subject and adopt its id:

    ```python
    if not did:
        found = svc.users().drafts().list(
            userId="me", q=f'subject:"{subject}"', maxResults=5).execute()
        for cand in found.get("drafts", []):
            did = cand["id"]; break
    ```

    Without this, a single state reset silently mints a duplicate draft for every
    finding — and because both copies look correct, nobody notices.

    **After EVERY batch, count the drafts in the mailbox — do not trust per-finding ids.**
    The self-heal above is not sufficient on its own: observed 2026-10-08, a re-stage after the
    PDF changed reported `[F1] created` / `[F2] created` (not `replaced`), because the stored
    draft ids no longer resolved and the code correctly fell through to `drafts().create()`.
    Each individual write looked right; the *folder* was the thing that was wrong. Enumerate
    and assert the count, then also confirm no OTHER draft shares the subject:

    ```python
    all_d = svc.users().drafts().list(userId="me", maxResults=100).execute()
    n = len(all_d.get("drafts", []))                  # record this BEFORE and AFTER
    # per-finding: list by exact subject, assert exactly ONE id per finding
    for subj in SUBJECTS:
        hits = svc.users().drafts().list(
            userId="me", q=f'subject:"{subj}"', maxResults=25).execute().get("drafts", [])
        assert len(hits) == 1, f"{len(hits)} drafts share the subject: {subj}"
    ```

    Read each hit's `?format=raw` attachment size and keep the copy matching the CURRENT local
    file; delete the stale draft ids explicitly (`DELETE /drafts/<id>`). Two further notes:
    - **The mailbox is shared.** The operator's own drafts live in the same folder — scope every
      list/delete to your own subjects. A blanket "delete everything in Drafts" is never correct.
    - **Report the count in the handoff** (`N findings → N drafts`), not just the ids. `N` is the
      number that proves RULE 0 held; the ids only prove the files exist.

18. **Never name an audit helper after a Python stdlib module.** A file called
    `selectors.py` sitting next to the generator shadows the stdlib `selectors` module,
    so an unrelated script in the same directory dies with a stack trace that points at
    *its own* `import asyncio` — because `asyncio` imports `selectors`. The failure looks
    like a broken dependency, not a naming collision. Rename to something scoped
    (`dep_selectors.py`) and re-run. Same trap applies to `types.py`, `queue.py`,
    `token.py`, `code.py`, `test.py`, `json.py`, `email.py` and friends.

19. **If the program's policy requires PGP-encrypted submissions, encrypt the submission — don't send a plaintext PDF.** Read the policy text before staging; a sentence like *"please use our PGP public key to encrypt any email submissions"* changes the deliverable shape: encrypt the report body + its PDF into an ASCII-armored `.asc` and attach that, with a plaintext cover note (greeting, policy URL, their key fingerprint, "encrypted submission attached", signature — no vuln detail). The PDF therefore rides inside the encrypted payload, not as a `.pdf` attachment; say so in the hand-off. Full flow (armor-rebuild traps, MSYS `GNUPGHOME`, recipient-subkey check, stage-new-then-delete-old) in `references/pgp-encrypted-submission.md`.

### The `?rest_route=` bypass form must be tested before an authz claim — and reported as a control when it fails
**When claiming a REST route is exposed (or protected) on WordPress, test the same route through all three
reachable request shapes before writing a line.** `/wp-json/<route>`, `/?rest_route=/<route>` and
`/index.php?rest_route=/<route>` reach the same handler through different front-end paths, so a path-based
rule shows up as a 200 on one shape and a 404/403 on another. Observed 2026-10-13 (mydays/JSMG): the users
list answered **200 on all three shapes** (that is the real finding, MD-C5), while the embedded-MCP routes
answered **401 / 403 `invalid_nonce` on all three** — which is the *control* that proves the MCP permission
layer is genuine and not just a path rule someone forgot.

- Failing to test the alternate shapes is how a *missing path rule* gets written up as a *permission bug*.
- Passing this test is also how you refuse a finding honestly: "the `?rest_route=` form returns the same
  401, so the refusal is in the permission callback, not the path" is a sentence a triager will accept.
- Attach the alternate-shape evidence to the claim either way — it is the cheapest credibility you can add
  to a `rest_forbidden` / `404` / `200` statement.

### Verify the REPORT SECTION TITLES, not just that the content exists — an impact paragraph filed under a different heading scores as "no impact".
    Observed 2026-10-13 (mydays engagement, all four findings already staged and layout-clean): one
    report's impact prose lived under `## 6. Why the <component> matters`. Every content check passed —
    `problems=0`, entity scan, token round-trip, `Impact`-ish prose present — but a triager scanning the
    section list sees no Impact section, and the operator's own review question was *"dlm draft nya jg udh
    ditulis impactnya?"* (is the impact written in the draft?). It was, and the honest answer still had
    to be "the section is titled otherwise".
    Cheap gate, run it on the rendered text of every finding PDF before staging:
    ```python
    full = "\n".join((p.extract_text() or "") for p in PdfReader(pdf).pages)
    for need in ("Impact", "Remediation", "References"):
        assert need in full, f"{pdf}: no '{need}' section heading"
    ```
    Prefer renaming the heading to a plain `N. Impact` over adding a second section — and when you
    rename, say so to the operator, because the fix changes the PDF, which means the draft must be
    **re-staged** (delete the old draft, stage the new one) or the vendor receives the pre-fix copy.

21. **Wrap long CODE-BLOCK lines in the staging generator itself — an unwrapped curl line is an
    `OUT-OF-MARGIN` defect that the operator reads as an untidy PoC.**
    `stage_finding_draft.py`'s `Preformatted` code style is Courier 7.6 pt between an 18 mm / 16 mm
    margin, which fits about **92 characters**. A repro command longer than that leaves the frame and
    `pdf_layout_check.py` reports `p2 OUT-OF-MARGIN '160' x0=562.7 x1=576.4 (page W=595)` (observed
    2026-10-13). Fix it in the builder rather than by hand-wrapping every markdown block — wrap on the
    last space before the limit, indent the continuation, and leave short lines untouched:
    ```python
    CODE_WRAP = 92
    wrapped = []
    for cl in buf:
        while len(cl) > CODE_WRAP:
            cut = cl.rfind(" ", 0, CODE_WRAP)
            if cut < 40:
                cut = CODE_WRAP          # unbreakable token: hard split
            wrapped.append(cl[:cut])
            cl = "        " + cl[cut:].lstrip()
        wrapped.append(cl)
    ```
    Note the same fix was needed twice in one day across two different generators — if you write a new
    markdown→PDF path, port this loop into it before the first build, not after the first defect.

22. **Sending staged drafts: a spaced sequence needs a DISCONNECTED sender plus a send log — never a
    foreground sleep loop.**
    Operator instruction 2026-10-13: *"ok kirim, sesuai saran kamu, kasih jeda 30 menit setiap send
    draftnya, lalu lanjut deepdive lg"* — send the approved drafts in order, 30 minutes apart, and keep
    working. Shape that satisfies both halves:
    - **staging ≠ sending, and the sender is a separate script.** The stager already refuses a body that
      fails the shape gates; the sender's job is the *pre-send* gate: look the draft up by subject, assert
      exactly one hit, `format="raw"` read-back, assert `To:` and `sha256(attached) == sha256(local file)`
      — and **abort that item** if any check fails, so a stale draft can never ship (the send-vs-fix race
      in rule 13 is exactly this failure). Then `drafts().send(userId="me", body={"id": did})`.
    - **run it detached**, `background=true` with `notify_on_complete=true`, `SEND_GAP` from an env var,
      and append one timestamped line per send to `send-log.txt`. A foreground `sleep 1800` per draft ties
      up the session for 90 minutes and loses the log if the call is cut.
    - **the log is the deliverable to the operator** (`SENT <id> draft=… msg=… pdf=… <n>B sha=… to=…`),
      not a claim about what "should" have gone out. Report the schedule (`C2 ≈00:53, C3 ≈01:23`) so the
      operator can check the mailbox independently.
    - while it runs, keep doing read-only work (deepdive) — but do NOT hammer the same hosts hard enough
      to trip their edge protection; see the rate-limit note in `bug-bounty`'s WordPress reference.

