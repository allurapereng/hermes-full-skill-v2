# Bulk maintenance of a large skill library

Routine work over hundreds of `SKILL.md` files: frontmatter/metadata repair, routing-collision detection, splitting or
slimming oversized skills into `references/`. Every pass follows the same shape: **inventory → dry run → backup → write to
temp → verify per file → commit only what passed**.

## 1. Lint gate — what to check on every file

| Check | Why it matters |
|---|---|
| `name`, `description` present | a skill without them installs but never routes |
| `version`, `author`, `license`, `metadata.hermes` | consistency; the index and curator read these |
| description ≤60 chars, ends with `.`, `Use when <trigger>` first | the system prompt truncates at 57 chars + `...`, which destroys the routing signal |
| a `When to Use` block exists | the model needs an explicit trigger line near the top |
| a `Bukan untuk:` line inside that block | a skill that never says where it stops keeps getting picked for neighbouring work; count it separately from the heading — a file can carry the heading and still lack the boundary |
| size >600 B and <40 KB | thin files carry no procedure; oversized files are cheaper as `references/` |
| **orphan support files** | `references/`, `scripts/`, `assets/` files that no line of `SKILL.md` names are depth the next session cannot reach; count them and link each one |
| frontmatter `name` == directory basename | a mismatch makes the skill unfindable under the name the operator uses; the directory wins |
| **routing collisions** | two descriptions >0.86 similar ⇒ the router cannot choose ⇒ wrong skill loaded. Fix by making each description name a DISTINCT trigger, never by deleting one |

Run as two passes (`--laporan` then `--benturan`) so the fix pass is driven by a report you already read.

**Collisions are a side effect of any bulk description edit, not just of new skills.** Shortening many descriptions in one
pass tends to keep the shared opening clause and drop the distinguishing tail — imported families then read as one sentence
and the collision count jumps from 0 to double digits. Before/after collision counts are part of the report, and a family whose
members were normalized to boilerplate gets hand-curated (class noun first, own distinguishing tactic second) until the count
is back to 0.

## 1b. The four-shape sweep (run it before any merge report)

A library that has been imported in bulk passes YAML and routing but fails on shape: most files carry a trigger heading and
nothing else. One pass, four counters, one repair:

```python
# per SKILL.md, count independently — do not stop at the first failure
cacat = []
if not desc or len(desc) > 58:            cacat.append('desc')
if not re.search(r'(?im)^##+\s*(when to use|kapan dipakai)', t): cacat.append('tanpa-when')
if 'Bukan untuk' not in t:                cacat.append('tanpa-bukan')
if not re.search(r'(?im)^##+\s*verifikasi', t): cacat.append('tanpa-verifikasi')
```

Repair additively and idempotently: insert the `- Bukan untuk: …` bullet at the END of the existing trigger block (before
the next `##` heading), create the block only when the heading itself is missing, trim descriptions to ≤58 by cutting at a
word boundary + adding a period, and give a missing `## Verifikasi` three bullets (rerun the main step, negative control,
record three lines of output). Then re-run the counters — the stop condition is **four zeros**, not "a pass ran".

Expected scale on a library assembled from several packs: the boundary line is absent in the large majority of files even
when the trigger heading is present, so report the four counts before and after, name one example per shape, and never claim
the sweep finished without the zero line.

## 2. Additive frontmatter repair (the safe edit)

Do not round-trip YAML: parse the block into raw LINES, compute which required keys are missing, append them just before the
closing `---`, and write the file back with the rest of the text untouched. Multi-line values (`metadata:` with nested keys,
`tags:` lists) survive only with this line-based approach.

```python
if t.lstrip().startswith("---"):
    _, sisa = t.split("---", 1)
    fm_blok, isi = sisa.split("---", 1)          # body stays as-is
    baris = fm_blok.strip("\n").splitlines()
    ada = {l.split(":", 1)[0].strip() for l in baris if ":" in l}
    baris += [f"{k}: {v}" for k, v in (("version", "3.0.0"), ("author", "Hermes Agent"), ("license", "private")) if k not in ada]
    kepala = "---\n" + "\n".join(baris) + "\n---\n"
```

Insert a missing `## When to Use` section immediately after the `# H1` line, seeded with the description sentence.

**Quote any value that can break YAML** — a description containing `: `, `#`, quotes or braces must be written as one
quoted single line. A value pasted with a trailing stray quote silently keeps the file valid-looking but over budget and
unfixable by the next automated pass (the length check keeps failing). Build the value, then `yaml.safe_load` the block —
if it raises, do NOT write; leave the file untouched and report it instead of writing a half-fixed frontmatter.

