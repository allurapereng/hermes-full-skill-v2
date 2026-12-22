# Signal Source Adapters (Multi-Source Monitoring)

## Signal Source Adapters (Multi-Source Monitoring)

Bots that trigger on external signals (new token CA, airdrop announcement, claim link) can source from multiple channels. The processing pipeline (filter → buy → monitor) stays the same; only the listener module changes.

### Discord (Gateway websocket) — real-time invite-code / signal sniper
- Install `ws`, connect `wss://gateway.discord.gg/?v=10&encoding=json`, IDENTIFY op 2 with `intents: 33280` (GUILD_MESSAGES + MESSAGE_CONTENT), heartbeat on op 10 Hello, act on op 0 `MESSAGE_CREATE` (filter by `channel_id`), reconnect with backoff on op 7/9/close.
- **User token vs bot token**: Gateway sends the token raw (works both ways), but REST needs `Authorization: Bot <token>` for bots vs bare `<token>` for users. Symptom of getting it wrong: Gateway READY succeeds but history scan returns `401`. Config flag `tokenType: "user"|"bot"` decides the prefix.
- History scan on startup (`GET /channels/{id}/messages?limit=N`) backfills already-dropped codes; dedup before acting (old codes re-fire 400/429 otherwise).
- Keep the sniper in its OWN folder (`/root/discord-sniper/`), separate from the main bot; reach the main bot's script via absolute `cwd` in `spawn` (or copy the register logic in — operator may prefer a merged register module + Telegram OTP relay for hands-free creation).
- Once both the Discord listener and the Telegram bot need the same snipe/register/notif logic, extract a shared `sniper-core.js` so behavior doesn't drift (see reference).
- See `references/discord-gateway-sniper.md` for full working pattern (config shape, ws headers, pitfalls incl. Discord ToS ban risk for user tokens, Telegram OTP-relay bot, dynamic email pool + auto-clean on success, manual-code entry via Telegram, shared-core refactor, smart register-failure loop, full success/failure notif summaries, inline-keyboard UI, `@noble/curves` version-pin pitfall, rebranding rule).

### Telegram (Telethon) — default, well-tested
- `@client.on(events.NewMessage(chats=chat_id))` — real-time, no polling delay
- Extract CA via regex `0x[a-fA-F0-9]{40}` (EVM) from message text
- Dedup per-CA globally (same token called in two rooms = buy once)
- See `references/telethon-session-isolation.md` for multi-process session handling

### X/Twitter — free HTML scraping (no API key needed)
- **Guest token**: `POST https://api.twitter.com/1.1/guest/activate.json` with public bearer token `AAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D...` → returns `{guest_token}`
- **User ID lookup**: GraphQL `UserByScreenName` query with guest token → `rest_id` field
- **Tweets**: HTML scrape `https://twitter.com/<screen_name>` → parse `<meta>` tags with `itemProp="text"` and `itemProp="articleBody"` for tweet text, `content="https://x.com/<sn>/status/<id>"` for tweet IDs
- **CA extraction**: same `0x[a-fA-F0-9]{40}` regex on tweet text
- **Polling interval**: 10–15 seconds (guest token may expire; re-activate on 403/401)
- **Limitation**: GraphQL `UserTweets` query IDs rotate frequently (404 on stale IDs); HTML meta-tag scrape is more stable
- See `references/x-twitter-free-scraping.md` for full working code and response structure

### Adapter Pattern
```
listener_<source>.py  →  extract CA  →  db.record_call()  →  safety.check()  →  trader.buy()  →  engine.monitor_loop()
```
- Listener module is the ONLY file that changes per source
- `trader.py`, `engine.py`, `safety.py`, `dexscreener.py`, `agent.py`, `db.py`, `control_bot.py` all source-agnostic
- Dry-run mode (notify only, no buy) MANDATORY for new sources until detection verified
- A trusted official X account can remove social/LLM screening, but does **not** remove mechanical checks: chain/pair identity, minimum executable liquidity, sell simulation/quote, slippage, nonce handling, and rug/liquidity monitoring.
- Keep a single source-specific `simple/trusted` mode explicit; do not silently bypass checks globally for every source.

