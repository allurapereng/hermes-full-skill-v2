# Common Pitfalls

## Common Pitfalls

0. 🔴🔴 **JANGAN HAPUS FOLDER BOT YANG KELIHATAN DUPLIKAT TANPA VERIFIKASI (2026-09-24, operator marah besar)**

   Folder `/root/interlink-bot/`, `/root/orbition-bot/`, `/root/rialo-bot/`, `/root/thor-bot/` adalah **folder kerja asli**, BUKAN duplikat dari `pm2-office-room/`. Script path PM2 langsung mengarah ke `/root/<nama>-bot/`.

   **WAJIB lakukan ini SEBELUM menghapus folder berakhiran `-bot/`:**

   ```bash
   # Catat SEMUA script path PM2 — ini sumber kebenaran
   cat ~/.pm2/dump.pm2 | python3 -c "
   import sys, json
   data = json.load(sys.stdin)
   for proc in data:
       name = proc.get('name','?')
       script = proc.get('pm_exec_path','?')
       print(f'{name:20s} -> {script}')
   "
   # Cocokkan folder yang mau dihapus ke daftar script path
   # Kalo ada di daftar, JANGAN DIHAPUS — itu folder asli bot!
   ```

   **Daftar script path asli (verified 2026-09-24):**

   | PM2 Name | Script Path |
   |----------|-------------|
   | orbition | /root/orbition-bot/bot.js |
   | orbition-dashboard | /root/orbition-bot/dashboard-server.js |
   | interlink | /root/interlink-bot/bot.py |
   | interlink-web | /root/interlink-bot/server.js |
   | rialo-sentinel | /root/rialo-bot/sentinel.js |
   | rialo-dash | /root/rialo-bot/dashboard_server.js |
   | thor | /root/thor-bot/thor.js |
   | thor-dash | /root/thor-bot/dashboard_server.js |
   | pm2-office-server | /root/pm2-office-room/server/index.js |
   | pm2-office-monitor | /root/pm2-office-room/pm2-monitor-v2.js |
   | 9router | /root/9router/.next/standalone/server.js |

   Hanya `pm2-office-server` dan `pm2-office-monitor` yang dari `pm2-office-room/`. Semua bot lain punya folder **mandiri** — jangan dihapus.

   **Kalo folder kehapus, proses PM2 tetap ONLINE** (script di memory). Tapi kalo restart, bot gak nyala. Recovery: bikin folder + file stub biar path ada, operator restore kode asli.

1. **PM2 cache dump.pm2** — After changing `package.json` (e.g., removing `"type": "module"`), must `pm2 delete <name> && pm2 save --force && pm2 start ...` — simple restart loads cached dump

17. **NAT VPS port mapping mismatch** — Dashboard code listens on one port (e.g., 3109) but provider NAT panel maps External to different Internal port (e.g., 3003). Fix: edit dashboard server code to listen on the Internal port that NAT maps to, then `pm2 restart <dashboard-name>`. Verify with `ss -tlnp | grep -E 'PORT'`.

18. **Not all bots have web dashboards** — GXT & Gram use `live-dashboard-api.js` which are CLI scripts (print to console), NOT HTTP servers. No `express`, `app.listen()`, `createServer()` present. NAT mapping for their "dashboard ports" (3002, 3004, etc.) will fail — no process listens there. Only InterLink, Orbition, Grofty have actual Express dashboards.

19. **Verify bot directories exist before NAT config** — Cashback (`/root/cashback-bot`) and CADE (`/root/cade-bot`) directories may not exist. Check with `ls -la /root/ | grep bot` before assuming dashboard ports.

20. **Post-edit verification command** — After changing dashboard PORT in code, always verify with:
   ```bash
   ss -tlnp | grep -E '300[1-9]|310[0-9]'
   ```
   Confirms the Node process is actually listening on the expected internal port.

21. **Orbition bot config format** — `accounts.json` uses FLAT `tokens` object: `{ "tokens": { "akun1": "JWT", "akun2": "JWT" } }` — NOT nested `accounts` with email/password. Bot code (`bot.js`) expects `config.tokens[name]` directly. Adding email/password fields breaks token refresh logic.

22. **Orbition uses WEB DASHBOARD ONLY** — No Telegram bot token needed in config. `sendTelegram()` calls in bot.js will fail (404) if `botToken`/`chatId` missing. Remove Telegram vars from config and delete `sendTelegram` function from bot code if not used.

23. **Orbition token refresh pattern** — Proactive refresh at 30 min threshold (`REFRESH_THRESHOLD_MS = 30 * 60 * 1000`). `ensureValidToken()` checks JWT `exp` claim, calls `/api/auth/refresh` with Authorization header first, falls back to cookie-only. On 401, `refreshToken()` retries automatically and updates `config.tokens[name]`. Ensure JWT format valid (3 parts, base64 payload with `exp`).

