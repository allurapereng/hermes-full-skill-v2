# InterLink — Token Death Diagnosis & Relogin (verified Aug 14 2026)

Bot: `/root/interlink-bot/bot.py` (multi-account, threading), PM2 `interlink` + `interlink-web` (dashboard port 3001).
API: `https://prod.interlinklabs.ai/api/v1`, headers `version: 5.0.5`, `x-platform: android`, plus `x-unique-id`/`x-device-id` (real Android device IDs), `x-content-hash` (base64 sha256 of body) on POSTs.

## Symptom
Web dashboard shows accounts "mati" (0 balance, tokenValid false) even though PM2 shows `interlink` online for 11 days. User reports "cuman 1 yang jalan, yang lain mati".

## Root cause chain (verified step by step)
1. **All access tokens expired** — decode JWT `exp` from `accounts.json` `access` fields. Both the access AND refresh tokens eventually die.
2. **Refresh token rejected by server**: `POST /auth/token {refreshToken}` → HTTP 400, body `{"message":"INVALID_TOKEN","statusCode":401}`. Once the refresh token is dead the bot can NEVER auto-recover — `get_session()` order is stored token → refresh → face → OTP, and all downstream attempts fail.
3. **The loop that produces the scary logs**: `run_loop` → `ensure_token_valid` → refresh fails → face login fails (no `facePhoto`) → Telegram alert → returns None → `run_loop` keeps retrying. Every retry hits `do_login` → `check_login_id` → 429 throttle → logged as **"Login ID <id> not found"** (a misread — the login ID still exists).

## Diagnosis commands (read-only first)
```bash
# 1. Which accounts exist + their token expiry
python3 -c "
import json, base64, time
def exp(tok):
    try:
        p = tok.split('.')[1]; p += '=' * (-len(p) % 4)
        return json.loads(base64.urlsafe_b64decode(p)).get('exp', 0)
    except: return 0
for a in json.load(open('accounts.json')):
    for k in ('access','refresh'):
        e = exp(a.get(k,''))
        print(a['name'], k, 'exp', e, 'valid' if e > time.time() else 'EXPIRED')
"
# 2. Does the login ID actually exist? (NOT "not found" — 429 throttle reads as non-200)
curl -sk "https://prod.interlinklabs.ai/api/v1/auth/loginId-exist-check/<loginId>" -H "version: 5.0.5" -H "x-platform: android"
#   → {"data":true,...} = exists. A ThrottlerException 429 = rate limited, NOT missing.

# 3. Which login methods does the account have? (GMAIL = can email-OTP, FACE = needs selfie)
#    via bot.check_passcode(cfg) or:
curl -sk -X POST "https://prod.interlinklabs.ai/api/v1/auth/check-passcode?v=2" -H "version: 5.0.5" -H "x-platform: android" -H "Content-Type: application/json" \
  -d '{"loginId":"<id>","passcode":"<passcode>","deviceId":"<deviceId>"}'
#   → data.verificationInfo[].method: ["GMAIL"] / ["FACE"] / ["GMAIL","FACE"]

# 4. Is the refresh token really dead?
python3 - <<'EOF'
import sys, json; sys.path.insert(0, '.')
import bot
for a in json.load(open('accounts.json')):
    cfg = bot.get_full_config(a)
    new = bot.do_refresh(cfg, a.get('refresh',''))
    print(a['name'], 'REFRESH OK' if new else 'REFRESH GAGAL')
EOF
```

## Relogin requirements (per account, NOT one-size-fits-all)
| Method | Requirement | Where it lives |
|--------|-------------|----------------|
| GMAIL OTP | Gmail **App Password** (not the login password) | account `imapPassword` in `accounts.json` or env `IMAP_PASSWORD` |
| FACE | KYC-matching selfie photo | account `facePhoto` path |

- `get_full_config()` pulls `imapPassword` from env `IMAP_PASSWORD` OR account field, `facePhoto` from account field. Both were EMPTY on all 3 accounts → OTP relogin impossible without operator-supplied credentials.
- `send_otp` → `grab_otp` polls `imap.gmail.com` for the 6-digit code, then `verify_otp` → new access/refresh saved straight back into `accounts.json`.

## Fix for the 429-misread bug (APPLIED + VERIFIED Aug 14 2026)
Operator authorized the code change ("fix dlu bugnya lah"). Patch both functions in `bot.py`:

