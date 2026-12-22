# Bulk maintenance of the library that is already here

## Bulk maintenance of the library that is already here

Merging packs is one job; keeping 500+ skills healthy is another. Two helpers do the routine work, and the safety rules below
govern BOTH of them. Full procedure + code patterns: `references/bulk-maintenance.md`.

- `tools/skill_lint.py` — gate over every `SKILL.md`: required frontmatter (`name`, `description`, `version`, `author`,
  `license`, `metadata.hermes`), description ≤60 chars ending in a period and trigger-first, presence of a `When to Use`
  section, size sanity (thin <600 B / bloated >40 KB), and **routing collisions** (two skills whose descriptions are >0.86
  similar → the router cannot choose; that is the main cause of "wrong skill picked").
- `tools/skill_split.py` — move the largest `##` sections of an oversized `SKILL.md` into `references/<topic>.md` and leave
  pointers behind.

Always-on rules for any bulk edit:

1. **Back up the whole skills tree first** (`tar czf ~/.hermes/backup/skills-pre-<change>-<ts>.tgz -C ~/.hermes skills`) and say the path in the report. A bulk edit with no backup is the failure mode.
2. **Frontmatter edits are additive only.** Never parse-and-rewrite the whole frontmatter block: it silently destroys
   `metadata`, `tags`, `platforms`, `related_skills` and any custom key. Append the missing keys before the closing `---`
   and touch nothing else.
3. **Verify per file before committing; roll back rather than leave an unverified tree.** A conservation check that only
   compares total normalized characters cannot tell "moved" from "duplicated/lost". Require per-section hashes plus a
   reconstruction test (`SKILL.md` + `references/*` rebuilds byte-identically), fix the files that PASS, and revert the whole
   tree from the backup the moment a check FAILS. Announcing a finished bulk change whose verification failed is worse than
   leaving the tree untouched.
4. **Never auto-truncate a long description.** Cutting at 60 chars destroys the routing signal; rewrite the sentence
   (trigger first, detail into the body) or leave it and report it as manual work.
5. **Scope deletions to explicit paths.** Shell patterns that recursively delete by wildcard/find-exec get refused by the
   runtime's hardline guard mid-task; delete with an explicit path list (or `shutil.rmtree` on named dirs) so the pass is
   re-runnable instead of half-applied.
6. **Report numbers, not adjectives**: scanned / clean / fixed / still-broken, plus the backup path and the elapse time.
7. **VALIDATE THE FRONTMATTER WITH A YAML PARSER BEFORE EVERY WRITE — the shape gate does not do this.** `skill_lint` checks
   description length, trailing period and section presence; it happily passes a file whose YAML no longer parses. A skill whose
   frontmatter fails `yaml.safe_load` **disappears from the available-skills list** (the agent stops seeing it at all) while the
   linter still calls the file clean. Run `scripts/yaml_check.py` after every bulk write and treat a broken file as a stop-the-line
   event: restore it from the backup before continuing. Symptom to recognise instantly: dozens of skills dropping out of the
   available list right after a frontmatter sweep.
8. **A quoted or multi-line `description:` must be REBUILT, never truncated line-by-line.** Collapse the whole description block
   (its first line plus every following indented / non-`key:` line) into ONE quoted single-line value, escape inner quotes, then
   shorten at a clause boundary. Replacing only the first line leaves an orphan continuation line behind — that is exactly what
   breaks the YAML and knocks the skill out of routing.
9. **Keep each skill's own opening words; do not stamp a common prefix on every description.** Prefixing all of them with
   `Use when …` measurably *raises* routing collisions (a shared prefix makes every pair more similar). Shorten in place at the
   first clause boundary instead. And do not read a rising collision count as proof of damage: the >0.86-similarity metric is
   biased toward short strings, so shortening inflates it. Curate the top pairs by hand, one at a time.
10. **Measure a file's size on disk (`os.path.getsize`), never as the length of the decoded string.** Files carrying non-UTF-8
   bytes shrink when read with `errors="ignore"` and slip past a byte threshold they are actually over.
11. **Run the pipeline in this order and keep it there:** `skill_lint.py` (shape) → `scripts/yaml_check.py` (validity) →
   `skill_split_v3.py` (size: per-chunk hash + byte-identical reconstruction, sub-split at `###` then paragraphs ≈9 KB,
   smallest movable section ≈800 B, target ≈24 KB, committing only the files whose verification PASSES) → description rewrite
   (length). A tool that writes before verifying must be rolled back, and the rollback costs more than the run saved.
12. **The checker must parse the frontmatter with the SAME parser the runtime uses.** A linter that pulls `description:` out by
   splitting lines on `:` reports phantom problems (a "72 > 60 chars" description on a file whose YAML is perfectly valid) because
   a quoted value and a second colon fool the naive split. Read `name`/`description` through `yaml.safe_load(frontmatter)` and keep
   the naive path only as a fallback — a false positive burns a whole session chasing a non-bug, and it hides the real failures.
13. **Consolidate duplicate twins, and treat a case-variant category as a merge candidate.** Two dirs holding the same skill name
   (or `DevOps/` next to `devops/`) are one skill. Procedure: back up → hash-compare normalized content → identical ⇒ delete the copy;
   different ⇒ keep the larger/richer file as the umbrella, move the loser's unique sections INTACT into that skill's
   `references/merged-<category>.md` with a one-line pointer, validate the survivor's YAML, and only then delete the loser dir.
   Category names are always lowercase-with-hyphens. CONTRAST with merge-time dedupe of an incoming pack: there you must NOT
   case-fold, because both dirs are the source's own distinct content (see Pitfalls).
14. **A family that shares boilerplate gets rewritten per member, never shortened.** Bulk-shortening that collapses a family to one
   template sentence ("Hunting skill for X vulnerabilities. Built…") makes every member read the same and routing collisions jump
   (0 → 13 in a single pass). Replace the boilerplate in each member with class-leading phrasing that names its distinguishing
   tactic, then re-measure and hand-curate the residual pairs.
