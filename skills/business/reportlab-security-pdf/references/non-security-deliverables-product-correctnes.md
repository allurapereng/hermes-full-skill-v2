# Non-security deliverables (product-correctness / calculation reports)

## Non-security deliverables (product-correctness / calculation reports)

The same generator, styles, layout rules and verification pipeline carry over when what you are
writing up is not a vulnerability at all — wrong arithmetic, a missing compliance warning, a
disclosure/coverage gap. Two things change:

1. **Label it so it cannot be read as a vulnerability report.** Running header, document title and
   the email subject all say what it is, e.g. `… - tinjauan akurasi taksiran pajak (ronde kedua,
   bukan laporan keamanan)`, and the opening paragraph states that it is about whether the numbers
   are right and that no claim or payment request is attached. Keep the running header ASCII
   (rule 7) and keep the severity-honesty table in spirit: state the *direction* of each error
   (overstates vs understates the charge) and who is affected.
2. **Add a "what is correct" section.** A correctness report that lists only defects reads as an
   attack; listing the hand-computed matches next to the product's own figures is what makes the one
   real bug credible. Same table style as the severity table.

Everything else is unchanged: `esc()` inside every cell wrapper, no watermark, single-source-of-truth
constants, two-pass build for `Page X of Y`, then `scripts/pdf_layout_check.py`. A 3-page
non-security report built this way passed with `problems=0` on the first build.

Placement note: keep the generator beside the deliverable and resolve output paths from the script's
own directory (`ROOT / "laporan" / "x.pdf"`). If the draft/e-mail builder that attaches the PDF lives
in a different subdirectory, give it its own path constant — reusing a relative `ROOT` from the other
script silently points at a directory that does not exist.

