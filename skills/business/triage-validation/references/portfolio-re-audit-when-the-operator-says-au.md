# PORTFOLIO RE-AUDIT — when the operator says "audit ulang semua temuan"

## PORTFOLIO RE-AUDIT — when the operator says "audit ulang semua temuan"

Recurring request: re-audit every stored finding, raise what deserves raising, and confirm each one is worth
reporting. Run it as a batch procedure, not as N separate ad-hoc reviews.

1. **Inventory from the index file, never from memory.** Read the machine-built findings index
   (`queue/FINDINGS-INDEX.json` or equivalent) and print severity · target · artefact path. Memory summarises;
   the index is the artefact list.
2. **Collapse duplicates BEFORE counting.** One bug frequently leaves several artefacts — a `FORM-*`, a
   `DRAFT-*` and a `FORMAL-CHAOS-EVIDENCE` for the same defect. One bug = one row; list the artefacts on that
   row. A count inflated by artefact count misleads the operator about the portfolio.
3. **Re-run the evidence, do not re-read the summary.** Contracts: run the local harness (`forge test`,
   the project's test suite, `poc/run.sh`) and quote the pass/fail counts. Web: re-probe live read-only, 3× plus
   a negative control. Anything you cannot re-run gets the explicit label **"tidak teruji ulang" + reason**.
4. **Classify every row into exactly one bucket:** `LAYAK` (valid + reportable now) · `LAYAK-TAPI-OOS`
   (real but excluded by this program's policy) · `TIDAK-VALID` (evidence does not hold) · `DUPLIKAT-RISIKO`.
   One line of reason each — no paragraphs.
5. **Escalate only under "Raising severity is its own claim"** (`artifact-backed-claims`): new impact-class
   evidence, live + fresh-instance run, negative control inside the same test. Never escalate from code reading
   or from the operator's enthusiasm.
6. **Close with one audit ledger** (single file): the four-bucket table, the escalation evidence with raw
   numbers, and — for every row that is not `LAYAK` — the exact test that would change its verdict.
7. **Write the verdict in machine-readable form too** (`queue/AUDIT-VERDICT.json`: buckets + the missing
   test per finding) so the alerting/prioritisation engines and the next session consume it instead of
   re-auditing. After raising a severity, update the `Severity:` line in EVERY artefact of that finding —
   the index parses severity per file and a stale line in a sibling artefact silently resets the class
   (and the >=Low instant alert never fires on the raised value). Escalation evidence recipes — on-chain
   privilege facts, in-test negative controls, and the cases where you must NOT escalate:
   `references/severity-escalation-evidence.md`.

**Parallelise with the fan-out rule, keep contracts local.** Web/web3 rows can go to subagents (≤4 concurrent,
see `subagent-driven-development`); contract rows whose harness already lives on this host are faster run by the
parent, because the harness needs its `lib/` restored and its numbers quoted verbatim
(`audit-tooling-pitfalls` → Foundry setup pitfalls).

---