**Always emit the closing `---` on its own line.** Reassembling as `"---" + fm + "---" + body` while `fm` lacks a
trailing newline glues the delimiter onto the last value (`related_skills: []---`), which reads as a cosmetic diff but
parses as a broken mapping — the skill then installs without frontmatter and silently drops out of routing. End the
block with `\n---\n`, and re-parse the WHOLE file (not just the block) after every repair write; a per-block parse
passes while the file is unusable. Re-scan the whole tree for the glued-delimiter shape after any bulk frontmatter pass.

## 2b. Linking orphan support files (the cheapest quality win)

A pass over a several-hundred-skill library reliably finds hundreds of `references/` and dozens of `scripts/` files that
exist on disk but appear in no line of their own `SKILL.md`. They are invisible to the next session: the depth was paid
for and cannot be reached. Fix additively — append a `## Detail references` block with one bullet per orphan
(`- \`references/<file>\` — <what it holds>`) and touch nothing else. Report the before/after count; one such pass moved
~1.2k files from orphan to reachable. Never delete an orphan whose content you have not read.

**Extend the EXISTING `## Detail references` block — never append a second one.** An automated pointer pass writes at the
end of the file; if the skill already carried such a heading, the result is TWO blocks each holding half the list, and both
readers and the lint gate surface only one of them, so half the depth looks linked while staying unreachable. Merge into the
single existing block (append bullets to the heading that is already there) and add "duplicate top-level heading" to the
audit — the shape passes any spot check yet silently splits the map. Same rule for any repeated section a bulk pass might
re-create: `## When to Use`, `## Pitfalls`, `## Detail references`.

## 3. Splitting an oversized SKILL.md

The rule that makes this safe: **the reconstruction must be byte-identical.**

1. Split the body on `^## ` boundaries; keep the intro + small sections in `SKILL.md`, move the largest sections one by one
   into `references/<slug-of-heading>.md` until `SKILL.md` is under the target size.
2. Append a `## Detail references` list with one line per moved file so the body still points at the depth.
3. **Verify before writing**: hash each moved section, confirm the hash appears in the reference file, and confirm that
   `SKILL.md + references/*` concatenated equals the original text. Write only when the check PASSES; on FAIL,
   restore the file from the backup and report it.
