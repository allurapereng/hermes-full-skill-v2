# Verify child claims before reporting (fail closed)

## Verify child claims before reporting (fail closed)

A child's final summary is a **self-report**, not evidence. Children routinely return
"commit `abc1234`, job scheduled 00:05 UTC, gate 16/0" when the commit was never
created, the cron entry was never installed, and the script it names does not exist.
Reporting that upward as "sudah siap" is the most expensive mistake in this workflow —
the user acts on it and the work silently vanishes.

Check every externally-visible claim with one command each, in the workspace the child
actually used:

```bash
git -C <repo> cat-file -t <sha>          # "commit" that does not exist → error
git -C <repo> log --oneline -5           # is the claimed work actually the HEAD chain?
git -C <repo> status --porcelain         # uncommitted work = not delivered
crontab -l | grep <job-name>             # "scheduled" that is not in crontab
pm2 list | grep <name>                   # "running" daemon that was never started
ls -l <artifact> && sha256sum <artifact> # "written" file: size + hash
```

Rules that follow from this:

- **A sha the child quotes must resolve in the repo it claims.** If `cat-file` fails, the
  commit is fabricated or landed in a different repo (often a parent directory's `.git`).
- **"Scheduled" means an entry in `crontab -l` or a PM2 process that survives restart** —
  not a line in a child's plan. Install it yourself or report it as not installed.
- **Verify a daemon by its output file's mtime**, not by PM2 status: `PM2 online` + stale
  file = the process is running but not working.
- **A child that reports gate results must show the raw command output**, not a summary
  count. Re-run the gate from the parent if the log is missing.
- **A child's eligibility or availability claim must be re-read from the platform's own page.**
  Children report "platform X is closed to your country", "API Y is blocked", or "that programme
  is dead" from a single listing, an older blog post, or one role's residency requirement — and a
  platform-level acceptance then gets reported upward as a dead end. Check the primary artifact
  (supported-countries / eligibility / working-guidelines page, status page, changelog), quote the
  URL and the date you read it, and only then write the verdict. Distinguish "the platform excludes
  this country" from "this one role requires residency elsewhere": the first kills the plan, the
  second narrows it.
- When the claim fails, fix or re-dispatch — never "trust it and move on", and never
  re-state the failed claim in a later summary.

