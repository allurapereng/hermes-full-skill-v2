# Explaining findings back to the requester (second audience)

## Explaining findings back to the requester (second audience)

The vendor report and the chat reply to the user are **different documents**. A pentester who
runs a long session will otherwise receive a wall of terminology; that is not a display of
rigour, it is a handoff failure. This user in particular asks for plain language — *"cba jelaskan
dengan kalimat sederhana"* — so lead with the plain version.

Shape that works:

1. **Verdict first, one line.** "No bounty-grade finding; one low validation gap; one tax-logic
   gap." Nothing before that.
2. **What is safe** — short bullets of the controls you actually broke on. This is what the user
   needs to decide whether to keep digging.
3. **What is broken**, per item, in this order: what happens → who is affected → how bad.
   Leave field names, action ids, digests and wire formats for the artifact file; keep one
   concrete number per claim, because a single real figure beats three paragraphs of description.
4. **Answer what they explicitly asked about**, in its own block, including the honest
   "no, I could not reach that, here is the gate that stopped me."
5. **Next steps as a short choice list**, not a menu.

Rules for the plain version:
- Describe the *consequence*, not the mechanism: "the app cannot record that you sold half a
  property in June, so the yearly figure is wrong either way" — not "the ownership share is a
  scalar with no effective date".
- No jargon in the headings. "Problem 2 (main) — A property that changes hands mid-month cannot
  be recorded", not "Missing date-effective ownership partitioning (CWE-840)".
- **Never inflate, and never let a dead number live on.** If a finding was downgraded during the
  session, say so and say why, so the user does not act on the earlier figure. If something is
  unverified, label it as unverified in that same sentence, every time.
- Keep the heavy version (evidence tables, raw numbers, tool logs, per-request traces) in the
  artifact on disk and give the user the path. Do not paste it into chat.