4. Files whose `##` sections are all small (<3 KB) need a fallback splitter: cut at paragraph boundaries every ~20 KB while
   tracking ``` fences so a code block is never bisected. A single-largest-section mover is not enough — most bloated files in
   an imported pack are long comma-less prose without big headings.
5. Two structural traps seen in practice: (a) building a sort key from `id(list)` of *copied* parts raises `KeyError` — use
   `urut.get(id(b), 999)`; (b) files with a giant intro (title + long preamble) can push the H1 itself into a reference file —
   always pin the first chunk plus the H1 in `SKILL.md`.
6. A splitter that only compares **normalized character totals** proves nothing about "moved vs lost": the totals match when a
   section is duplicated into two files or silently dropped elsewhere. Use the two-level check — L1 each moved block appears
   VERBATIM in its reference file (+ hash), L2 frontmatter + all blocks in original order reconstruct the original byte-for-byte —
   and skip the single file when either level fails while the rest of the batch continues.

### 3b. Four traps that make a bulk slimming pass look done while nothing moved

- **Measure BYTES, never characters.** `len(text)` on CJK content reports one third of the real weight (one Han character =
  3 bytes UTF-8), so a 11 KB Mandarin skill reads as 3.5 K "chars" and every size gate says it is already small. Use
  `len(x.encode())` for thresholds, targets and per-section weights, and confirm the final count with `os.path.getsize`.
  `find -size +7k` also rounds up to 1024-blocks, so it disagrees with the real byte count — count in the script, not in find.
- **Never move the trigger section.** Pin any heading matching `when to use|kapan dipakai` (plus the H1) and move others around
  it; re-seeding the trigger after the pass is a repair, pinning it is prevention.
- **Drop the per-section minimum once the file is above the threshold.** A blanket `if len(section) < 400: continue` makes a
  file built from 13 sections of 100–600 B un-slimmable: nothing qualifies, the pass reports success, the size never drops.
  Apply the minimum only while the file is already under the target; above it, move whatever is movable except pinned sections.
- **Report three outcomes, not two.** `PASS 0 · GAGAL 0 · LEWATI 22` reads as "clean" while zero files changed. Distinguish
  skip-reasons (`tanpa frontmatter`, `satu bagian`, `tak bisa turun`) and treat a pass whose PASS count is 0 as a defect to fix,
  not as success. Also include `.archive/` and depth-1 skills in the glob — `*/*/SKILL.md` misses `earn-x/SKILL.md` and every
  dotted directory, so whole segments of the tree silently stay out of scope.
- **A pass can raise the offender count.** Inserting a `## Verifikasi` section pushes borderline files back over the
  threshold, so the first run ends with MORE oversized files than it started with. Re-run until the count is stable at 0 — the
  slimmer must be idempotent, and the loop terminates only on a run that changed nothing.

## 4. Slimming the whole tree (leanify pass)

Same verification design as a split, applied in bulk: for every `SKILL.md` above a size floor, keep the doctrine + trigger in
`SKILL.md` and move the largest `##` sections into `references/<section-slug>.md` until the file is under a target (≈7 KB is a
comfortable median for a several-hundred-skill library; nothing should exceed ~40 KB).

- Run a **report pass first** (`--laporan`, threshold + target) so you see the affected count and the top offenders before writing.
- Backup the whole tree to a `.tgz` in one command; the pass must be reversible from that file alone.
- Per file: build the new body in memory → L1/L2 verify → `yaml.safe_load` the new frontmatter → only then write; a failing file
  is skipped and named in the report, the batch keeps going.
- Slug reference filenames from the section heading, de-duplicating collisions with a numeric suffix; never overwrite an existing
  reference with an unrelated section.
- After the pass, re-run BOTH gates (lint + collision) and recount references — a bulk move can strip a required section (e.g. the
  `## When to Use` block slid into a reference file), which the lint gate catches; re-seed it from the description and re-run.
- The same machinery applies to a single oversized DOCUMENT, not only to skills: a long-lived notes/SOUL-style file that has
  accumulated an append-only history is slimmed the same way — keep the canonical rules in the file, move the history into an
  archive (e.g. `SOUL-ARSIP.md`) and leave a pointer. Verify by conservation, not by eyeballing: the archive must hold every
  moved block (count the block markers) and `lean file + archive` must be ≥ the original text, otherwise the pass silently
  dropped the very history it claimed to preserve. A "lean" document that references its detail by BARE FILENAME is a map of
  dead ends — assert every referenced path resolves on disk as the last step.
- Beware the last-file straggler: recalculate the size with the real on-disk bytes (`os.path.getsize`) and let the checker use the
  loader's parser, or one phantom offender survives every pass and wastes a cycle.

## 5. Promoting harvested material into skills (archive → skill)

Material harvested from other projects' `.md` files can become skills, but only procedure-shaped material, and only
after dedup:

1. Score relevance to the library's domain first. A document written for a different product is not a skill, and
   promoting it pollutes routing. Promotion is for reusable PROCEDURES only — client reports, retro runbooks for dead
   targets, and another agent's own skills are output, not procedure.
2. Dedup twice: skip when the derived name already exists, and skip when the derived description is ≥0.86 similar to an
   existing one (the collision gate applied at import time).
3. Clean the adopted name and category: take the `name:` inside the file, slug it, strip author/hash prefixes, pick the
   category from keywords. A skill named after its source path is unusable in the index.
4. Long sources keep their first ~6 KB in `SKILL.md`, the rest in `references/lanjutan.md`, plus the pointer line.
5. Record provenance inside the body (`Sumber asli: <path> (<bytes>)`) — the origin matters later, the source path
   alone does not.
6. When auditing "unused" material, split the number by CAUSE before acting: another tool's product documentation, a
   skill's own `references/` (used when its parent `SKILL.md` names it), internal notes, and genuinely unreachable
   depth are four different verdicts with four different actions.

## 5. Normalising the verification section (one shape, real control)

A library assembled from several sources carries the same concept under five headings (`## Verification`, `## Verify`,
`## How to verify`, `## Verifikasi diri`, none at all). Normalise the heading first, then grade the content:

1. Rewrite every variant to one canonical heading (`## Verifikasi`) with a case-insensitive heading regex; that alone is a
   whole-tree pass and cheap.
2. Count bullets per section. Under three bullets means the section is a label, not a gate — top it up from the skill's own
   structure (script names, key commands, API calls) and, when the skill is in a language the heuristics cannot read, from three
   universal control bullets: rerun with a deliberately wrong input (if it still passes, the gate is too loose), record
   input+command+real output before claiming done, compare against a peer control and treat an unexplained delta as unproven.
3. Universal bullets are a floor, not a substitute: a skill that owns a script must name it in the FIRST bullet.

Stop condition: zero sections with fewer than three bullets across the whole tree, and every bullet specific enough that a
session can execute it. Verify with a recursive glob (`**/SKILL.md`) so dotted subdirectories are included.

## 6. Report shape

`scanned / clean / fixed / still-broken`, bytes or KB moved into `references/`, elapsed time, backup path, and the explicit list
of anything left for manual work (long descriptions, collisions, files whose verification failed). If a verification failed the
report says so and names the rollback — never "done" for a tree whose checks did not pass.
