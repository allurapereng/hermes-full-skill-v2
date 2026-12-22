## THE DELIVERABLE MUST BE SELF-CONTAINED

A report whose body says "attached PoC `foo.py`" while only the PDF is attached is a defect the
triager hits before they read a single finding. Rules that caught a real miss (2026-10, wallet audit):

- **Never reference a file the recipient does not receive.** Grep the final body for "attached",
  "see the PoC", "appendix", and any filename; every mention must resolve to something actually
  attached or inlined in that same artifact.
- **Prefer inlining the PoC into the PDF** — an "Appendix — PoC" section carrying the runnable
  script / the crafted request / the raw trace. Then one artifact is complete and survives being
  forwarded or re-attached by someone else.
- **Ship both forms when you have them:** a prose reproducer proves the behaviour; a drop-in test
  (e.g. a JUnit class that goes red on the current build) proves the fix. Label the expected result
  (which assertion fails today).
- Keep the report SHORT and the PoC in the appendix — the body states finding + steps + impact,
  the appendix holds the code.

When the operator wants per-finding deliverables, each PDF must stand alone; the cross-finding
summary table belongs in the local combined artifact, never in an outbound body (see
`email-automation`: one finding = one PDF = one draft).

---

