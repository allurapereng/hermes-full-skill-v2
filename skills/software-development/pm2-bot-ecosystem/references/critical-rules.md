# Critical Rules

## Critical Rules

1. **NEVER use screen+wrapper.sh for new bots** — PM2 is primary
2. **Daemon bots = internal while-true loops** — NOT one-shot + wrapper sleep
3. **All bots MUST have global error handlers** — `process.on('uncaughtException')` + `process.on('unhandledRejection')` — NEVER `process.exit(1)`
4. **Crontab clean** — only PM2 comment, all scheduling inside Node.js with `setInterval()`
5. **All notifications → group chat** `-1004332134610`
6. **`pm2 restart` tanpa galat ≠ kode baru sudah jalan.** Proses bisa tetap memegang port dengan kode lama (dua kali kejadian: patch di disk "tidak bekerja" padahal hanya belum dimuat). Verifikasi TIGA hal, bukan status saja: `pm2 jlist` → `pm_uptime` berubah, `ss -ltnp | grep :PORT` → PID pemilik port = PID baru, dan perilaku yang seharusnya berubah (endpoint/baris log/angka) benar-benar berubah. Untuk perubahan env: `pm2 restart <name> --update-env`, dan untuk perubahan `env:` di ecosystem `pm2 delete` + `pm2 start ecosystem.config.js --only <name>`.

🔴🔴 **NEVER `pm2 kill` / `pm2 delete all` / `pm2 kill --silent` — HARD RULE (2026-08-18, user marah besar):**
- `pm2 kill` STOP + kills the PM2 daemon → **ALL processes in the dump die at once**, even unrelated ones (9router, gxt, interlink, discord-sniper, telegram-bot, etc.). Recovering requires re-running every `pm2 start ecosystem.config.js` + manual `pm2 start` for each loose script, and state-refresh loops / cached dashboards can break.
- **Fix ONE bot → restart ONLY that bot:** `pm2 restart <name>`. If the script path moved (subfolder), `pm2 delete <name> && pm2 start ecosystem.config.js --only <name>`.
- **To restore after an accidental `pm2 kill`:** restart each app from its ecosystem file — `cd /root/9router && pm2 start ecosystem.config.js`, `cd /root/nuxaris-bot && pm2 start ecosystem.config.js`, `cd /root/orbition-bot && pm2 start ecosystem.config.js`, `cd /root/gxt-bot && pm2 start bot.js --name gxt`, `cd /root/interlink-bot && pm2 start bot.py --name interlink --interpreter python3`, `cd /root/discord-sniper && pm2 start discord-sniper.js --name discord-sniper`, `pm2 start telegram-bot.js --name telegram-bot` — THEN `pm2 save --force`. Do NOT `pm2 kill` again to "fix" the kill.
- User's exact words: "jangan pernah lu pm2 kill pm2 list yang lu mau ya harus nya cukup restart aja bot yang difix", "larangan nyentuh pm2 list untuk dikill".
- `pm2 restart <name>` and `pm2 reload <name>` are ALWAYS safe. `pm2 delete <name>` is fine for a SINGLE named process. Only `pm2 kill` / `pm2 delete all` / `pm2 flush` (cluster-wide) are forbidden.
- ⚠️⚠️ RESTORE AFTER ACCIDENTAL `pm2 kill` — EXACT RECOVERY COMMAND SEQUENCE (2026-08-18, verified working):
  ```bash
  cd /root/9router && pm2 start ecosystem.config.js
  cd /root/nuxaris-bot && pm2 start ecosystem.config.js
  cd /root/orbition-bot && pm2 start ecosystem.config.js
  cd /root/gxt-bot && pm2 start bot.js --name gxt
  cd /root/interlink-bot && pm2 start bot.py --name interlink --interpreter python3
  cd /root/discord-sniper && pm2 start discord-sniper.js --name discord-sniper
  pm2 start telegram-bot.js --name telegram-bot
  pm2 save --force
  ```
  NOTE: `pm2 start ecosystem.config.js` picks up ALL apps in that file (nuxaris-dash, orbition, orbition-dash, etc. — check the file's `apps[]`). After this sequence ALL 8 bots (9router, nuxaris-dash, orbition, orbition-dashboard, gxt, interlink, discord-sniper, telegram-bot) come back online. NEVER `pm2 kill` again to "fix" the kill — that makes it worse.
- ⚠️⚠️ VERIFY RECOVERY WITH `pm2 list | head -15` + `ss -tlnp | grep -E '20127|3004|38943'` — confirm 8 processes online + ports listening before declaring done.