24. **Config key consistency** — When changing `accounts.json` structure (tokens vs accounts), MUST update ALL references in bot.js: `loadConfig()`, `runCycle()`, `runAccount()`, `ensureValidToken()`, 401 handler, `sendDashboardReport()`. Missed one = bot runs but tokens never refresh.

25. **Moving a script into a subfolder breaks PM2's cached script path — `pm2 restart` is NOT enough.** When you move `dashboard_server.js` from repo root into `dashboard/` and update `ecosystem.config.js`, `pm2 restart <name>` keeps running the OLD cached path (the moved-away file) and may even report "not found". Fix: `pm2 delete <name>`, then `pm2 start ecosystem.config.js` (or `pm2 start <new-path> --name <name>`), then verify with `pm2 describe <name> | grep -E 'script path|status'` that the new path is live and restarts=0. Remember `pm2 save` afterwards. Also update ALL in-code relative paths when moving a file: `require('./x')` → `require('../x')`, `sendFile(__dirname,'sub','file.html')` → `sendFile(__dirname,'file.html')`, and any `cwd`-relative references in the ecosystem config.
26. **Dashboard panel baca log dari path yang salah** — bot yang jalan di PM2 menulis log ke `/root/.pm2/logs/<nama>-out.log`, BUKAN `<folder-bot>/logs/<x>.log` yang diasumsikan kode dashboard. Gejala: panel log kosong "log belum ada" padahal bot aktif. Sebelum lapor dashboard kosong, cari dulu path log aslinya (`pm2 describe <nama> | search output log` / `pm2 logs <nama> --nostream`) dan arahkan pembacaan dashboard ke path itu; data klaim/progress di panel juga kosong kalau nol operasi sukses — bedakan "dashboard salah baca" vs "memang belum ada kejadian".
2. **Hermes env injection** — Gateway injects `TELEGRAM_*` vars into child processes, overriding `.env`. Fix in Python `load_env()`: skip `os.environ` override for `TELEGRAM_` prefixed keys
3. **One-shot bots looking "dead"** — Use daemon mode (internal loop) so screens always show active process
4. **Forgetting `pm2 save --force`** — After any ecosystem change, save or it won't persist across reboots
5. **Watchdog redundancy** — Old screen+wrapper watchdog (`/root/watchdog-screens.sh` in crontab */5) is REDUNDANT with PM2's native autorestart + systemd. Remove it.
6. **Python bots need `interpreter: 'python3'`** — PM2 runs non-.js via Python by default, but explicit `interpreter: 'python3'` ensures correct runtime (e.g., InterLink bot.py, xreign-token-refresh.py, yessah monitor.py)
6b. 🔴 **Python di bawah PM2: pakai PATH interpreter ABSOLUT, bukan `python3` telanjang.** Kalau `PATH` sesi memuat shim/wrapper (mis. python yang dibundel tool lain), PM2 membaca biner shim itu sebagai skrip dan proses langsung mati dengan log aneh: `SyntaxError: source code cannot contain null bytes` + `ELF` di baris pertama. Gejala turunannya: `pm2 describe` bilang `online` beberapa detik lalu berhenti, log isi null-bytes, `pm2 list` menunjukkan restart berulang.
   ```bash
   pm2 start /root/<folder>/<script>.py --name <nama> --interpreter /usr/bin/python3 --no-autorestart
   ```
   Verifikasi bukan dari status saja: tunggu ~40 detik lalu baca `~/.pm2/logs/<nama>-out.log` — harus ada baris aktivitas aplikasi (mis. `loop ok: ...`), bukan cuma banner PM2.
