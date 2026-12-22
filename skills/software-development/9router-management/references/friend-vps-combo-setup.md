# Friend VPS Combo Setup Recipe

## Trigger
When helping a friend set up 9router combos on their VPS — same public IP, different internal VPS, different providers.

## Golden Rule
**NEVER copy your own provider prefixes blindly.** Every 9router instance has its own set of providers. What works on your VPS (buatprem) may not exist on theirs.

## Step-by-Step

### 1. Verify 9router is running
```bash
curl -s http://127.0.0.1:20127/v1/models
pm2 list | grep 9router
```

### 2. Login + discover what providers exist
```bash
curl -s http://127.0.0.1:20127/api/auth/login \
  -X POST -H "Content-Type: application/json" \
  -d '{"password":"admin123"}' -c /tmp/9r_cookies.txt

# List providers — THIS determines what models are usable
curl -s http://127.0.0.1:20127/api/providers -b /tmp/9r_cookies.txt

# List available models
curl -s http://127.0.0.1:20127/api/models -b /tmp/9r_cookies.txt
```

### 3. Add new provider if needed (e.g., skidaw)
Use the 9router dashboard or API to add an `openai-compatible-chat` provider:
- Base URL: `https://api.skidaw.my.id/v1`
- API Key: the key
- Prefix: `api.skidaw.my.id/v1`

### 4. Build combos from ACTUAL available models
After provider is added, get the real model list:
```bash
curl -s https://api.skidaw.my.id/v1/models \
  -H "Authorization: Bearer <apikey>"
```

Then create combos using those exact model IDs.

### 5. Standard combo template (adapt to available models)
```
brainstorm:   [best-reasoning] → [fallback] (strategy: fallback)
execute:      [best-execution] → [fallback] (strategy: round-robin)
review:       [best-review] → [fallback] (strategy: fallback)
deploy:       [best-execution] → [fallback] (strategy: fallback)
daily:        [balanced] → [fallback] (strategy: round-robin)
combo-master: brainstorm → execute → review → deploy → daily (strategy: round-robin)
```

### 6. Strategy must be set via PATCH (not PUT)
```bash
curl -s http://127.0.0.1:20127/api/settings \
  -X PATCH -H "Content-Type: application/json" \
  -d '{"comboStrategies":{"brainstorm":{"fallbackStrategy":"fallback"},...}}' \
  -b /tmp/9r_cookies.txt
```

### 7. NAT for dual-service (9router + bot dashboard)
When the same VPS runs 9router AND a bot dashboard:
```
External 33829 → Internal 20127 (9router)
External 33830 → Internal 3001  (bot dashboard)
```
- NEVER reuse external ports
- Add separate NAT rule per service
- Verify both from outside before declaring done

### 8. PM2 systemd persistence (mandatory for friend)
```bash
pm2 save
pm2 startup systemd -u root --hp /root
# Run the sudo env command it prints
systemctl daemon-reload
systemctl enable pm2-root
systemctl status pm2-root --no-pager
```

## Verification Checklist
- [ ] `pm2 list` — all processes online
- [ ] `ss -tlnp | grep 20127` — 9router listening
- [ ] `curl -i http://127.0.0.1:20127/v1/models` — 200
- [ ] `curl -i http://ip.lubu.biz.id:33829/v1/models` — 200
- [ ] Bot dashboard internal + external verified
- [ ] `systemctl is-enabled pm2-root` — enabled
- [ ] All 6 combos tested with real chat completions
