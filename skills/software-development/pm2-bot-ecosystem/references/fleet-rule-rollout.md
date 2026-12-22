# Rolling a standing rule out to every bot on the box

When the operator says "make this the base rule for ALL bots/agents on this machine", the deliverable
is not an announcement — it is four artefacts they can verify, and a number for each:

1. the rule text itself, as a file the bots can read (`PERINTAH-DASAR.md`-style, one page, numbered clauses),
2. the rule planted in the always-loaded constitution (top of the live `SOUL.md`, plus an `AGENTS.md`),
3. a marker in every bot's own files/directory so a future session sees it without being told,
4. a checker that re-derives (1)-(3) from disk and writes a registry JSON + a pass/fail count.

## 1. Enumerate the fleet programmatically — never hand-count

```bash
pm2 jlist > /tmp/fleet.json    # full objects, not the pretty table
```
Per app take `name`, `pm2_env.pm_cwd` (or `cwd`), `pm2_env.pm_exec_path`, `pm2_env.status`.
Keep only entries whose cwd starts with `/root` — that is the "bots we own" boundary.

**`pm_exec_path` is often not a script.** For `bash -c '...'` wrappers, system daemons
(`/usr/sbin/tor`), or X servers (`/usr/bin/Xvfb`) the path is a binary with no extension. Decide by
suffix, not by trust: inject only into `.py`, `.js`, `.mjs`, `.cjs`, `.sh`; everything else gets the
rule file in its directory and nothing more. Skip `/usr/**` outright.

## 2. Two safe write channels

| Channel | Write | Idempotency test |
|---|---|---|
| `<cwd>/AGENT-RULE.md` | copy of the rule (full text) | overwrite is fine — it is a mirror |
| entry script (EOF) | one marker block in the language's comment syntax | skip if the marker string already appears in the file |

Rules that make it safe on a live box:

- **Comment-only injections.** `.py`/`.sh` → `#`, `.js` → `//`. A comment cannot change behaviour, and it
  takes effect on the next restart, so running bots are never interrupted mid-edit.
- **Copy every file before appending** (`<file>.bak-<tag>`), and print the per-bot outcome
  (`disisipkan` / `sudah ada` / `tipe bukan .js/.py/.sh`).
- **One marker per file, forever** — check for the marker string first; a re-run must produce `sudah ada`,
  not a second block.
- Do a `--kering` (dry-run) pass first and print the plan; the operator can veto any bot by name before the write.
- After the write, re-read `pm2 list` statuses: a comment append cannot break a process, but if one was
  already flapping you must not be blamed for it — show the before/after status counts.

## 3. Plant the rule in the always-loaded layer first

- Back up the live constitution before patching it: `cp SOUL.md backup/SOUL.md.pre-<tag>`; it can be
  hundreds of KB of accumulated history and is the one file you cannot reconstruct.
- Insert at the **top** (a numbered clause above the existing `## 0. PRECEDENCE`) and make the clause name
  the rule file path — the always-loaded text should point at the rule, not duplicate it.
- Add the P1 layer (`AGENTS.md`) with the mandatory workflow steps and the maintenance rules, so both the
  identity layer and the operations layer carry it.
- Keep the live constitution lean: if a section never resolves a conflict, delete it rather than letting it grow.

## 4. The shell side

Put the package's helper functions in their own file and add ONE source line to `~/.bashrc` **above**
the interactive guard, guarded for bash:

```bash
# ~/.bashrc, inserted before:  [ -z "$PS1" ] && return
[ -n "$BASH_VERSION" ] && [ -f /root/<pkg>/hooks/pipeline.sh ] && . /root/<pkg>/hooks/pipeline.sh
```

- Below the guard it never runs for `bash -c` (the guard returns first); inline function bodies in
  `.bashrc` are worse — keep them in the sourced file.
- The `[ -n "$BASH_VERSION" ]` guard stops `sh`/`dash` erroring on bash-only builtins (`shopt`) — without it
  every `/bin/sh` invocation prints noise.
- Keep the sourced file free of `/dev/null`: a command whose sourced script mentions it can be refused by
  the runtime's lifecycle guard before it runs. Source the package file directly instead of `.bashrc`.
- Verify from a real login shell: `bash -lc 'type -t <fn>'` → `function`, and run one function for real.

## 5. The checker is the deliverable

`tools/paku_cek.py`-style script, re-runnable, writes `PAKU.json` and exits non-zero on any miss:

| Check | Pass condition |
|---|---|
| constitution clause | rule path string present in `SOUL.md` |
| operations clause | rule path string present in `AGENTS.md` |
| shell hook | `pipeline.sh` appears in `.bashrc` **before** `[ -z "$PS1" ]` (compare string offsets) |
| mirrors | count of `AGENT-RULE.md` under the root > 0 |
| markers | count of scripts containing the marker > 0 |
| fleet scope | `N/N` PM2 apps have cwd under the root |

Report as `lulus: 6 · gagal: -` with the raw counts, and print a few example paths so the operator can
spot-check. A rule rollout without the checker is a claim, not a fact.

## Pitfalls

- **Do not scan the whole filesystem for the marker** on a busy box: filter `node_modules/`, `.hermes/`,
  and the package's own tools directory, or the pass takes minutes and reports the package as its own client.
- **A binary `pm_exec_path` is not a target** — writing a `#` line into an ELF file corrupts it. Suffix-check first.
- **`pm2 list`'s table is for humans**; parse `pm2 jlist` JSON when you need cwd/script per app.
- **Status after the write ≠ proof of the write.** Prove the marker by reading it back out of one file
  (`tail -3 <file>`) and counting files that contain it.
- **Do not run the package's own installer over the live tree to "apply" the rule** — it may rewrite the
  constitution you just patched with a condensed version. Install in a scratch `ROOT` and diff first.
