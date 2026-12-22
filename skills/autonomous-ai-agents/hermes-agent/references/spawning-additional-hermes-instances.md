# Spawning Additional Hermes Instances

## Spawning Additional Hermes Instances

Run additional Hermes processes as fully independent subprocesses — separate sessions, tools, and environments.

### When to Use This vs delegate_task

| | `delegate_task` | Spawning `hermes` process |
|-|-----------------|--------------------------|
| Isolation | Separate conversation, shared process | Fully independent process |
| Duration | Minutes (bounded by parent loop) | Hours/days |
| Tool access | Subset of parent's tools | Full tool access |
| Interactive | No | Yes (PTY mode) |
| Use case | Quick parallel subtasks | Long autonomous missions |

### One-Shot Mode

```
terminal(command="hermes chat -q 'Research GRPO papers and write summary to ~/research/grpo.md'", timeout=300)

# Background for long tasks:
terminal(command="hermes chat -q 'Set up CI/CD for ~/myapp'", background=true)
```

### Headless long brief (`-z`) — launch that survives

For a multi-hour, self-contained mission (backtest a strategy, rewrite an engine, research a site),
write the brief to a FILE and launch a fresh session against it — never inline a 2 KB prompt in a
shell string you will retype.

```bash
# 1) brief on disk (numbered steps + "already tried and failed" list + hard rules)
#    /root/<work>/PROMPT-<TASK>.txt

# 2) launch with the terminal tool's background mode, tee to a log
terminal(background=True, notify=True, timeout=1800,
         command='cd /root/<work> && hermes -z "$(cat PROMPT-<TASK>.txt)" --yolo 2>&1 | tee sesi.log')
```

Verify liveness **before** telling the user it is running:

```bash
pgrep -af "hermes -z" | head -5     # the PID must exist
ls -l sesi.log                      # size must be > 0 within ~20 s
```

Pitfalls that cost a full round-trip:

- **`$(cat WRONG/PATH.txt)` yields an empty prompt and the session "fails" politely.** With no brief the CLI
  drops into interactive mode, prints the banner, then `Warning: Input is not a terminal (fd=0)` and
  `Shutting down… Goodbye!` — exit code 0, no work done. This is indistinguishable from a provider failure
  unless you read the tail. Before launching: `ls -l <brief>` (size must be > 0) and echo the first line
  (`head -1`); prefer the brief in the work directory and `cd` there first so the relative path is exercised.
- **A banner-only log is not a provider error.** `Goodbye!`/`Shutting down` means the prompt never arrived;
  `HTTP 401` / `429` lines mean the model call was rejected. Different cures — re-check the path in the first
  case, route the egress in the second (`references/fallback-provider-chain.md`).

- **`(setsid nohup hermes ... &)` returns exit 0 with a 0-byte log and no process.** A detached
  subshell can be reaped before the CLI initialises. Use the background terminal mode above; it
  tracks the process. Never report "session started" from the launcher's exit code alone.
- **Always put the brief in a file.** Inline quoting breaks on apostrophes, `$`, and backticks, and
  the failure looks like a silent no-op rather than a prompt error.
- **Give the child the negative results.** Listing what was already tried and failed (with the exact
  commands and HTTP codes) is what keeps it from repeating dead ends; without it the child re-runs
  them and burns the whole budget.
- **Ask for a durable artefact path** (`bt_<name>.json`, `sesi.log`, `references/<topic>.md`) so the
  parent can verify the work instead of trusting the child's summary.
- Two independent long briefs can run in parallel; both write their own log and artefact.

### Stopping a spawned session (the user says "skip this")

Stopping is not the mirror of launching, and a wrong kill either leaves the child working or takes out the
shell that issued it.

```bash
# at launch, keep the wrapper PID — this is the only reliable handle
WRAP=<pid from the launch result>
# stop: children first, then the wrapper, with SIGKILL
for c in $(ps -eo pid,ppid | awk -v w="$WRAP" '$2==w{print $1}'); do kill -9 "$c"; done
kill -9 "$WRAP"
# verify: must print 0
ps -eo pid,args | grep -F "PROMPT-<TASK>.txt" | grep -v grep | wc -l
```

Rules:

- **SIGTERM usually does not stop it.** The launch shape is `/bin/sh -lic ... hermes -z "$(cat PROMPT.txt)" | tee log`;
  the wrapper ignores or outlives TERM, keeps the pipe open, and the child keeps running. Use `kill -9` on the
  children and then the wrapper, and confirm with the `wc -l` above — "I killed it" without that check is a claim.
- **Never select victims with a pattern that also appears in the killing command.** A loop shaped like
  `pgrep -f "hermes -z"` + `case "$cmdline" in *PROMPT-X*)` matches its own shell, `kill`s it mid-run, and the
  report afterwards ("session stopped") is false while half the targets survive. Kill by saved PID, or build the
  pattern from concatenated pieces so the literal never appears in your own cmdline.
