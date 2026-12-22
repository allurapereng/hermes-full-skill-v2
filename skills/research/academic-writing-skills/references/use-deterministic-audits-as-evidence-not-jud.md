# Use Deterministic Audits as Evidence, Not Judgment

## Use Deterministic Audits as Evidence, Not Judgment

Use bundled scripts when relevant in managed workflows (inspect every match in context; clean script output never replaces substantive reading):

- `scripts/manuscript_check.py`: unified doctor routing prose, `.docx` OOXML, tables/captions, LaTeX/BibTeX, state/consistency, and triad audits by extension and `--stage`
- `scripts/audit_manuscript_state.py`: validate state completeness, source links, question alignment, dimension coverage, and release blockers
- `scripts/audit_text_consistency.py`: extract supported text and scan locked strings, prohibited variants, and fact conflicts
- `scripts/audit_prose_patterns.py`: report duplication, repeated openings/phrases, stock phrasing, candidate word overuse, and display-linked numeric overload (`PROSE018`) without claiming AI authorship
- `scripts/audit_candidate_text.py`: scan exact proposed passage against active terminology, forbidden variants, and prose profile and record hash
- `scripts/build_context_envelope.py`: build deterministic architecture spine and bounded context envelope (with read-only `.paper/`, state, and dependency locks)
- `scripts/verify_delegate_numbers.py`: verify `strict_preservation` or `curated_salience` numeric provenance, polarity, omitted-display accounting, and `Class B` orphan alerts
- `scripts/run_scoped_manuscript_pass.py`: run/verify bounded cross-agent passes (`agy`, `codex`, `claude`, `command`, `envelope-only`) with dual-channel JSON isolation
- `scripts/apply_verified_pass.py`: fail-closed write-back of `PASS*`-verified edits into `.docx` (Track Changes default), `.tex`, or `.md`
- `scripts/init_writing_ledger.py` & `scripts/audit_handoff.py`: opt-in `.writing/<stem>.ledger.json`/`<stem>.outline.md` and scope-dependent hash logs (`COVERAGE_COMPLETE` ≠ certification)
- `scripts/audit_revision_triad.py`: verify Clean Revision, Track-Change Final, and Response Document parity (`working-draft` or `final`)
- `scripts/audit_docx_structure.py`: inspect Word OOXML tracked changes, authors, comments, parent-linked replies, fields, and placeholders
- `scripts/audit_citations.py`: run bidirectional in-text citation vs. References reconciliation across `.docx` and `.md` manuscripts (Author-Year and numeric styles)
- `scripts/audit_companion_limits.py`: check Highlights (`<= 85` chars), Abstract word caps, caption sync, `-$40K` formatting, CSV `available`/`NA`, subscale steps, `COMP007`–`COMP010`
- `scripts/audit_figure_style.py`: lint Matplotlib scripts and PNG widths for baked-in titles, inside legends, glyph traps, colliding ticks, axis drift, in-figure `Note:` or `Panel A/B` headers (`FIG007`), `< 11 pt` micro-text (`FIG008`), and `.bar_label()` clutter (`FIG009`)
- `scripts/run_regression_tests.py`: verify audit scripts against bundled failure cases