### Live-Trading Readiness Gate
Before setting `LIVE_TRADE=1` or starting PM2, verify all of these with real tool output:
1. RPC responds to `eth_chainId` and returns the expected chain ID (4663).
2. Every configured router address has deployed bytecode; verify names/source on the chain explorer and checksum addresses in config.
3. Trader startup succeeds, wallet address is derived, and balance is readable.
4. Swap quote/simulation and sell simulation are tested against a known pair or a controlled fixture; a successful Python import is not enough.
5. The bot starts in monitor/dry-run mode and does not backfill old tweets as fresh signals.
6. Only after the above, enable live trading and keep a hard gas/emergency reserve.

### Capital Allocation and Exit Guardrails
- Never define "buy 80%" as 80% of the current balance on every signal without a reserve; calculate `spendable = balance - gas_reserve - emergency_reserve`, then cap the entry at `spendable * allocation_pct`.
- Enforce a minimum absolute reserve and a maximum per-position allocation; dedup by CA and tweet ID before any transaction.
- For volatile new tokens, use an explicit initial exit policy (example: partial TP, fixed pre-TP stop, then a trailing stop/floor after partial TP). Do not present TP/SL values as guaranteed or let an LLM modify them outside hard clamps.
- Disable live buy when RPC, price data, or sell quote is unavailable; do not turn an external outage into an unprotected market order.

### Workflow and Reporting Discipline
- Present a short action plan before destructive or financial execution when the operator has not explicitly authorized it; once authorized, execute rather than repeatedly re-questioning supplied values.
- Report blockers exactly: `RPC connection refused`, missing router bytecode, failed quote, etc. Never call a build "done" when only imports/compilation passed; verify the actual route/process/transaction path.
- Keep explanations direct and in the operator's requested language; separate verified facts, assumptions, and unresolved blockers.

### External Wallet-App Reconnaissance and Secret Boundary

When the operator asks to research a wallet app or onboarding flow, separate **API reconnaissance** from **account execution**:

1. Inspect the public app and static bundles to map only documented/observable routes, methods, and non-sensitive request fields.
2. Use a single operator-supplied test submission only to confirm validation behavior; do not mass-register, bypass invite gates, evade anti-abuse controls, or automate many accounts without explicit scope and platform authorization.
3. Treat seed phrases, private keys, access tokens, signing keys, and recovery material as secrets. Never scrape, print, transmit, or persist them unless the operator explicitly needs a wallet they own and provides a secure local destination; prefer client-side generation with encrypted local storage and never send a mnemonic to a server.
4. Do not promise a Rocky-style "full wallet export" from a web app until the app's actual wallet architecture is verified. A custodial/provisioned wallet may expose only public identifiers and server-side credentials; a non-custodial wallet may generate keys in browser storage or a wallet extension, and those keys must not be extracted by automation.
5. Before any write or registration action, report the discovered endpoint map, required inputs, verification steps, data-retention plan, and unresolved questions. Wait for explicit execution authorization when the user asked for research first.
6. **Token redaction pitfall**: the execution environment may mask tokens in printed output. Always persist tokens to a local file immediately after receiving them, then only print `[SAVED]` status. Never rely on stdout to carry secrets to the next step.
7. **OTP expiry pitfall**: an OTP can only be used once. If a step after verify-email fails, request a new OTP with `POST /api/auth/resend-verification`; do not re-register or assume the old OTP is still valid.
8. **Language discipline**: when the operator requires Bahasa Indonesia only, keep all explanations in Bahasa Indonesia; no English mixing in messages.
9. **Execute exactly what is ordered — nothing else (HARD RULE).** The operator has explicitly demanded: do NOT touch/modify/inspect files or folders outside the task; do NOT run ad-hoc tests that could wipe data; confirm BEFORE touching any sensitive data file (registered.json, config, sessions). If you caused damage, your job is to repair THAT file — not to "improve" or rearrange other files. Clean up your own throwaway artifacts (test scripts, /tmp copies) and never leave junk folders/files in the project. Keep the project structure tidy; if you must create a temp backup, use a scratch path and remove it or fold it into scripts/ — do not leave a permanent `backups/` dir unless the operator asks for one.
10. **Don't run token/refresh experiments against live data.** Any verification that could persist state must first be tested read-only (print results, write nothing), on ONE account, with the current file backed up to a scratch path — then and only then run it across all accounts. See `references/nuxaris-dashboard-data-safety.md` for the full incident + key-based token recovery.
11. **Fold recovery/refresh logic INTO the bot engine; don't leave standalone scripts.** The operator explicitly asked why a recovery script wasn't merged into `swap-bot.js` — the answer they want is: it should be. One-off migration/utility scripts (recover-tokens.js, migrate-sessions.js) are fine DURING the work, but delete them (and the empty folder) once their function lives in the bot. Never leave redundant `backups/`, `scripts/`, or `/tmp` artifacts that "menuhin folder sampah" (fill the folder with junk).
12. **Session-per-account token architecture is the operator's preferred "canggih" design** for any bot that holds access/refresh tokens: `registered.json` = static identity only (username, email, accountId, mnemonic, privateKey, partyId, canton), `config/session-<user>.json` = dynamic tokens (access, refresh, last_token_refresh, mode 0600). `saveRegistered()` must STRIP tokens before writing so they never leak back into the identity file; `init()` merges session → account in memory; `buildAccountSummaries()` reads online/lastTokenRefresh from the session file.

