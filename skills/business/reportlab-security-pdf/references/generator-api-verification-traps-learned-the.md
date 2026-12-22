# Generator API + verification traps (learned the hard way)

## Generator API + verification traps (learned the hard way)

- **Pass the story explicitly to the document factory.** The multi-finding section above shows
  `make_docs(out, header_left, header_right, title, subject)` returning `run(story)`. If your `run` closes over a
  module-level `story`, calling it from a generator whose story lives in *another* module raises
  `NameError: name 'story' is not defined`. Use the explicit signature
  `make_docs(out, header_left, header_right, title, subject, story) -> (path, pages)`.
- **`pdf_layout_check.py` bans WORDS, not just geometry.** `BAD_WORDS` is whole-word matched for `watermark`,
  `draft`, `template`, `evaluation copy`, `sample`. So the report prose must avoid them: do not call your own
  document a "draft", and watch domain vocabulary — Morpho's "conversion sample" trips `sample`. Fix the prose, never
  relax the checker.
- **Always pass `--tokens`** with the researcher name, `Page 1 of`, and the finding id. That turns the run into a
  content check as well (metadata actually rendered, two-pass footer actually applied, finding id present).
- **Record the egress IP honestly.** Metadata must carry the IP used when the finding was made. If the egress
  rotates, record the `api.ipify.org` value and label it as the egress — do not silently pick one. Real case:
  Cloudflare WARP gave `104.28.226.245` from ipify while `ip-api.com/json` reported a *different* `query` value in
  the same session; the honest entry is
  `104.28.226.245 (Cloudflare WARP egress, Medan, Indonesia)`.
- **Run the language gate on the RENDERED text**, not the source file: extract per-page text with pypdf/fitz and
  assert no non-English words survive (`\b(yang|tidak|adalah|dengan|untuk|laporan|temuan|silakan)\b` for
  Indonesian). Source-only checks miss strings that reach the page through a table cell or a running footer.
- **For a bounty submission, give the PDF a section that pre-empts the platform's exclusion clause.** A report that
  answers the triager's rejection argument inside the document is worth far more than one that only states the bug.
  Clause and two-prong rebuttal pattern: `bug-bounty/references/sherlock-program-rules.md` §4.

