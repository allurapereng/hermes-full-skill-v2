# Adopting live processes PM2 no longer tracks

## Adopting live processes PM2 no longer tracks

PM2 cannot adopt a running process; the only path is a rolling restart per service, one name at a time,
with a fallback so the service never stays down.

1. Read the spec from the dump, not from memory:
   `python3 -c "import json;[print(p['name'],p['pm_exec_path'],p.get('args'),p.get('exec_interpreter'),p['pm_cwd']) for p in json.load(open('/root/.pm2/dump.pm2'))]"`
2. Match the **live PID** by substring on `/proc/<pid>/cmdline` (strip NULs first). Matching argv
   element-by-element fails on padded cmdlines and silently finds nothing — a zero-match service is
   then skipped and you report a clean run over half the fleet.
3. `SIGTERM` that exact PID, wait for it to disappear, then
   `pm2 start <exec> --name <n> --cwd <cwd> --force` (+ `-- <args>` and `--interpreter <venv python>`
   when the dump has them). `--force` is required when PM2 still holds a stale entry for the name.
4. Fallback launcher must use the interpreter: `[<venv>/bin/python, <script>]`, never the `.py` file
   itself — a script without the executable bit fails `PermissionError: [Errno 13]` and leaves the
   service dead.
5. Verify per service by **port**, not status: `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:<port>/`
   and re-read the PID from `ss -ltnp`. Only then `pm2 save`.

Two services fighting for one port (typical: a scanner panel and a media panel both defaulting to 8080)
is not a bug to force — park one (`pm2 stop <name>`), say which one now owns the port, and let the
operator choose. Repeated `restart=N` growth on one name means exactly that conflict.

