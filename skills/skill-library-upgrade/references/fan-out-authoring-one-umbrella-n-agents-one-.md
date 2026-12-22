## Fan-out authoring — one umbrella, N agents, one reference each

Use when the operator wants depth across several sub-topics of one domain (DNS / CPU / queue / lag) or across
a handful of domains, and the work is genuinely independent. Measured here: 10 `delegate_task` children, one
reference file each, **10/10 completed in 626 s with zero 429** — but finish times spread 100–620 s, so budget
for one straggler and never block the whole batch on it.

1. **One writer per directory.** Before dispatching, probe for a concurrent author:
   `ps -eo pid,args | grep "[h]ermes -z"` and `find ~/.hermes/skills -name SKILL.md -newermt "-10 minutes"`.
   Two sessions (or a child plus a parent) editing the same skill folder interleave and files disappear
   without an error; a bulk pass that ignored this once dropped skills off the loader entirely.
2. **Children never write `SKILL.md`.** Each child owns exactly one `references/<topic>.md` under a fixed
   umbrella path, stated as an absolute path in its task. The parent writes the `SKILL.md` last from the
   returned facts — one author for the routing entry, N authors for depth.
3. **Hand every child the same measured baseline** (real numbers from the target system) and forbid invention:
   no percentages, no byte-per-entry, no hit rates unless measured. Anything unverifiable goes into a
   `## Yang ditolak` section at the end of each reference so the next session does not re-import it as fact.
4. **Demand a structured return** (`output_schema`: `file`, `bytes`, `key_facts[]`, `verified_commands[]`,
   `refused[]`) so aggregation never re-reads every file.
5. **Aggregate, then gate.** Parent writes `SKILL.md` as a decision procedure (steps in impact order, hard
   gates, pointer list to every reference), then run `skill_lint.py --laporan` and `yaml_check.py --laporan`.
   Expect `deskripsi:NN>60` on the new file — fix it and re-run; extra frontmatter fields it lists
   (`version`, `author`, `license`, `metadata.hermes`) are informational, not blockers.
   Then run the orphan sweep: every `references/`/`scripts/` directory must have a `SKILL.md` sibling at its
   parent level (`for r in $(find $S -maxdepth 3 -type d \( -name references -o -name scripts \)); do [ -f "$(dirname $r)/SKILL.md" ] || echo YATIM $r; done`).
   A merge that left support files behind at the old flat path passes both linters while the content is unreachable.
6. **Report counts read from disk** (`find … -name SKILL.md | wc -l`, `du -sk`), never from children's self-reports.


> Dipindah ke `references/pitfalls.md` — detail topik ini tidak lagi memakan konteks tiap muat.