```python
def check_login_id(cfg):
    r = api_get(f"/auth/loginId-exist-check/{cfg['loginId']}", token=None,
                device_id=cfg["deviceId"], params={"deviceId": cfg["deviceId"]})
    d = safe_json(r)
    if r.status_code == 429 or d.get("statusCode") == 429:
        log("warn", f"Rate-limited checking login ID {cfg['loginId']} (429). Retrying...")
        time.sleep(5)
        return None            # "unknown" → caller retries, NOT "not found"
    if d.get("statusCode") == 200:
        return d.get("data", True) is not False   # data:false = genuinely missing
    log("warn", f"Unexpected response checking login ID {cfg['loginId']}: HTTP {r.status_code} {str(d)[:120]}")
    return None
```

And `do_login()` must treat the three states distinctly — `False` = hard fail, `None` = retry once after 15s, truthy = proceed:
```python
id_check = check_login_id(cfg)
if id_check is False:
    log("err", f"Login ID {cfg['loginId']} not found.")
    return None, None
if id_check is None:
    log("warn", f"Could not verify login ID {cfg['loginId']} (rate-limit/network). Retrying in 15s...")
    time.sleep(15)
    if check_login_id(cfg) is False:
        log("err", f"Login ID {cfg['loginId']} not found.")
        return None, None
```
Verify: `python3 -m py_compile bot.py` then restart `pm2 restart interlink`. Proof it worked: PM2 out log no longer prints `Login ID ... not found`; it advances to `✅ Account email: <email>` for every account and the real blocker becomes `❌ imapPassword not set in config.json`. The OLD `check_login_id` returned `statusCode==200` only, so a 429 was logged as "not found" and the bot never reached the OTP stage.

## Manual OTP relay (operator's chosen relogin — no imapPassword needed)
When the operator does NOT supply Gmail App Passwords, the working path is a manual OTP relay. **The agent triggers and verifies OTP using the SAME `deviceId` stored in `accounts.json`** — never let the operator trigger from their phone app, because the OTP binds to the deviceId used to send it, and verifying with a different deviceId fails.

Flow:
1. Agent calls `send_otp(cfg, email)` with the account's stored `deviceId` → OTP lands in the account's Gmail.
2. Operator reads the 6-digit code from email and pastes it in chat.
3. Agent calls `verify_otp(cfg, otp)` (same `deviceId`) → server returns fresh `accessToken` + `refreshToken`.
4. Agent writes both back into `accounts.json` (fields: `access`, `refresh`, `_saved_at`) — all other fields (`loginId`, `passcode`, `email`, `deviceId`, device model/brand) stay untouched.
5. `pm2 restart interlink` → threads pick up the new tokens and resume claiming.

Do ONE account at a time (throttle-safe). GMAIL-method accounts (`verificationInfo` contains `GMAIL`) accept email OTP; FACE-only accounts still need a KYC-matching selfie. There is no cookie — the API is JWT, so only access/refresh tokens are persisted.

## PM2 log gotcha
`bot.py` stdout goes to a PM2 socket (`/proc/<pid>/fd/1 -> socket:[...]`), so `interlink.log` / `pm2-out.log` can be empty or not exist even though the bot is alive. Don't conclude "bot is dead" from missing logs. Instead:
- `pm2 jlist` → read `pm2_env.pm_out_log_path` / `pm2_env.pm_err_log_path` (may be relative/nonexistent)
- `ps -p <pid> -o etime,stat` + `/proc/<pid>/status` `Threads:` (N threads = N accounts looping)
- Read `claim-log.jsonl` — the bot's own structured event log `{ts, level, msg}` is the real source of truth for what it's doing.

## Outcome this session
All 3 accounts' refresh tokens were dead (server INVALID_TOKEN). `check_passcode` confirmed methods: `baihakipratama0` = FACE only (needs selfie), `sagara` + `agustaufik5678` = GMAIL+FACE (can OTP with App Passwords or the manual relay). The 429-misread in `check_login_id()` WAS fixed (operator authorized), verified by PM2 out log advancing past "Login ID not found" to "✅ Account email: ..." for all accounts. Operator then chose the manual OTP relay (no App Passwords) — agent triggers/verifies OTP per account using the stored `deviceId`, operator pastes the 6-digit code, agent writes the fresh access/refresh back into `accounts.json`. FACE-only account still needs a KYC-matching selfie.
