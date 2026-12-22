# Nuxaris dashboard NAT remap — 2026-08-15

## Problem
`nuxaris-dash` (PM2 id 26) was ONLINE and listening on `0.0.0.0:3010`, bot engine running
(log showed token refresh every ~10 min), but the operator said the web dashboard was
"dead" / couldn't be opened after a Hermes gateway restart.

## Root cause
Port 3010 was NOT in the Lubu.biz NAT panel mapping. There was no socat forward and no
PM2-managed cloudflared (a previous quick tunnel died with the gateway). So the dashboard
was only reachable on localhost — nothing was wrong with the bot itself.

## Diagnosis sequence (what worked)
1. `pm2 list` → nuxaris-dash online, autorestart ON → bot process healthy.
2. `ss -tlnp | grep -E ':3010|:3000|:80 |:443 '` → 3010 listening on 0.0.0.0 ✓
3. `ps aux | grep -iE 'cloudflared|cloudflare'` → cloudflared MATI (the real gap).
4. `ps aux | grep -iE 'nuxaris|3010'` → dashboard_server.js running.
5. `pm2 logs nuxaris-dash --lines 40 --nostream` → only 429 rate-limit retries (handled), no crash.
6. Read `dashboard_server.js` → `const PORT = 3010`; `require('./swap-bot')` → dashboard hosts the bot engine.
7. NAT panel screenshot from operator → internal ports 3001–3009 + 20127 mapped; 3004–3009 free (nothing listening).
8. `ss -tlnp` loop over 3002,3004..3009 → all free.

## Fix (no panel change needed)
Changed `const PORT = 3010` → `const PORT = 3004` in `/root/nuxaris-bot/dashboard_server.js`
(3004 was already mapped external 34243 in the NAT panel), then:
```bash
cd /root/nuxaris-bot && pm2 restart nuxaris-dash --update-env
ss -tlnp | grep ":3004 "          # → LISTEN 0.0.0.0:3004
curl -s http://127.0.0.1:3004/api/status | head -c 300   # → HTTP 200, bot running:true
sed -i 's/3010/3004/g' README.md  # keep docs consistent
```

## Verification (hairpin gotcha)
`curl http://103.190.0.122:34243/` FROM THE VPS returned HTTP 000 in 0.0002s — this is
**hairpin/loopback NAT**, NOT a broken mapping. Verified externally instead:
```bash
curl -s "https://r.jina.ai/http://103.190.0.122:34243/" | head -c 500
# → Title: Nuxaris Swap Bot ... RUNNING ... SESSION OK (external fetch succeeds)
curl -s "https://r.jina.ai/http://103.190.0.122:34243/api/status" | head -c 400
# → {"bot":{"running":true,...}}
```

## Takeaways
- A bot "dashboard can't be opened" is usually NOT the bot — check NAT mapping + tunnel first.
- cloudflared quick tunnel is ephemeral and dies on gateway restart; operator prefers plain NAT IP like the other bots.
- Reuse an already-mapped free internal port instead of consuming the last free NAT slot.
