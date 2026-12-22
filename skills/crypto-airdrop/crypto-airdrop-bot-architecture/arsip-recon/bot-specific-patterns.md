# Bot-Specific Patterns

## Bot-Specific Patterns

### Orbition (Web Dashboard Only)
- No Telegram bot - dashboard at port 3003 (NAT internal 3003 -> external 20809)
- accounts.json: flat `tokens` object `{ "akun1": "JWT", "akun2": "JWT" }`
- Auto-relogin: `ensureValidToken(token)` on 401
- Cycle: 4 hours, mining 24h cooldown

### GXT (Daemon + Claim Loop)
- Internal loop in `bot.js`: 5s status check, 1h claim cooldown
- Notify ONLY on successful claim (not every cycle)
- Single PM2 process (`gxt`) - removed `gxt-claim` one-shot that caused restart spam
- PM2 config: `max_restarts: 10`, `min_uptime: '30s'`

### Yessah (Dual Process)
| Process | Script | Role |
|---------|--------|------|
| `yessah` | `monitor.py` | Detect keyword + photo - DM notify |
| `yessah-claim` | `auto_claim.py` | Decode QR - claim Askardex gift (MAX SPEED) |
- Separate session files (see Session Isolation)
- Keywords: giveaway, qris, cc, wallet invite, claim, airdrop, canton, token, reward, hadiah, gratis, free, invite code, deposit, earn, gift, gift card, askardex
- Claim API: `POST https://askardex.com/api/progress-hub/tasks/claim-gift/claim`
  - Payload: `{ partyId, poolId, signature, token }`
  - QR URL format: `https://askardex.com/lucky-gift#g=...&s=...&t=...` (fragment) or `?g=...&s=...&t=...` (query)
  - Regex: `r'g=([^&]+)&s=([^&]+)&t=([^&]+)'` - works for both formats

