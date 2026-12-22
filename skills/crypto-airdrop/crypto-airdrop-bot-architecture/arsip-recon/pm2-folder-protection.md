# PM2 Folder Protection — JANGAN HAPUS SEMBARANGAN

## Insiden: 2026-09-24 — 4 folder bot kehapus

Operator minta bersihin penyimpanan. Agent hapus folder yang dikira duplikat:
- `/root/interlink-bot/` (bot.py, server.js)
- `/root/orbition-bot/` (bot.js, dashboard-server.js)
- `/root/rialo-bot/` (sentinel.js, dashboard_server.js)
- `/root/thor-bot/` (thor.js, dashboard_server.js)

**Semua ternyata dipake PM2.** Operator marah. Bot masih jalan di memory tapi kalo restart PM2, filenya ilang.

## SOP Aman Hapus Folder

1. **CEK DULU** — `pm2 list | grep online`, `pm2 describe <nama> | grep "script path"`
2. Folder yang ada `bot.js`, `bot.py`, `sentinel.js`, `thor.js` = TANDA dipake PM2
3. Kalo ragu → **JANGAN HAPUS**. Tanya operator
4. Log/cache → hapus isinya aja, jangan foldernya:
   ```bash
   rm -rf /root/9router/.next/standalone/logs/*   # ✅ aman
   rm -rf /root/9router/                           # ❌ JANGAN
   ```

## Kalo TERLANJUR kehapus

PM2 masih online (process di memory):
```bash
# Bikin ulang folder + file stub biar path ada
mkdir -p /root/interlink-bot
touch /root/interlink-bot/bot.py /root/interlink-bot/server.js
```
Tapi kode aslinya tetap hilang. Cuma mencegah error pas PM2 restart.