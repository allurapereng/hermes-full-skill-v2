# Disk Maintenance (9router fills the disk silently)

## Disk Maintenance (9router fills the disk silently)

9router writes a request log file per AI call into `.next/standalone/logs/`. On a busy instance these accumulate into the **gigabytes** (seen: 2.2G across 1,318 files) and are the #1 disk consumer on the VPS. They are pure logs — **safe to delete while 9router is running** (the PM2 process keeps its own stdout log; only the per-request files under `.next/standalone/logs/` are deleted).

Safe cleanup when the operator reports "penyimpanan hampir 70%" (confirm scope first, then run):
```bash
rm -rf /root/9router/.next/standalone/logs/*    # request logs — largest, safe
rm -rf /root/9router/.next/cache                 # webpack build cache — safe, rebuilt on next build
rm -rf /root/.npm/_npx                            # npx cache — safe, re-downloaded on demand
apt-get clean                                     # apt cache — safe
```
Verify 9router survived with `pm2 list | grep 9router` (still `online`) and `curl -s -o /dev/null -w "%{http_code}" http://localhost:20127/v1` (401/200/307 all fine — 401 means auth-gated, 307 means redirect to login).

**Confirm-before-delete workflow**: inventory with `du -h --max-depth=1 /root` and `du -sh /root/9router/.next/standalone/logs`, present a table (location / size / safe-to-delete), and ask which scope. Do NOT touch `/usr/local/lib/hermes-agent` (1.5G, the agent runtime), `/root/.hermes` (agent data), or `/root/.agent-browser` (browser automation) unless explicitly ordered. Snaps (old `lxd` revisions) are also deletable but leave them unless asked — they are system-managed.

---