6c. **Job `cron_restart` terlihat `stopped` di antara ronde itu NORMAL** — proses satu-kali (mis. scanner per jam) selesai lalu berhenti sampai jadwal berikutnya. Jangan diagnosis "mati" dan jangan menambahkan `autorestart: true` (itu mengubahnya jadi daemon yang berputar tanpa jeda). Bukti sehat = baris hasil di lognya, bukan kolom status.
7. **Cron-restart for token refresh** — XREIGN token refresh (15min TTL) uses `autorestart: false` + `cron_restart: '*/10 * * * *'` (every 10min) via standalone Python script — NOT daemon mode
8. **Missing npm dependencies** — Web dashboards (interlink-web, grofty-dash, orbition-dash) need `npm install` in their cwd BEFORE pm2 start. Add `pre_start` hook or manual install step.
9. **Aggressive claim intervals** — gxt-claim was restarting every ~3 seconds (too fast), hit PM2 max_restarts=10 limit. Fix: add reasonable delay (e.g., 5-15 min) inside bot script, not rely on PM2 restart.
10. **Empty config files crash bots** — xreign `accounts.json` was empty (0 bytes) → bot errored "No accounts". Validate JSON files exist & have content before pm2 start.
11. **Invalid JSON in config** — xreign-token-refresh `JSONDecodeError` from empty/invalid accounts.json. Fix: ensure valid JSON structure `[]` or `[{...}]`.
12. **Missing Python packages** — yessah `ModuleNotFoundError: telethon`. Run `pip install -r requirements.txt` or explicit `pip install telethon` in bot dir before pm2 start.
13. **VPS provider firewall blocks dashboard ports** — Server listens on `0.0.0.0:PORT` but external access fails. Fix: open port in provider firewall (AWS SG, DO Firewall, Vultr, Hetzner, etc.), NOT ufw/iptables on server.
14. **Bot script must handle missing deps gracefully** — Don't crash immediately; log clear error "run npm install / pip install" so operator knows exact fix.
15. **VPS NAT port forwarding** — On NAT VPS (e.g., ip.lubu.biz.id), provider panel maps External Port → Internal Port. Server listens on internal port (3001), public accesses external port (23291). Log BOTH URLs in server startup:
    ```js
    app.listen(PORT, '0.0.0.0', () => {
      console.log(`Dashboard running at http://0.0.0.0:${PORT}`);
      console.log(`Dashboard siap diakses dari luar di: http://ip.lubu.biz.id:23291`);
    });
    ```
    Port mapping table (VERIFIED against Lubu.biz panel, 2026-08-15):
    | App | Internal | External | Notes |
    |-----|----------|----------|-------|
    | InterLink-web | 3001 | 23291 | Express dashboard |
    | Orbition-dash | 3003 | 20809 | Express dashboard |
    | Nuxaris-dash | 3004 | 34243 | Express dashboard (moved from 3010) |
    | — (free) | 3005 | 21464 | Unused |
    | — (free) | 3006 | 22307 | Unused |
    | — (free) | 3007 | 34753 | Unused |
    | — (free) | 3008 | 25921 | Unused |
    | — (free) | 3009 | 37119 | Unused |
    | 9router | 20127 | 38943 | Next.js standalone |
    Earlier table entries claiming GXT 3002→38943 / Cashback 3004→34243 / CADE 3005→21464 were WRONG (GXT/Cashback/CADE have no HTTP dashboard; 38943 maps to 20127, and 34243 is now Nuxaris). Always read the live NAT panel before trusting a port table.
16. **Pre-flight validation before pm2 start** — Checklist:
    - [ ] `npm install` in web dashboard dirs
    - [ ] `pip install -r requirements.txt` in Python bot dirs
    - [ ] Config JSON files exist & valid (not empty, valid JSON)
    - [ ] Accounts/data files populated (not empty arrays)
    - [ ] Provider firewall ports opened for all dashboard ports

17. **NAT VPS + hairpin loopback (how to actually verify external access)** — On Lubu.biz-style NAT VPS, `curl http://PUBLIC_IP:PORT` from INSIDE the VPS almost always fails (HTTP 000 / timeout) even when the mapping is correct — that's hairpin/loopback NAT, NOT a real failure. To verify external reachability you must fetch from OUTSIDE the VPS:
    ```bash
    # WORKS as an external probe (Jina reader fetches from outside infra):
    curl -s "https://r.jina.ai/http://<PUBLIC_IP>:<EXTERNAL_PORT>/" | head -c 500
    ```
    Or use `web_extract` / a port-checker service. Do NOT declare the dashboard "still broken" based on an in-VPS curl of the public IP — confirm with an external fetch first.
18. **Reuse a free already-mapped internal port instead of opening a new NAT slot** — When a dashboard's internal port is NOT in the NAT panel, do NOT ask the operator to add a mapping (panel slots are limited — Lubu shows "1 Free / 9 Port"). Instead: (1) read the panel mapping (operator sends a screenshot), (2) find an internal port that IS mapped but nothing listens on it (`ss -tlnp` shows it free; old bots removed), (3) change the dashboard's `const PORT` to that free internal port, `pm2 restart`, and give the operator the existing EXTERNAL port URL. No panel change needed.
19. **Operator prefers plain NAT IP access, NOT cloudflare tunnels** — This operator rejected cloudflare for dashboards: "kan vps gue pake nat makanya apa apa tanya" (his VPS uses NAT; just match the existing NAT mapping like the other bots). Default solution = internal-port remap to an already-mapped slot (see 18). Only reach for the Cloudflare quick tunnel when there is genuinely NO NAT panel and NO inbound ports.

