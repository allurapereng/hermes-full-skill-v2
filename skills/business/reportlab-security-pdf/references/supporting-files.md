# Supporting files

## Supporting files

- `references/gmail-message-id-rest-path.md` — ⛔ **the Message-ID trap fires on the REST
  `drafts().create()` path too, not just IMAP `append`** (hit live 2026-10-13): staging report B with a
  raw MIME built by `EmailMessage()` and no `Message-ID` silently REPLACES report A — both `create()`
  calls return success. Fix (`make_msgid()` + `Date`), the "stage N then assert N subjects in one pass"
  rule, and why `Message-ID: NONE` in the metadata view is NOT evidence of a missing header.
- `references/per-finding-draft-pipeline.md` — running RULE 0 (1 finding = 1 draft = 1 PDF) at
  engagement scale: the `findings.json -> build -> sync_drafts` chain, draft-state idempotency,
  the **raw-REST drafting path** (when the google-workspace wrapper has no `draft` command and
  google-api-python-client is not installed), the `?format=raw` read-back trap, and the
  harness traps (MSYS paths, secret-shaped-assignment rewriting) that cost time.
- `references/sequenced-disclosure-sending.md` — the SEND phase (rule 22) in depth: how to recover a
  batch whose runner died mid-way **without double-sending to the vendor** (send-level idempotency via
  a SENT-folder check, not the runner's own log), the pre-send attachment re-hash, retrying
  `ConnectionAbortedError [Errno 10053]` host-side socket aborts, deduping drafts by which one matches
  the current local PDF, the final independent SENT audit, and the false-FAIL checker traps
  (`bounty` inside a cited policy URL; `swag` inside "Swagger UI").
- `references/pgp-encrypted-disclosure.md` — when the program's policy requires its PGP public key
  ("use our PGP public key to encrypt submissions"), encrypt the submission (report body + PDF) into
  an armored MIME and stage that as the draft attachment with a plaintext cover note. Includes the
  HTML-wrapped-armor extraction trap, the `GNUPGHOME` MSYS-path trap, and the RULE 0 adaptation
  (the PDF rides *inside* the ciphertext, not as an open attachment). Apply to EVERY finding's draft
  for a PGP-required program, not just the first.

**If the vendor comes back asking for a video PoC instead of / in addition to the PDF**, switch to the
`poc-video-production` skill. Two things carry over directly: (1) re-run the exploit chain before
building anything — a report can describe behaviour the live target no longer has, and a video
faithfully animating a stale claim is worse than no video; (2) the "do not QA rendered output with an
auxiliary vision model" rule applies to video frames too — sample pixels and read the DOM instead.

- `scripts/md_to_report_pdf.py` — reusable generator: markdown report -> PDF (headings, bullets, bold/inline code, wrapped fenced code, two-pass "Page X of Y"). Use it instead of hand-transcribing an existing markdown report; then run the layout checker.
- `scripts/make_evidence.py` — turn a raw console transcript into a legible dark-terminal evidence PNG (strips ANSI, auto-wraps, highlights RESULT lines). Batch mode: `python scripts/make_evidence.py raw/`.
- `scripts/render_transcript.py` — **verbatim** renderer for transcripts `make_evidence.py` mangles (shell sessions, `forge test` output, command/diff transcripts). Measured failure of the alternative: 35 lines rendered as 11, and a code-diff transcript rendered as **1 line** (title bar over an empty image) while still reporting success. Use `make_evidence.py` for test-runner stdout; use this for anything whose commands and raw output ARE the evidence. `python scripts/render_transcript.py <raw.txt> <out.png> "Optional Title"`. Verify by size spread across a batch — uniform sizes mean blank renders.
  **It only keeps lines matching `^PoC |^\[|^RESULT|^-----`** — right for a test runner,
  wrong for a shell transcript or a code diff, which it reduces to a near-blank image while
  still reporting success. For anything that is not a test-runner stdout use
  `scripts/render_transcript.py` instead (verbatim render, colour by role, same legibility
  constants). Pick by content, not by habit: a `forge`/`pytest` transcript → `make_evidence`;
  a curl session, a `git diff`, a before/after code comparison → `render_transcript`.
- `scripts/render_transcript.py` — verbatim shell/diff transcript → evidence PNG (`<raw.txt> <out.png> ["title"]`). Use when `make_evidence.py` would filter the evidence away. Verify by pixel height (`~31 px/line`) and a non-uniform size spread across the set.
- `scripts/reportlab_verify.py` — post-build verification snippet (artifact/metadata/image/watermark checks).
- `references/gmail-rest-draft-staging.md` — stage a report draft WITH its PDF attachment via the Gmail REST API (raw MIME) when the `gws`/`google_api.py` wrapper has no draft subcommand; includes the `?format=raw` read-back trap, the attachment `%PDF-`+size verification, whitespace-collapse for phrase checks, and delete-by-draft-id cleanup.
- `references/pgp-encrypted-submission.md` — when the program's policy says *"encrypt submissions with our PGP public key"*: extract+import their key from the policy page (armor-rebuild traps), encrypt the body+PDF into an ASCII-armored `.asc`, stage the draft as a plaintext cover note + `.asc` attachment, verify the recipient subkey with `gpg --list-packets`. The PDF rides **inside** the encrypted payload, not as a `.pdf` attachment — note that deviation in the hand-off.
- `references/pgp-encrypted-disclosure-submission.md` — when the vendor's VDP REQUIRES PGP: encrypt the whole submission (body + PDF) into a `submission-<F>.asc` MIME and attach THAT to the draft (plaintext cover note only). Includes extracting a PGP public key from an HTML policy page (armor reconstruction), the MSYS `GNUPGHOME` path trap, encrypt-to-encryption-subkey + `gpg --list-packets` check, and the raw-read-back verification.
- `references/pgp-required-programs.md` — when a program's brief REQUIRES PGP-encrypted submissions: extract the inline key from the policy HTML, import, encrypt the inner MIME (body + PDF) to their key, stage a plaintext cover note + the `.asc`, and the verification pass. Includes the `GNUPGHOME`-must-be-MSYS-path trap and the truncated-heredoc trap.
- `scripts/pdf_layout_check.py` — deterministic geometry/token QA (collisions, out-of-margin text, orphan headings, oversized table-cell words, raw entities, watermark tokens, JPEG neighbour sanity). Run it on every generated PDF before delivering; it is what catches *"tulisan tertimpa"*.
- `references/disclosure-draft-pipeline.md` — the multi-finding harness that makes RULE 0 structural: a `findings.json` source of truth plus one PDF generator and one draft/attach sync script, the recurring-loop prompt shape, the four verification gates, and the cron `"15m"` one-shot trap that silently killed a loop.

