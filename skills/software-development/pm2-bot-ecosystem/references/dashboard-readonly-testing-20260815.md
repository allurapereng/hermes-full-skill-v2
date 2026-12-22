# Read-Only Dashboard Testing + cluster_mode vs fork_mode

Session: 2026-08-15 (Nuxaris dashboard verification, port 3004 / external 34243).

## Operator hard rule: test WITHOUT touching scripts

When the operator says "cek / test / pastiin fitur web dashboardnya berfungsi" he FORBIDS editing finished scripts:
"larang sentuh script yang udah jadi ini, sebelum ada perintah gue bilang fix atau perbaikan."
So: read-only diagnosis only. No edits, no "while I'm here" fixes. Report what you find, ask before changing anything.

## Read-only test procedure (verified working)

```bash
B=http://127.0.0.1:<PORT>
# 1) GET endpoints — all should be 200:
for ep in "/" "/dashboard" "/api/status" "/api/config" "/api/quotes" "/api/fee-store" "/api/account-states" "/api/quest" "/api/rotation" "/api/profit" "/api/solana-wallets" "/api/ledger"; do
  echo "$(curl -s -o /dev/null -w '%{http_code}' "$B$ep")  $ep"
done
# 2) POST behaviors that are safe / in-memory / validation-only:
curl -s -X POST "$B/api/pause-account" -H 'Content-Type: application/json' -d '{"username":"<acct>","action":"pause","seconds":1,"reason":"test"}'
curl -s -X POST "$B/api/import-account" -H 'Content-Type: application/json' -d '{}'   # expect 400 {"error":"Email wajib diisi"}
# 3) Sensitive-file exposure check — MUST be 404 (registered.json holds private keys/mnemonics):
curl -s -o /dev/null -w '%{http_code}\n' "$B/results/registered.json"
# 4) Wrong-method / unknown-route checks — expect 404, not crash:
curl -s -o /dev/null -w '%{http_code}\n' -X POST "$B/api/status"
curl -s -o /dev/null -w '%{http_code}\n' "$B/api/does-not-exist"
# 5) External reachability — use Jina reader from OUTSIDE (in-VPS curl of public IP lies, hairpin NAT):
curl -s "https://r.jina.ai/http://<PUBLIC_IP>:<EXTERNAL_PORT>/" | head -c 500
```

## Pitfalls discovered

1. **POST `/api/config` with `{}` rewrites swap-config.json from memory** → file md5 changes even with no value change (key order normalizes, and any `DEFAULT_CONFIG` keys not yet in the file — e.g. `pingpong` — get persisted). This is NORMAL endpoint behavior (loadConfig merges defaults, saveConfig writes whole object). NOT a bug. Explain it; don't alarm.
2. **Pause/resume lines in the PM2 log may be the operator testing the UI themselves** — at 01:42-01:43 four accounts got paused/resumed; it was the operator clicking the dashboard buttons. Don't jump to "security incident"; confirm before investigating.
3. **`POST /api/import-account` with empty body → 400 HTML** (Express body-parser), with `{}` → 400 JSON. Both fine; just note the difference if asked.

## cluster_mode vs fork_mode

- `pm2 start <script>.js --name foo` → `fork_mode`.
- `pm2 start ecosystem.config.js` (with `instances: 1`) → `cluster_mode`, still ONE process.
- Both equally stable; `instances:1` cluster = fork in practice. Do NOT "fix" cluster to fork just to match siblings — no functional difference, and changing it risks an unnecessary restart.
- Observed: nuxaris-dash = cluster (restarted via its `ecosystem.config.js`), interlink-web/orbition-dash = fork. All online, 0 unstable restarts.
- Persistence identical: `pm2 save --force` + systemd `pm2-root.service` (`ExecStart=pm2 resurrect`) revive all processes across gateway restarts AND VPS reboots. Restarting Hermes gateway does NOT touch PM2 processes.

## Report format the operator expects

Table of results grouped: Render/Access, API endpoints, Security (sensitive files 404), Error-handling. State explicitly "no scripts touched / semua aman". Flag anything suspicious as "catatan" (note), not as an action taken.