**Nuxaris reconnaissance (FULLY reverse-engineered Aug 13, 2026):**
- App: `https://app.nuxaris.com/`
- Auth API: `https://auth.nuxarisapiv1.xyz`
- Bridge API: `https://nuxarisapiv1.xyz/api/bridge`
- Wallet type: **NON-CUSTODIAL** — private key generated client-side via `crypto.getRandomValues(32)`, Ed25519, SLIP-0010 path `m/44'/6767'/0'/0'/0'`
- Registration: `{ username, email, invite_code }` → verify OTP → get tokens → generate key → wallet/init → topology-submit → preapproval
- Full 10-step flow, key derivation, vault format, and Rocky vs Nuxaris comparison: see `references/nuxaris-architecture.md`
- Execution lessons from running the real flow twice: see `references/nuxaris-execution-lessons.md` (includes operator's mass-registration username style: `KataLucu+NamaOrangLuar` like `CupangRobin`, no numbers, capital first letter, NOT derived from email/initials; invite codes are single-use — HTTP 400 "Invite code already used" → try next; HTTP 429 after ~10 fast tries → stop and wait for cooldown, not invalid; register one account at a time and wait for OTP between each)
- **Username generation (operator preference, updated Aug 14 2026):** do NOT derive usernames from email (`iqbalhaadi03@gmail.com` → `Iqbalhaadi03` looks bot-like and leaks the email). Generate FULLY random two-word human-name style, no numbers, e.g. `AidenVega`, `LunaPark`, `KaiMercer`. Use two word lists (~100 first + ~100 last names = 10k combos) and dedup against existing accounts + pending before accepting (retry loop, e.g. 20 attempts).
- Full hidden API endpoint map (bridge + auth), swap-bot audit (5 bugs), and best swap mechanics from live quotes: see `references/nuxaris-swap-api-audit.md`
- Cantex-style smart-swap port (profit-based route selection, fresh-quote + deterioration check, gas reserve, circuit breaker, 429 retry in ensureValidToken, dashboard session/tier/breaker badges): see `references/cantex-smart-swap-port.md` — read before touching `swap-bot.js` again. The 5 audit bugs were fixed Aug 14 2026 in this style; do NOT reintroduce hardcoded CC price, fixed direction, or no-balance-check.
- Manual account import + quest tracker: auth-mode detection (`/api/auth/login` 400 `NON_CUSTODIAL` = wallet-key account; 200 = password-custodial; field is `email` not `username`), verified mnemonic→Ed25519 derivation `m/44'/6767'/0'/0'/0'`, REAL quest values +1/+2/+10 (NOT +150/+50/+100), premium-only quest board, server-timezone quest reset (18:00 WITA = 17:00 WIB), anti-detection jitter + random amounts, premium fee waive on direct routes, stale-token `getOrders` lesson, plus verified wallet/send transfer API (`receiverPartyId` + prepare→sign→execute), Solana-destination requirement for CC↔SOL (partyId NOT accepted), and the multi-process saveRegistered race + block-scope `pk` + import-form privateKey pitfalls. **RESOLVED (Aug 14 2026)**: per-account Solana keypairs generated via `@solana/web3.js` (`config/solana-wallets.json`, 0600, privateKey base64, address via `publicKey.toBase58()`), `destinationAddress` for CC→SOL = the account's Solana address, `solanaFeeUsd` recorded in ledger for SOL→CC gas, per-account pause/resume (dashboard buttons + `POST /api/pause-account`, in-memory state, mainLoop skip — no bot restart), and `nuxaris-dash` under PM2 (`pm2 save` + `pm2 startup systemd` survives gateway restart). See `references/nuxaris-manual-import-and-quest.md`.
- **Proving a dashboard panel is live (not decorative)**: when the operator demands proof a feature works end-to-end, trace the code path from the panel's data source to the execution seam, show the config flags that gate it, and run a live demo showing BOTH a pass and a rejection (e.g. profit selection picks CC→SOL but the slippage gate rejects SOL→CC at net -$15 < -$0.03). A gate that only ever passes is suspicious. Full method + all-in-to-all-in CC↔SOL loop design (no stuck SOL: monitor wallet, dust accumulation, restart recovery) + quest math ($1000 weekly = $200/day) + persistence/field-name gotchas in a verification sweep: see `references/nuxaris-live-feature-verification.md`.
- **Per-account quest tracker + transferCC + rotation scheduler (Fase 2, Aug 14 2026)**: quest state refactored from one global object to `questStateByAccount` (recordQuestSwap takes username first, questProgress(username?) returns one-or-all); `transferCC(sender, receiver, amount)` via `/wallet/send/prepare {receiverPartyId,amount}` → sign → `/wallet/send/execute {requestId,signature}` (DRY RUN while swapEnabled=false); rotation scheduler (`config.rotation.order`, `rotationAccounts()` FILTERS OUT manually-paused AND circuit-breaker accounts, `rotationActiveAccount()` = first account under dailyTarget, `rotateToNextAccount()` transfers balance-minus-gasReserve to next). Verified live: paused account is skipped from rotation, resumes back in. Premium badge flipping to STANDARD right after `pm2 restart` = 429 rate-limit on refresh, heals itself — not a bug. Full pattern + dashboard additions: see `references/nuxaris-rotation-scheduler.md`.
- **Rotation is PREMIUM-ONLY (operator rule, Aug 14 2026)**: `rotationAccounts()` filters to accounts where `isPremiumAccount(username)` is true BEFORE the paused/breaker filter — standard accounts never enter the rotation at all (`config.rotation.premiumOnly`, default true). The operator's stated fallback is to pause standard accounts manually from the dashboard, but the bot must NOT rely on that — premium-only is enforced in code. When only one account is premium, the Rotasi Scheduler card correctly shows a single-entry rotation (`['nabillahdestyra']`).
- **Pause must be PERMANENT, not a countdown (operator correction, Aug 14 2026)**: operator rejected the old 3600s timed pause ("itungan detik 3000... mending bener-bener dipause aja sampe gue resume sendiri"). `pauseAccount(username, seconds, reason)` now treats `seconds <= 0` / null as PERMANENT (`pausedUntil: Infinity`, `permanent: true`, survives forever until `resumeAccount`); only `seconds > 0` gives a timed countdown (still used internally by circuit breaker). Dashboard pause button sends `seconds: 0`; badge shows `⏸ PAUSED (PERMANEN)`. `isAccountPaused` short-circuits on `p.permanent`. Default in `/api/pause-account` is now `seconds || 0` → permanent.
- **Live order panels bug (fixed Aug 14 2026)**: `activeOrders` (dashboard "ORDER AKTIF") was NEVER populated — `executeSwap` created orders but only `mainLoop` pushed completed results to `orderHistory`, so the active panel always showed "Tidak ada order aktif". Fix: push an entry to `activeOrders` right after `createOrder` (orderId, route, account, amountIn/Out, status:'submitted'), update its status during the monitoring loop, then on final move it to `orderHistory` and remove from `activeOrders`. Verify BOTH panels populate for both directions (CC→SOL and SOL→CC) — a swap feature that only records history but never shows live orders looks broken.
- **SOL routes use `/order/erc20`, NOT `/order/canton` (CRITICAL discovery, Aug 14 2026)**: `POST /api/bridge/order/canton` returns 400 `"Token SOL.solana is not on a Canton chain — use POST /order/erc20 instead"` for any route touching SOL/ETH. `createOrder()` now auto-routes: a non-Canton token in either leg → `/order/erc20` `{tokenA,tokenB,amount,destinationAddress}` (no userPartyId, NO prepare/sign/execute); pure Canton → `/order/canton` (prepare→sign→execute as before). SOL→CC response carries `walletAddress` (a Solana DEPOSIT address), `direction: "solana_to_canton"`, `isProvided: true`, and quote with `fees.bridgeFee.premiumApplied: true` (premium waive $0 proven live). **The real SOL→CC flow is DEPOSIT-ADDRESS, not Phantom/wallet-approve**: bot creates the order, then sends SOL on-chain from the account's Solana wallet to that deposit address via `sendSolanaSol(username, toAddress, amountSol)`; API detects the deposit → CC lands in the account's Nuxaris wallet. `getSolanaKeypair(username)` rebuilds the keypair from base64 privateKey in solana-wallets.json (verify address matches the stored one). Full flow + code: see `references/nuxaris-solana-erc20-flow.md`.
- **Auto-detect saldo fix (Aug 14 2026)**: `refreshAccountState` also reads the account's Solana wallet balance via RPC (`st.solBalance`); `determineSwapDirection` returns null when BOTH CC and SOL are 0 (mainLoop logs "skip: CC kosong & SOL kosong" instead of blindly attempting SOL→CC); `isSwapWorthwhile` for SOL→CC checks `balSOL >= 0.0132` (API min) instead of assuming "layak". Verified: CC=0/SOL=0 → skip; CC=0/SOL=0.1 → SOL→CC; CC=100/SOL=0.1 → CC→SOL.
- Recon method: browser_console JS bundle deobfuscation — fetch `/static/js/main.*.js`, regex-search for `Ed25519`, `mnemonic`, `privateKeyHex`, `wallet/init`, `topology-submit`, then extract surrounding context to understand key derivation and API call patterns.

### Bot Project Distribution (Share to Another Operator)
When handing off a bot project to a friend/colleague, create a clean shareable package:

1. **Separate folder** with `-share` suffix: `cp -r /root/<bot>/ /root/<bot>-share/`
2. **Remove sensitive files**: `.env`, `*.db`, `venv/`, `logs/`, `*.session`, `*.pyc`, `__pycache__/`
3. **Create `.env.example`**: blank credentials with inline comments explaining where to get each value
4. **Write `README.md`**: mekanisme bot, struktur folder, router addresses, RPC options, setup steps, mode explanation, security notes
5. **Verify no credentials leaked**: grep for known private keys, bot tokens, API hashes before packaging
6. **Package as tar.gz** (`zip` may not be installed on VPS): `tar --exclude='...' -czf <bot>-share.tar.gz <bot>-share/`
7. **Default `LIVE_TRADE=0`** in `.env.example` — recipient must consciously opt in to live trading
8. Each operator uses their own `BOT_TOKEN`, `ADMIN_ID`, `PRIVATE_KEY` — only public values (router addresses, RPC URLs, X targets) are shared

### Monitor-Only Mode (no wallet needed)
When `LIVE_TRADE=0` (or `live_trade` DB setting = "0"), the bot runs without a Trader instance.
- `_trader = None` — no RPC connection, no wallet, no private key needed
- X listener still polls tweets, extracts CA, checks Dexscreener market data
- Safety check (Blockscout/RPC) is SKIPPED (needs `trader.w3`)
- Notif sends CA + mcap + liq + Dexscreener chart link — operator buys manually
- To go live: set `LIVE_TRADE=1` + fill `PRIVATE_KEY` + `SWAP_ROUTER02` in `.env`, restart PM2

### Uniswap Address Fetching (Robinhood Chain 4663)
- `@uniswap/sdk-core` v7+ ESM imports are BROKEN (`ERR_MODULE_NOT_FOUND` for `./addresses`)
- **Workaround**: use CJS `require()` instead of ESM `import()`
  ```javascript
  const m = require('@uniswap/sdk-core');
  const a = m.CHAIN_TO_ADDRESSES_MAP[4663];
  // a.swapRouter02Address → "0xcaf681a66d020601342297493863e78c959e5cb2"
  ```
- V2 router (`v2RouterAddress`) is NOT in the SDK for chain 4663 — found manually via Blockscout search as `UniswapV2Router02Robinhood` at `0x07E9002B1549bE8E5A4f94AD0c9CA586Cf7078a6`
- Blockscout search for "router" returns meme tokens, not contract addresses — search for exact contract name or verify each result's `is_verified` flag
- **Always cross-verify**: SDK address + Blockscout API `is_contract: true, is_verified: true` + correct `name` field

---

