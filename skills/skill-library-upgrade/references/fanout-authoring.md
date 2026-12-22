# Fan-out authoring — N agents build depth, one parent writes the entry point

Use when a domain needs depth fast (10 sub-topics, or 6 domains) and the pieces are independent.
This is the procedure that produced a 10-file `references/` set in one pass without conflicts.

## Contract

| Role | Writes | Never writes |
|---|---|---|
| parent | `SKILL.md`, final gates, report | reference bodies |
| child i | exactly one `references/<topic>.md` (absolute path given) | `SKILL.md`, other references, anything outside its file |

Disjoint output paths are the whole safety argument: no locking needed, no merge step, no lost file.

## Task skeleton (per child)

```
Kamu hanya menulis SATU berkas: <ABS>/references/<topic>.md
JANGAN menyentuh <system under study> — read-only, no writes, no config changes.
JANGAN menulis SKILL.md.
Baseline terukur (pakai angka ini, jangan mengarang): <numbers>
Isi wajib: <1..7 numbered requirements>
Format: markdown padat, tabel bila membantu, tiap klaim punya perintah yang bisa dijalankan,
tandai jelas yang versi-lain (v7-only) dan bagian akhir '## Yang ditolak'.
```

`output_schema` for every child, so aggregation is mechanical:

```json
{"file": "string", "bytes": "integer", "key_facts": ["string"],
 "verified_commands": ["string"], "refused": ["string"]}
```

## Prompt rules that actually changed output quality

- **Give the measured baseline, not adjectives.** "741 simple queues, CPU 45–65 %, port 53 open" produces
  specific findings; "a busy router" produces generic advice.
- **Forbid invented numbers explicitly.** Children happily write "saves 30–40 % CPU" unless told that an
  unmeasured percentage must go to `## Yang ditolak`.
- **Require the rejection section.** It is what stops the next session from importing a plausible-but-wrong
  claim as fact; it also proves the child checked rather than paraphrased.
- **Name the read-only boundary.** Without it a child may run commands against a production system that the
  task only asked it to describe.
- **Ask for cross-check, not consensus.** Pointing children at a multi-model helper is useful, but models
  contradict documented behaviour; keep only what the child verified, and expect the rejection list to name
  the model claims it threw out.

## Aggregation (parent)

1. Read the returned `key_facts` per file; do not re-read bodies unless two files disagree.
2. Resolve contradictions before writing `SKILL.md` — one file saying fasttrack helps and another saying it
   voids the rate limits means one of them misread the baseline. Pick the one with a command behind it.
3. Write `SKILL.md` as: measured baseline block → When to use → **rule zero (measure first)** → numbered
   decision procedure in impact order, each step pointing at one reference → hard gates → verified command
   set → pitfalls (symptom → cure) → reference list.
4. Gate: `skill_lint.py --laporan` (expect a `deskripsi:NN>60` on the new file), `yaml_check.py --laporan`,
   then `find ~/.hermes/skills -name SKILL.md | wc -l` for the real total.

## Mass rewrite of an EXISTING library (10 children, 12 skills each)

Different from authoring new references: children overwrite files other children may also see, and the
library count moves while they run. What makes it safe:

1. **Backup whole library first**: `tar czf ~/.hermes/backup/skills-sebelum-upgradeN-<stamp>.tgz skills`.
2. **Write the rules to a file, not into 10 prompts**: `PLAN.md` holds the flow
   (INVENTARIS → RISET → GAP → REWRITE → KOLABORASI → QA → LAPORAN), hard rules (description one line quoted
   ≤58 chars ending in `.`, `## When to use` ≥2 triggers + `Bukan untuk`, `.bak` before overwrite, never delete,
   archive to `skills-arsip/` + restore.sh), the per-run cap (12 skills, P1 first), gates (`yaml_check`,
   `skill_lint`, `benturan`), the ownership table (one agent = a list of categories), and the per-agent output
   paths (`log-agent-N.md`, `MATRIX-agent-N.csv` with
   `skill,kategori,status,jumlah_sumber,skor_sebelum,skor_sesudah,catatan`). Each child's prompt is then short:
   "baca PLAN.md; kategori kamu X; antrean di queue-agent-N.md".
