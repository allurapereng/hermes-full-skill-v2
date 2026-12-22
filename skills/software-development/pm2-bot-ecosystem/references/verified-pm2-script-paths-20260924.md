# Verified PM2 Script Paths (2026-09-24)

Sumber: `cat ~/.pm2/dump.pm2 | python3 -c "import sys,json; [print(f'{p.get(\"name\",\"?\"):20s} -> {p.get(\"pm_exec_path\",\"?\")}') for p in json.load(sys.stdin)]"`

## Daftar Lengkap

| PM2 Name | Script Path | Folder Asli | Type |
|----------|-------------|-------------|------|
| 9router | `/root/9router/.next/standalone/server.js` | `/root/9router/` | Next.js standalone |
| orbition | `/root/orbition-bot/bot.js` | `/root/orbition-bot/` | Node.js one-shot |
| orbition-dashboard | `/root/orbition-bot/dashboard-server.js` | `/root/orbition-bot/` | Express dashboard |
| interlink | `/root/interlink-bot/bot.py` | `/root/interlink-bot/` | Python bot |
| interlink-web | `/root/interlink-bot/server.js` | `/root/interlink-bot/` | Express dashboard |
| rialo-sentinel | `/root/rialo-bot/sentinel.js` | `/root/rialo-bot/` | Node.js sentinel |
| rialo-dash | `/root/rialo-bot/dashboard_server.js` | `/root/rialo-bot/` | Express dashboard |
| thor | `/root/thor-bot/thor.js` | `/root/thor-bot/` | Node.js bot |
| thor-dash | `/root/thor-bot/dashboard_server.js` | `/root/thor-bot/` | Express dashboard |
| pm2-office-server | `/root/pm2-office-room/server/index.js` | `/root/pm2-office-room/` | Express server |
| pm2-office-monitor | `/root/pm2-office-room/pm2-monitor-v2.js` | `/root/pm2-office-room/` | PM2 monitor |

## Cara Dapatkan Data Ini

```bash
# Dari dump PM2 (paling akurat)
cat ~/.pm2/dump.pm2 | python3 -c "
import sys, json
data = json.load(sys.stdin)
for proc in data:
    name = proc.get('name','?')
    script = proc.get('pm_exec_path','?')
    cwd = proc.get('pm_cwd','?')
    print(f'{name:20s} -> {script}')
    print(f'  cwd: {cwd}')
"

# Dari PM2 langsung (satu per satu)
for name in 9router interlink orbition rialo thor; do
  echo "--- $name ---"
  pm2 describe $name 2>/dev/null | grep -E "script path|exec cwd"
done
```

## Yang GAK PUNYA FOLDER DI `/root/<nama>-bot/`

Hanya **pm2-office-server** dan **pm2-office-monitor** yang jalannya dari `/root/pm2-office-room/`. Semua bot lain (interlink, orbition, rialo, thor) punya folder mandiri di `/root/<nama>-bot/` — JANGAN DIHAPUS.

## Notes

- `9router` jalannya dari `/root/9router/.next/standalone/server.js` — hasil build Next.js output standalone
- Folder `interlink-bot` berisi 2 proses (interlink + interlink-web) — jangan hapus
- Folder `orbition-bot` berisi 2 proses (orbition + orbition-dashboard) — jangan hapus
- Folder `rialo-bot` berisi 2 proses (rialo-sentinel + rialo-dash) — jangan hapus
- Folder `thor-bot` berisi 2 proses (thor + thor-dash) — jangan hapus