### InterLink (Threading Model)
- 1 screen, N threads per account (Python `threading`) — `/root/interlink-bot/bot.py`, PM2 `interlink` (multi-account) + `interlink-web` (dashboard port 3001; `server.js` → `get-status.py` reads `config.json`/`token.json`/`accounts.json`)
- Device headers mandatory: `Device-Id`, `Device-Model`, `Device-Brand` (real Android codes). API base `https://prod.interlinklabs.ai/api/v1`, `version: 5.0.5`
- **Token lifecycle (verified Aug 14 2026)**: access + refresh JWT both eventually expire (decode `exp` from JWT payload). `POST /auth/token {refreshToken}` returns `INVALID_TOKEN` 401 once the refresh token expires → bot CANNOT auto-recover → needs a fresh login. This is NORMAL for this bot, NOT a code bug. `ensure_token_valid` → refresh → face → OTP chain all fail once refresh is dead; the fallback only sends a Telegram alert.
- **Login methods are PER-ACCOUNT** — discover via `POST /auth/check-passcode?v=2` → `data.verificationInfo[].method` (`FACE` and/or `GMAIL`). GMAIL accounts CAN receive email OTP (bot polls `imap.gmail.com` with `imapPassword`); FACE-only accounts need a KYC-matching selfie (`facePhoto`). Both `imapPassword`/`facePhoto` come from the account in `accounts.json` or env `IMAP_PASSWORD` — if empty, OTP relogin fails with "imapPassword not set".
- ⚠️ **"Login ID not found" log is a MISREAD of HTTP 429 throttle**: `check_login_id()` originally returned True only when `statusCode == 200`, so any 429 rate-limit was logged as "not found" even though the login ID exists. Verify independently with `GET /auth/loginId-exist-check/<loginId>` (→ `data:true`). Don't chase deleted accounts when it's just throttling. **FIXED in bot.py (Aug 14 2026, operator-authorized)**: 429 → return `None` (retry), 200 + `data:false` → genuinely missing, `do_login` retries once after 15s on `None`. Exact patch + verification: `references/interlink-relogin.md`.
- Recovery tickets: Tier 1 (16 sessions) - 8/16, Tier 2 (24-28) - 32, Tier 3+ (32+) - 64
- **PM2 log gotcha**: `bot.py` stdout goes to a PM2 socket, so `interlink.log`/`pm2-out.log` can be empty or nonexistent. Use `pm2 jlist` for real log paths, inspect `/proc/<pid>/fd/1`, or read `claim-log.jsonl` (the bot's own structured event log: `{ts, level, msg}`) to see what it's actually doing.
- See `references/interlink-relogin.md` for the full token-death diagnosis, the applied 429-misread fix, and the **manual OTP relay** relogin workflow (agent triggers/verifies OTP with the account's stored `deviceId`, operator reads the code from email — no Gmail App Password needed).

### Grofty (Canton Network)
- Key derivation: PBKDF2-SHA512(mnemonic, 'mnemonic', 2048, 64) - slice(0,32) - nacl.sign.keyPair.fromSeed
- Signature format: base64 (88 chars) NOT hex
- Dual cooldown: (1) Fingerprint-based (fixed by TLS/JA3 spoofing), (2) Per-wallet ~15-18 min (genuine)
- UTXO management: consolidate dust, leave fee buffer, never transfer MAX balance

### Robinhood Chain (ID 4663) — Sniper Bot
- **Project**: clockin-sniper at `/root/clockin-sniper/` (adapted from hoodsniper codebase)
- **Signal source**: X/Twitter profile scraping (free, no API key) — see `references/x-twitter-free-scraping.md`
- **Chain**: Robinhood Chain (L2 Arbitrum, chain ID 4663, native ETH)
- **DEX**: Uniswap V3 SwapRouter02 (V2 router exists but is secondary)
- **RPC**: `https://rpc.mainnet.chain.robinhood.com` (official, frequently refuses connections — `Connection refused` on port 443)
  - **Working alternatives** (verified Aug 2026, both return `0x1237` = chain ID 4663):
    - `https://robinhood-rpc.publicnode.com` ✅ (primary recommendation)
    - `https://robinhood.rpc.blxrbdn.com` ✅ (backup)
  - **Discovery method**: scrape `chainlist.org/chain/4663` HTML for RPC URLs — the ethereum-lists chain registry (`eip155-4663.json`) only lists the official (broken) endpoint, but Chainlist HTML surfaces publicnode and blxrbdn
  - Always test before live trading: `curl -X POST <rpc> -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"eth_chainId","params":[],"id":1}'`
- **Router addresses** (VERIFIED via Blockscout, Aug 2026):
  - `SWAP_ROUTER02` (V3): `0xCaf681a66D020601342297493863E78C959E5cb2` — verified, named `SwapRouter02`
  - `V2_ROUTER`: `0x07E9002B1549bE8E5A4f94AD0c9CA586Cf7078a6` — verified, named `UniswapV2Router02Robinhood`
  - SDK `v2RouterAddress` is NOT populated for chain 4663 — fetch manually via Blockscout search
- **Blockscout**: `https://robinhoodchain.blockscout.com/api/v2` — verified, works for address/token/holder lookups
- **Mode**: SIMPLE (trusted source) — no LLM, no caller scoring, no mcap filter
  - Buy % of spendable ETH balance (default 80%, with gas reserve)
  - TP1 +100% (sell 50%), TP2 +200% (sell rest), SL -25%, trailing 20% after TP1
  - Rug monitor: liq drop 40% → emergency exit
  - Honeypot check: sell simulation after buy (built into trader.py)
- **Safety**: `safety_on=0` by default in SIMPLE mode (trusted source), but honeypot check still runs in trader.py
- **Monitor-only mode**: `LIVE_TRADE=0` → `_trader=None`, no RPC/wallet, X listener + Dexscreener + notif only
- **DB**: `clockin_sniper.db` — `sources` table uses `screen_name TEXT` (not Telegram chat_id), new `x_tweets` table for dedup

---