3. **Write each child's queue to disk** (`queue-agent-N.md`, P1/P2/P3) so batch 2 is a one-line re-dispatch.
4. **Aggregate from files**: a small `agregat.py` reads `MATRIX-agent-*.csv` + scans the tree into
   `SKILL-INVENTORY.md` / `MATRIX.md` / `SKILL-UPGRADE-LOG.md`, counts rows per agent, normalises 0–10 vs
   0–100 score scales before averaging, and sums `jumlah_sumber`.

### Pitfalls (measured)

- **A child can report a MATRIX that is 0 bytes.** `wc -c MATRIX-agent-1.csv` was 0 while its report quoted
  scores — reconstruct the rows from `log-agent-N.md` and mark the row `rekonstruksi dari log`. Check size and
  row count per agent before aggregating.
- **Children silently inject "permission gates" / drop offensive sections.** One batch-2 child added a mandatory
  `## Gerbang izin` section and deleted the 7702 atomic-sweep section from a security skill. After every batch:
  `diff <(cat SKILL.md.bak) <(cat SKILL.md)` on skills of the offensive/security domain and restore what was
  removed (keep the new structure, splice the old section back; drop the invented gate).
- **429 from the provider on parallel children is routine.** Do not re-dispatch the whole fan-out: `sleep 45–60`,
  then dispatch that single task again with "periksa log/matrix dulu dan lanjutkan, jangan ulang". A failed child
  often already wrote its research file (reused instead of redone).
  **Blank vs partial:** tick `[x]` is written only at the end of a child's run, so a 0 tick is NOT evidence that
  nothing was written. A child that died in 17–33 s with 0 ticks **and** no `log-agent-N-b<n>.md` did nothing at
  all (safe to re-send the full task); if `.bak` or the log exists, re-send with "lanjut dari yang ada".
  Measured with 10 simultaneous children on one account: 2–4 fail within ~30 s of dispatch in every batch;
  sleeping 70–90 s and re-sending just the failed task recovers it without touching the survivors.
- **A frozen-path filter on glob paths is not a filter.** A skill directory can be a symlink outside the tree
  (`~/.hermes/skills/<name> → /root/.agents/skills/<name>`); glob does not descend the link, so a prefix-based
  exclusion never fires and a child upgrades a path the operator marked do-not-touch. Resolve `os.path.realpath`
  before testing the exclusion list, and after each batch `diff` every frozen path against its `.bak`.
- **Counts move mid-run** (1061 → 1073 SKILL.md while agents write). Take the final number after the last child,
  and tell children the total is unstable so they do not "fix" a count that is only par laTime transito.
- **INDEX.md has no generator script in this repo.** Rebuild it inline from frontmatter:
  header `# INDEX skill`, line `Total: N skill`, then `- \`name\` — description` per SKILL.md; back up the old
  file first (`INDEX.md.bak-<stamp>`). Existing `INDEX.md` can be stale by dozens of rows.
- **A child may reclassify a root skill** (move `live-web-dashboard` to `web-development/`) — fine, but two
  children can touch the same skill in one batch; dedupe rows by skill name in the aggregate (saw 119 rows / 118
  unique).

## Pitfalls

- **A second writer is the only real failure mode.** Check for another `hermes -z` session and recent
  `SKILL.md` mtimes before dispatching; if one is running, wait or pick a different umbrella folder.
- **Do not let a child self-certify the gate.** Children report success while the description is 65 chars or
  the frontmatter carries extra fields. The parent runs the gate and fixes.
- **Throughput is not linear.** 10 parallel finished 10/10 here, but the last child took 3× the fastest; plan
  the parent's next step so the straggler can be merged late instead of blocking the whole set.
- **One straggler is not a batch failure.** Aggregate what landed, note the missing topic, and either re-dispatch
  that single task or write it yourself — never re-run all ten.
