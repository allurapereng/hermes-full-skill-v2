# PM2_HOME: which daemon am I talking to?

## PM2_HOME: which daemon am I talking to?

`pm2` resolves its state directory from `PM2_HOME`, which defaults to `$HOME/.pm2`. Change `HOME` in a
shell (e.g. to run a lab node under `HOME=/root/chainmain-lab`) and every later `pm2` call in that
shell addresses a **different, empty daemon**: `pm2 list` prints an empty table, `pm2 save` writes a
new dump into that other directory, and `pm2 start` registers processes the operator never sees.

Symptom that costs an hour: "the PM2 list is gone" — while the services are in fact still running and
still serving their ports. **Never diagnose PM2 from a shell whose HOME you changed.**

```bash
export HOME=/root PM2_HOME=/root/.pm2      # pin it before every pm2 read/write
pm2 ping && pm2 jlist | python3 -c "import sys,json;d=json.load(sys.stdin);print(len(d))"
ls -la /root/.pm2/dump.pm2 /root/*/.pm2/dump.pm2 2>/dev/null   # spot stray daemons
```

Rules:
- Cross-check the daemon against the ports before believing a list: `ss -ltnp | grep -E ':<port>'`
  prints the real owner PID. A service answering 200 with an "empty" PM2 list means wrong PM2_HOME,
  not a dead service.
- Found a stray daemon (lab HOME, etc.)? `HOME=<stray> PM2_HOME=<stray>/.pm2 pm2 delete all` then
  `pm2 kill` for that one, and re-save from `/root`. Do not `pm2 kill` the real daemon.
- **Never `pm2 resurrect` blindly** when services are already running: the dump restarts them on top
  of live processes and they die on `bind: address already in use`, then crash-loop under a name that
  looks healthy. Free the port first (below) or skip resurrect entirely.

