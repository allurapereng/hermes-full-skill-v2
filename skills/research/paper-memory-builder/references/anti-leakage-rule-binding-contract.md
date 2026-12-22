# Anti-leakage rule (binding contract)

## Anti-leakage rule (binding contract)

> - **Empirical claims** (`dataset_output` / `run_receipt`, or any experimental/quantitative assertion) with empty or absent `evidence_artifacts` MUST use `status: gap` plus a non-empty `gap_reason` — **never** `status: draft` or `status: supported` (never use `manuscript_anchors` like `"Introduction §1"` to self-anchor an unbacked empirical claim; `sentence_in_manuscript` records where a claim is stated, whereas `manuscript_anchors` is strictly for evidence-bearing passages).
> - **Non-empirical claims** (`evidence_type` in `source_passage | formal_proof | qualitative_coding | conceptual_mapping`, including untyped `status: draft` non-empirical claims) may omit `evidence_artifacts` (or use `[]`) only when `manuscript_anchors` (`minItems: 1`) points to the supporting passage, proof, coding excerpt, or conceptual mapping.
> - **`status: supported`** always requires explicit `evidence_type` plus verifiable `evidence_artifacts` (or typed `manuscript_anchors` for those four non-empirical types; `evidence_type: run_receipt` requires a valid run receipt).
> - **Editorially removed claims** use `status: rejected` and may omit evidence or use `[]`, without `gap_reason`.

This contract prevents unsupported claims from leaking into the downstream
writing/audit pipeline as evidenced prose:

- **Unbacked empirical claim** (e.g., intro claim with no matching experiment/artifact output) → `status: gap` with a non-empty `gap_reason` (surfaced downstream as `[MATERIAL GAP]`).
- **Provisional claim** (empirical claim with `evidence_artifacts`, or non-empirical claim with evidence-bearing `manuscript_anchors`, whose support is not yet confirmed) → `status: draft`; record caveats in `risk:` rather than stripping evidence/anchors.
- **Removed claim** (editorial removal, not scientific contradiction) → keep its ID and row as `status: rejected` for the audit trail; record the removal reason in revision history and do not resurrect it on extraction refresh.

Preserve existing IDs and unknown fields when refreshing memory. Evidence
pointers alone do not establish scientific support or trigger promotion; a
`gap` may retain pointers but still requires `gap_reason`. Surface contrary
evidence for human assessment, not automatic rejection. On validation
failure, report diagnostics and leave the original file unchanged; do not
coerce statuses (including invalid `dropped`) or renumber claims.

The structural rules are enforced by `research-hub-check-claims` (and `check_claims_schema.py` in a source checkout) against
the JSON Schema at `references/claims.schema.json`. Run the validator
manually after editing `.paper/claims.yml` by hand:

```bash
research-hub-check-claims --strict <path-to-claims.yml>
```

