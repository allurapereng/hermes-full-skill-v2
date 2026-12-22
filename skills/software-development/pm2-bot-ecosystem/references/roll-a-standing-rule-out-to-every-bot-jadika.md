## Roll a standing rule out to every bot ("jadikan perintah dasar untuk semua bot")

When the operator wants one rule to bind every agent/bot on the box, ship four verifiable artefacts — rule
file, planted clause in the always-loaded constitution + `AGENTS.md`, a marker in every bot's directory/entry
script, and a re-runnable checker that writes a registry JSON with a pass/fail count.

Short form: parse `pm2 jlist` (not the table) for `name` / `pm_cwd` / `pm_exec_path`; inject a
**comment-only** marker (`.py`/`.sh` → `#`, `.js` → `//`) into entry scripts whose suffix is a script — a
binary `pm_exec_path` (`/usr/sbin/tor`, `/usr/bin/Xvfb`, `bash -c` wrappers) is not a target — after copying
each file to `.bak-<tag>`; mirror the rule text as `AGENT-RULE.md` in each cwd; skip any file that already
contains the marker string; dry-run the plan first; then prove it by reading the marker back and counting.

Plant the clause at the **top** of the live `SOUL.md` (back it up first — it is the file you cannot
reconstruct) and give the clause the rule file's path instead of duplicating the text.

Full procedure, safe-write tables, the checker's six conditions, and the pitfalls: `references/fleet-rule-rollout.md`.

