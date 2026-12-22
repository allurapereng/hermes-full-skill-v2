# Library Audit & Consolidation

For the case where the task is not one skill but a whole tree: a batch of newly added skills, a messy import, or a request to "audit and improve everything".

## Procedure

1. **Back up first, before reading anything else.** `tar czf <backup>/skills-pre-<nama>.tgz` over the skills tree (plus the persona/SOUL file if it points at skills). Report size and path. Every later step may be rolled back from this one archive.
2. **Inventory, don't assume.** Detect what is in scope programmatically: file mtime for "changed today", or an explicit list from the user. Record per skill: name, category path, description + length, bytes, line count, support files, current linter findings. An mtime sweep catches imports the user forgot they ran — keep those and say so.
3. **Classify by function** (authoring, research, execution, domain, creative, meta) and mark overlap explicitly: subset-of, near-duplicate description, contradictory rules. Overlap is the thing consolidation exists to find.
4. **Decide per skill before editing**:

| Decision | When | What happens |
|---|---|---|
| **SERAP** | Its rules are the class-level contract (how the work is always done) | Rules move into the core skill; the skill itself stays as the tool |
| **GABUNG** | Two skills instruct the same thing with different words | One statement wins, the other points at it |
| **PERTAHANKAN** | Distinct method or domain | Stays; gets `related_skills` and a routing line |
| **ARSIP** | A concept that genuinely has no home | Moved to the archive dir with a written reason — never deleted |

5. **Write the core skill** with the enforced shape (`## When to Use` → Prerequisites → Quick Reference → Procedure → Pitfalls → Verification) and keep exactly ONE copy of each shared taxonomy in it: the evidence ladder, the source-grading scale, the report skeleton. Other skills reference it instead of restating a divergent variant.
6. **Repair in descending severity**: loader/parse defects first, then missing metadata, then dangling references, then description budget, then section names. Cosmetic classes (shell-utility mentions in prose, shipped README, oversized body) are backlog and belong in the report as named follow-ups, not silent fixes.
7. **Validate and prove**: re-parse every touched frontmatter with a real YAML parser, re-run the linter for a before/after count per rule, run the routing-collision check, and confirm the previously invisible skills appear in the runtime list tool. Report numbers, not adjectives.

## Invariants for scripted repair

- Back up, then re-parse before AND after each write. A scripted split/insert can silently drop a frontmatter delimiter it was supposed to preserve.
- **Bounding the write set is part of the operation, not the framing.** Derive the list from explicit pointers/ids (the pointer lines you inserted, the ids the user named) and assert its length against the task before writing. Two failure modes seen: a transform keyed on file *shape* rewrote the whole library's reference files; a second pass keyed on "every reference file under the target directories" rewrote five times the intended count. Both were recoverable only because the transform was exactly reversible — build that in first.
- **Verify a move with a line-level presence test, not with a size.** For each original file, every non-blank line must appear in the new SKILL.md or in one of its `references/` files. A section stored under a different heading level fails this test, which is exactly the signal you want: keep moved blocks byte-verbatim *including* their original `## Title` line, and put any provenance note above it.
- **Measure body size by line scan.** Line 0 is `---`; the boundary is the first later line whose stripped value is exactly `---`. A regex that stops at any `---` gets fooled by separators and code samples inside the body, which makes an oversized skill look small and sends the split after the wrong sections.
- Exclude fenced code blocks when scanning for structural tokens — a shell line containing the delimiter string is a false positive, and "repairing" it corrupts the code sample.
- Automated text cuts (description trimming at a clause boundary) must be balanced and non-trivial: no cut that leaves an unclosed parenthesis, and none that reduces the value to a stub. When a candidate fails those checks, restore that file from the backup and either hand-write the value or list it for the user — do not retry the heuristic blindly.
- Never delete: move to the archive directory with a one-line reason.
- One change = one changelog entry, with before/after for anything structural.

## Splitting an oversized skill

The body budget is ~24k chars: `skill_view` loads all of it and it stays in context for every later call, so a 30-40k body taxes every turn of the session.

1. **Pick keepers first**: the opening block, `## When to Use`, and any section that is a core contract (`Procedure`, `Verification`, `Larangan`/boundaries, an existing index section). Everything else is a candidate.
2. **Move largest-first until the kept body lands around 18k** — headroom matters, because the next edit adds text back.
3. **Write each moved section to `references/<topic-slug>.md` verbatim, including its `## Title` line**, with a one-line provenance comment above it. Slug from the section title, not from the date or the session.
4. **Leave a pointer in place of the moved block**: `> Dipindah ke references/<file>.md` (one line, on its own). This keeps the lint's dangling-reference check green and tells the next reader where the depth went.
5. **Verify three ways**: the line-level presence test above; linter `oversized-body` count drops to zero for those files; and every skill touched comes out with zero findings.
6. Raise the skill's version and state the before/after body size in the changelog — that number is the only evidence the split actually helped.

A body that shrinks but keeps every capability is the goal: the moved text is unchanged, only its load timing changed.

## Repairing prose that names shell utilities

The lint fires only on a backticked mention *in prose* (fenced code is stripped first), which produces three classes of false positive worth recognising before editing:

| Looks like a violation | Actually | Fix |
|---|---|---|
| `` `cat` `` in a list of animals, `` `find` `` as a CLI subcommand, `` `head` `` as a JSON field name | not a shell utility in that sentence | drop the backticks or use bold — meaning unchanged, finding cleared |
| `` `grep` ``/`` `sed` `` in an instruction to *use* the utility | real violation | name the native tool: grep→`search_files`, cat/head/tail→`read_file`, sed/awk→`patch`, find/ls→`search_files (target='files')` |
| a shell pipeline inside a fenced block | never flagged | leave it alone; editing it corrupts the sample |

Apply replacements as literal string pairs per file and assert each pair was found exactly once — a global search-and-replace across a library rewrites prose in skills the task never mentioned.

## Reporting skeleton

Executive summary (≤5 lines) · inventory table · decision map with reasons · final structure of the core skill · findings table (level, problem, fix, status) · skills whose version was raised with a one-line summary each · archive list with reasons · conflicts & escalations with the chosen default · assumptions taken · residual risk + follow-ups · full changelog.

State the scope you actually covered. If a large import is inside the mtime window, say it was linted but not consolidated rather than implying full coverage.

## Pitfalls

- **Reporting a convention as a runtime rule.** "Missing `## Procedure`" is the local rubric, not a Hermes rejection; the runtime requires only `## When to Use`. Name the validator for every finding.
- **Treating a lenient gate's "all valid" as proof of load.** Frontmatter that never parses can still pass a shape check. Prove with a parse and with the runtime list tool.
- **Merging distinct methods to satisfy "no duplicates".** A research pipeline, a claim-verifier, and an OSINT protocol are different workflows even when they share a vocabulary. Deduplicate the taxonomy, not the skills.
- **Inventing triggers to silence a missing-section finding.** Derive the trigger from the skill's own description and body; if that is not enough to write a true sentence, list it as backlog.
- **Grinding the whole backlog in one pass.** Fix what has a measurable defect, name the rest — an over-broad sweep is how a library gets rewritten twice.
