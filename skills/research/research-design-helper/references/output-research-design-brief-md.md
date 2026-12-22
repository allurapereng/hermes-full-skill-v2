# Output: `.research/design_brief.md`

## Output: `.research/design_brief.md`

Use the template at `references/design_brief_template.md` (sibling file in this skill). Fill the 5 sections with the user's answers verbatim. Frontmatter is required:

```yaml
project: <from project_manifest.yml or asked at start>
last_updated: <ISO date>
stage: design
status: draft     # draft | reviewed | confirmed | locked (whole-brief approval)
```

Whole-brief approval uses a single lightweight frontmatter signal (`reviewed`,
`confirmed`, or `locked`) with `placeholder_segments: []` and a non-`_TODO_`
Sharpened RQ in §1 (or `**Central Theorem**` / `**Central Thesis**` for formal
and qualitative briefs). Unresolved `_TODO_` or `not-applicable: <reason>` notes
in §§2–5 may remain documented while bounded Stage 4 scaffolding proceeds, rather
than requiring brittle field-by-field re-locking on every edit. Before Stage 5
**confirmatory execution** (`target_stage="confirmatory"`), resolve §§3–4 `_TODO_`
items and `**Falsification condition**` (or mark each genuinely inapplicable item
with `not-applicable: <reason>`).

If the file already exists, **update don't replace**: keep human-edited sections intact, only fill blanks unless the user explicitly says "regenerate from scratch".

**Provenance protection (v0.3.12+).** If the existing `design_brief.md` has frontmatter `source: topic_dossier.gaps.yml#<old-id>` and a different `gaps[]` entry is now being chosen (different id, OR `.gaps.yml` `generated:` date differs), ASK the user before refreshing — do not silently overwrite provenance. Phrasing: *"This brief was originally framed for `<old-id>` (`<old-verdict>`). You have now chosen `<new-id>` (assessed `<new-verdict>`) from the current `.gaps.yml`. Refresh and replace the provenance, or keep the old brief and start a new one?"*

Apply the same protection when a recorded candidate version or candidate-content hash changes. Preserve human-edited answers and the previous review limitations; ask before replacing provenance, and leave affected design claims unresolved until the revised materials have been checked. Do not silently change the research question to fit a budget or an available outcome.

**Placeholder marker (v0.3.15+).** When any segment is filled with **test-fit / dogfood placeholder content** (e.g. an AI-generated stub written to exercise the Stage 3a → 3b wire without a real Socratic dialog), record those segment numbers in the frontmatter `placeholder_segments:` list. Example: `placeholder_segments: [2, 3, 4]` means segments 2–4 are placeholders, not from the researcher's actual answers. **Downstream tools should refuse to gate real research on a brief with non-empty `placeholder_segments`.** When all 5 segments are filled by genuine Socratic dialog, leave the list empty (`[]`). This pattern was added after the v0.3.12 dogfood, where segments 2–4 were written as test-fit content to validate the wire — a future reader needs a machine-checkable signal that those segments aren't advisor-ready.

After saving, print a short report:

```
[research-design-helper]
  Wrote: .research/design_brief.md
  Sections completed: 4 / 5 (Risk register marked _TODO_ — circle back)
  Strongest spot: Identifiability check — clear discrimination via negative control.
  Weakest spot: Validation plan — baseline not yet specified.
  Suggested next: refine the validation baseline, then re-run with "regenerate from scratch" to lock the brief.
```

