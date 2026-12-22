## Stage routing

| Stage | Primary routes | Required evidence before advancing |
|---|---|---|
| `orient` | `research-project-orienter`, `research-context-compressor` | project manifest and open questions |
| `scope` | `gap-to-topic`, `research-design-helper` | accepted question, criteria, constraints |
| `discover` | `literature-triage-matrix`, research-hub search, Zotero | need-to-query coverage and actual outcomes, deduplicated candidate set, unresolved scope/access limits |
| `synthesize` | `paper-summarize`, `paper-memory-builder`, NotebookLM verifier | version/source-level claim-evidence map, assessed/total claims, contradictions and unassessed gaps |
| `design` | `research-design-helper` | design dossier and explicit assumptions |
| `execute` | project-specific code/experiment tools | reproducible command, outputs, validation |
| `write` | academic writing skill chain | source-linked draft and review findings |
| `release` | verification, Git/GitHub/submission tools | release checklist and human authorization |

Do not synthesize claims from unverified metadata or treat a NotebookLM brief as
ground truth. Do not invent missing sources, results, approvals, or tool output.