- **A living PID is not a working session.** A wrapper waiting on a dead child sits at `0.0%` CPU and looks alive
  forever. Read `ps -eo pid,etime,pcpu,args` before telling the user it is still running — and treat a 0-byte log
  as "no output yet", never as "working".
- **Report the state that exists, not the intent**: `ps` count after the kill, log size, and whether the artefact
  (entry file, commit, submission id) was created. If it was not, say so in one line and move on.

### Verify the child's artefacts before repeating them

A child's final message is a self-report, and it over-claims: it will name a commit, a scheduled job,
and a rebuilt file that do not exist on disk — because the commit was never made, the cron entry was
only described, and a `write_file` was refused mid-run. Report none of it until you check:

```bash
git -C <repo> log --oneline -3                # is the named sha actually HEAD or an ancestor?
git -C <repo> cat-file -t <sha>               # "commit" or "TIDAK ADA" — decisive
ls -l <file the child claims to have rebuilt> # size unchanged = not rebuilt
crontab -l | grep <job>                       # scheduled? empty means it never landed
pm2 list | grep <job>                         # long-running? likewise
```

Rules that follow from that:

- **A commit sha in the child's prose is not a commit.** `git cat-file -t <sha>` answers in one second;
  if it says the object is missing, the work was never committed no matter how confident the summary was.
- **"Scheduled for <time>" is a claim about crontab/pm2, not about intent.** Check the scheduler itself;
  a described job that was never registered runs at no time.
- **When a tool refused a write, the child still tends to describe the new content.** Look for a
  verifier warning in its output (`File-mutation verifier`) and re-read the file: the old bytes usually
  survive, so anything downstream (a submit, a measurement) still uses the old version.
- **Re-measure the numbers you intend to quote** (size, score, hash) from disk rather than copying the
  child's table; if they disagree, the parent's numbers win and the discrepancy is reported.
- Report the split plainly: what landed, what did not, and the one command that proves each.

### Interactive PTY Mode (via tmux)

Hermes uses prompt_toolkit, which requires a real terminal. Use tmux for interactive spawning:

```
# Start
terminal(command="tmux new-session -d -s agent1 -x 120 -y 40 'hermes'", timeout=10)

# Wait for startup, then send a message
terminal(command="sleep 8 && tmux send-keys -t agent1 'Build a FastAPI auth service' Enter", timeout=15)

# Read output
terminal(command="sleep 20 && tmux capture-pane -t agent1 -p", timeout=5)

# Send follow-up
terminal(command="tmux send-keys -t agent1 'Add rate limiting middleware' Enter", timeout=5)

# Exit
terminal(command="tmux send-keys -t agent1 '/exit' Enter && sleep 2 && tmux kill-session -t agent1", timeout=10)
```

### Multi-Agent Coordination

```
# Agent A: backend
terminal(command="tmux new-session -d -s backend -x 120 -y 40 'hermes -w'", timeout=10)
terminal(command="sleep 8 && tmux send-keys -t backend 'Build REST API for user management' Enter", timeout=15)

# Agent B: frontend
terminal(command="tmux new-session -d -s frontend -x 120 -y 40 'hermes -w'", timeout=10)
terminal(command="sleep 8 && tmux send-keys -t frontend 'Build React dashboard for user management' Enter", timeout=15)

# Check progress, relay context between them
terminal(command="tmux capture-pane -t backend -p | tail -30", timeout=5)
terminal(command="tmux send-keys -t frontend 'Here is the API schema from the backend agent: ...' Enter", timeout=5)
```

### Session Resume

```
# Resume most recent session
terminal(command="tmux new-session -d -s resumed 'hermes --continue'", timeout=10)

# Resume specific session
terminal(command="tmux new-session -d -s resumed 'hermes --resume 20260225_143052_a1b2c3'", timeout=10)
```

### Tips

- **Prefer `delegate_task` for quick subtasks** — less overhead than spawning a full process
- **Use `-w` (worktree mode)** when spawning agents that edit code — prevents git conflicts
- **Set timeouts** for one-shot mode — complex tasks can take 5-10 minutes
- **Use `hermes chat -q` for fire-and-forget** — no PTY needed
- **Use tmux for interactive sessions** — raw PTY mode has `\r` vs `\n` issues with prompt_toolkit
- **For scheduled tasks**, use the `cronjob` tool instead of spawning — handles delivery and retry
- **"delegate_task is capped at N" reports** — see `references/delegate-task-concurrency-diagnosis.md`. Three real cap paths in Hermes; if none fired, the model is self-limiting and rationalising it as "the runtime caps."
- **"Can $external_app use my Nous Portal subscription / OAuth?"** — see `references/portal-auth-for-third-party-apps.md`. Walk the user through three layers (plugin-vs-app, what Portal actually exposes, local-broker-proxy option).

