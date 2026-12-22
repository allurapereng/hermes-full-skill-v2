# Periodic-job hygiene under PM2

A job that is `online` in `pm2 list` is not a job that works. Everything below was measured on a periodic
scanner loop that reported `online` for three rounds while executing nothing.

## 1. "online" is a claim; the round log is the proof

- `status=online` only means PM2 started *something* and is respawning it. A wrapper that dies instantly
  (`Permission denied`, wrong interpreter, missing arg) stays online and even shows growing restart counts.
- Verification = a **fresh, timestamped entry written by the job itself** after the current schedule tick:
  read the loop's own log/state file and confirm a new line exists with a time later than your last check.
- Report machine health as: round number · targets processed · findings that cleared the bar — never as a
  PM2 status word. If you cannot quote a new log line, do not say the machine is running.

## 2. The wrapper must name its interpreter

A generic `loop.sh <cmd> <seconds>` that runs `"$1"` directly only works for executable files. Either:

```bash
# preferred: wrapper invokes the interpreter explicitly
while true; do /usr/bin/env python3 "$1" >> "$LOG" 2>&1; sleep "$2"; done

# or make the target executable and keep its shebang
chmod +x /path/to/job.py
```

Prefer `/usr/bin/env python3` (or the absolute interpreter path) over a bare `python3` — a PATH shim is read as
the script itself and the process dies with confusing byte-level errors.

## 3. One lock per periodic job (anti-overlap)

A manual run started while the scheduled run is mid-round produces double rounds: duplicated notifications,
racing writes to the same state file, and counts that disagree. Take a non-blocking lock at the top of `main()`
and exit quietly when it is held:

```python
import fcntl
def ambil_kunci(path="/tmp/job.lock"):
    f = open(path, "w")
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return f
    except OSError:
        return None
```

An honest "another round is running, exiting" line in the log is the correct outcome, not a failure.

## 4. State/queue readers must tolerate both container shapes

- A file named `*.jsonl` may actually be a pretty-printed JSON **array** (one object per several lines). Parse
  the whole file as an array first, then fall back to line-by-line, and count+skip malformed lines instead of
  letting one bad line abort the round.
- A large "N broken lines" count is a parser signal, not a data-quality finding — check the container shape
  before believing the queue is corrupt.
- Keep a per-target timestamp map in the state file and re-scan after a TTL (e.g. 24 h) so the sweep is
  continuous rather than "finished once".

## 5. Ledger everything the round did — silently

Write one line per target per round (hosts probed, candidates found, findings that cleared the bar) to
`findings/LEDGER-*.md` or an append-only log. The operator is notified only for findings that passed the bar;
the ledger is what makes "nothing found" auditable later and what proves the round actually ran.
