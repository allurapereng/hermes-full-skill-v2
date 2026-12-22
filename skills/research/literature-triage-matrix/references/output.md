# Output

## Output

Write to `<project-root>/.research/literature_matrix.md`. Append by
default; rewrite the whole table only if the user explicitly says
"regenerate from scratch".

Markdown table columns (customize per request, but default is):

```markdown
| Citation | Question | Method | Data / study area | Main claim | Evidence / source level | Limitation | Relevance | Use as |
|---|---|---|---|---|---|---|---|---|
| Smith 2024 | How does adaptation affect flood risk? | mesa-based ABM, 10k agents | Houston synthetic | Adaptation cuts loss 18% | simulation | single basin, no validation | High — direct precedent | Lit review §2 |
| Jones 2023 | Hydraulic coupling in flood ABMs | Coupled ABM-2D | Galveston | Coupling reduces RMSE 22% | empirical | calibration window narrow | Medium — methods | Methods §3 |
```

Column meanings:

- **Citation** — short reference (e.g., `Smith 2024`); leaving full
  citation to Zotero.
- **Question** — the paper's research question, one sentence.
- **Method** — model class + key technical detail.
- **Data / study area** — datasets used + geographic / temporal scope.
- **Main claim** — decision-relevant finding at the strength the reviewed
  source supports; `?` if unverified, never a remembered result alone.
- **Evidence / source level** — study type plus actual material reviewed:
  metadata / abstract / generated summary / located full-text excerpt /
  unavailable. Include version, passage locator and audit reference for
  load-bearing claims; do not confuse study type with evidence availability.
- **Limitation** — most important caveat, one sentence.
- **Relevance** — `High / Medium / Low` + one-phrase justification.
- **Use as** — where in the user's manuscript or review this paper fits
  (Lit review, Methods, Discussion, citation-only). For review-selection
  decisions, name core / closest / classic / method comparator / contrary
  role, need IDs, omission effect, alternatives and applicability conditions
  in a compact companion note rather than silently adding unwanted columns.

### Optional Verified BibTeX Export (.bib)

Only when the researcher requests BibTeX output or downstream LaTeX/Pandoc/Zotero handoff, write `<project-root>/.research/literature_matrix.bib` alongside `literature_matrix.md`:

- **Verified metadata only:** Emit `@article`/`@inproceedings`/`@misc` entries strictly from verified Zotero item metadata, Crossref/DOI, PubMed/PMID, or arXiv records already observed in this run.
- **No guessed fields:** Use deterministic citekeys matching the `Citation` column (e.g., `smith2024adaptation`), keep `title`/`author`/`year`/`doi` exact, and omit unverified volume/pages/venue fields rather than guessing.
- **Skip unverified rows honestly:** Never synthesize BibTeX from memory; skip unverified rows and list their count in `[literature-triage-matrix]` output (`BibTeX exported: X verified, Y skipped unverified`).

