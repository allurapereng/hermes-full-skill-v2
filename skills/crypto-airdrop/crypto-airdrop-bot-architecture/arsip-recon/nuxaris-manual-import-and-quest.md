# Nuxaris Manual Account Import + Quest Tracker (Aug 14, 2026)

Operator wanted the swap bot to handle accounts NOT registered through the bot (created
manually in a browser with email + mnemonic, later a password), plus quest-farming
automation. All implemented additively on swap-bot.js (still DRY RUN: swapEnabled/autoSwap false).

## Two auth modes — detection flow

`POST https://auth.nuxarisapiv1.xyz/api/auth/login` with `{email, password}`:
- **200** → account is CUSTODIAL (password was set, e.g. manual web registration) → use returned access/refresh tokens.
- **400** body `{"error":"This account signs in with its wallet key","code":"NON_CUSTODIAL"}` → account is NON-CUSTODIAL (created via bot / wallet key). Password NEVER works; must use challenge → login-key.

NON_CUSTODIAL flow (same as existing `loginKey`):
1. `POST /api/auth/challenge {email}` → `{nonce}`
2. Sign nonce (UTF-8) with Ed25519 private key
3. `POST /api/auth/login-key {email, nonce, signature}` → fresh access/refresh tokens

**Field-name gotcha:** endpoint requires `email` (NOT `username`) — sending `username` returns
`{"error":"email and password are required"}`. Paths `login-password` / `signin` don't exist (404).

## Mnemonic → private key (VERIFIED against stored accounts)

`derivePrivateKeyFromMnemonic` = SLIP-0010 `m/44'/6767'/0'/0'/0'` (hardened), identical to register.js `deriveWallet`:
- seed = `bip39.mnemonicToSeedSync(mnemonic)`
- master = `HMAC-SHA512("ed25519 seed", seed)`
- for idx in [44,6767,0,0,0]: data = `0x00 || node.key || idx+0x80000000 (BE32)`, node = `HMAC-SHA512(chainCode, data)`
- privateKey = node.key hex

Verified: derived key === stored `privateKey` for both existing accounts (Whale2earn, GMagnuscrlsen).
So a browser-created account can be imported with email + mnemonic and login-key works — IF the web
app used the same derivation path. If it used a different path, login fails; check the JS bundle first.

## importManualAccount pattern

```
importManualAccount({email, password, mnemonic, privateKey})
1. Reject duplicate: loadRegistered().find(a => email lowercase match) → throw "udah ada di bot"
2. If password: try /api/auth/login; 200 → custodial tokens; NON_CUSTODIAL → fall through
3. If non-custodial: require mnemonic OR privateKey → derive pk → challenge → login-key
4. GET /api/auth/me for identity (username, accountId, partyId)
5. If partyId still missing, try GET /api/bridge/wallet/balance — response carries partyId/userPartyId
6. Push to registered.json (identity only: username, email, authMode, accountId, partyId,
   canton, tier, source:'manual-import') — store mnemonic/privateKey ONLY if provided
   (enables self-healing login-key later; tokens stay out of registered.json by design)
7. saveSession() → config/session-<user>.json (access/refresh, mode 0600)
```

## Quest data — REAL (premium-account screenshot + API)

Standard (non-premium) account: `GET /api/bridge/rewards/quests` → `{enabled:false, quests:[]}` — the quest board is **PREMIUM-ONLY**.

Premium account quests:
| Quest | Target | Points | Cadence |
|---|---|---|---|
| Bridge CC to SOL | 1x Canton→Solana | +1 | daily, reset 18:00 WITA (17:00 WIB) |
| Bridge $100 of volume | $100 total, any direction/tx | +2 | daily |
| The long haul | 10 bridge + $1000 volume + 5 active days | +10 | weekly, reset Fri 18:00 WITA |

Max 31 pts/week (3/day × 7 + 10). Points = share of CC distributed to members; distribution starts
once quests go live. **Correction:** earlier assumption of +150/+50/+100 per quest was WRONG — real
values are +1/+2/+10. Quest "swap over $100" = accumulated volume, not a single swap.

## Quest reset pattern (server-timezone, NOT local calendar)

Config: `quest.resetHour` (18) + `quest.resetTzOffset` (WITA=480 min, WIB=420).
- Day key: shifted = now + tzOffset; if shifted UTC hour < resetHour → quest day is YESTERDAY, else today.
- Week key: most recent reset-day (Friday) at resetHour in shifted TZ.
State: dayKey/daySwaps/dayVolumeUsd/dayRouteDone + weekKey/weekSwaps/weekVolumeUsd/weekActiveDates
(unique-day set for "active N days"). Reset when key changes; only record on `finalStatus === 'completed'`.

## Anti-detection jitter (ported from Cantex "random delay" — previously ⏳ not ported)

- `randomizedInterval()`: base swapInterval + rand(0..jitterSec). Wire with a self-rescheduling
  `setTimeout(loopOnce, randomizedInterval())` loop — NOT a fixed `setInterval` (fixed cadence = fingerprint).
- `randomSwapAmountUsd()`: rand between amount.minUsd..maxUsd rounded to `decimals` (2) — avoids
  round-number fingerprints ($3.72, not $20.00). Convert to CC: `amount = targetUsd / ccPriceUsd`.

## Premium fee waive

`GET /api/bridge/premium/status` → `{premium, until, priceCc:50, periodDays:30}`. Premium waives the
Nuxaris fee on DIRECT treasury routes (CC↔SOL) entirely (0.1% → $0); exchange routes (ETH) still pay
0.25% + trading + withdraw. In executeSwap, override `effectiveFees` to zero when
`isPremiumAccount(username) && config.premium.waiveFee && quote.isProvided`, and flag `premiumWaived`
in the ledger — otherwise P&L reports "fees paid" that never happened.

## getOrders stale-token lesson

`GET /api/bridge/orders` failing with "Missing or invalid Authorization header" is NOT a header bug —
`httpsGet` already sends `Authorization: Bearer <token>`. It means the token passed was stale/empty.
Always `await ensureValidToken(account)` before getOrders/getWalletHistory, especially in a standalone
`node -e` test (a fresh process hasn't refreshed). Verified: after ensureValidToken, getOrders returns 200.

## Dashboard integration

Added to `/api/status`: `quest` (questProgress()), `profit` (profitLedger tail), `premiumConfig`.
New endpoints: `POST /api/import-account`, `GET /api/quest`, `GET /api/profit`. HTML: Quest Tracker card,
Profit Tracking card, Import Akun Manual form (email/password/mnemonic + result line). Renamed
"Smart Protection (Cantex-style)" → "Smart Protection" per operator (branding lives in user-facing strings only).

## Pitfalls found when the operator actually used the dashboard (Aug 14, 2026)

### 1. `pk is not defined` — JS block-scope leak
`let pk = privateKey;` was declared INSIDE `if (authMode === 'non-custodial') { ... }`, but the
account object later did `if (pk && !mnemonic) account.privateKey = pk;` OUTSIDE the block →
`ReferenceError: pk is not defined`. Fix: `let pk = null;` at function top, assign `pk = privateKey || null`
inside the branch. Symptom in UI: `❌ pk is not defined` on import. Always declare accumulator vars at
function scope when they're consumed after a conditional block.

### 2. saveRegistered() race condition — two processes clobber accounts
Importing an account via a standalone `node -e` process WHILE the dashboard process is running loses
data: each process keeps its own in-memory `registered` array, and whichever calls `saveRegistered()`
last overwrites `registered.json` with its snapshot. The dashboard (started with 3 accounts) silently
erased the 4th account imported by the test process. **Fix: make saveRegistered() merge with disk by email**
(union: in-memory accounts win for same email, disk-only accounts are preserved). This is now the durable
pattern — ANY bot that persists a module-global identity list must merge-on-save, never blind-overwrite.
Also: after importing via `node -e`, RESTART the dashboard so its in-memory state re-reads the disk.

### 3. Dashboard import form: privateKey must be sent as its own field
The frontend had ONE field (`importMnemonic`). Pasting a 64-char hex private key into it sent
`{mnemonic: '<hex>'}` → bot tried `derivePrivateKeyFromMnemonic('<hex>')` → garbage key → login-key
failed with `{"error":"Invalid credentials"}` even though the key was correct. Fix in the frontend:
auto-detect `secret` — `/^[0-9a-fA-F]{64}$/` → send as `privateKey`, else send as `mnemonic`.
Server already accepted both (`{ email, password, mnemonic, privateKey }`).

### 4. Imported accounts showed "BELUM READY" + "Daftar -"
`importManualAccount` stores `createdAt`; dashboard reads `registered_at` / `canton_ready` which import
never sets. Both `/api/status` and `buildAccountSummaries()` needed fallbacks:
`cantonReady: !!acc.canton_ready || !!acc.partyId` and
`registeredAt: acc.registered_at || acc.createdAt || acc.registeredAt || null`.

### 5. Account-card header badges overlapped
Badges (READY/BELUM READY, ONLINE, STANDARD/PREMIUM, breaker, "0 swap", "Daftar …") were all crammed on
one line with the account name → overlapped on narrow cards. Fix (CSS): put the name on its own row, badges
in a dedicated `.acc-badges { display:flex; flex-wrap:wrap; gap:4px }` row below it, `white-space:nowrap`
on `.badge`, and `align-items:flex-start` on the card header. Check layout visually with a screenshot after
rendering, not just the accessibility snapshot.

### 6. Spawning many `node -e` test processes = 429 rate-limit storm
Each standalone `node -e` process calls `init()` → `ensureValidToken()` → token refresh for EVERY account
→ multiple rapid refreshes trip the auth API rate limit (HTTP 429, "Too many requests"). Lesson: don't
verify account state by launching repeated one-off processes. Use the already-running dashboard process
(`/api/status`) or ONE test process that reuses a single `init()`; wait out the cooldown after a burst.

### 7. Wallet/send transfer API (VERIFIED — capital rotation between accounts)
- `POST /api/bridge/wallet/send/prepare` body `{ receiverPartyId, amount }` — **field is `receiverPartyId`,
  NOT `destinationAddress`** (400 `Missing receiverPartyId or amount` if wrong). With balance 0 it returns
  400 `Insufficient balance. Available: 0.000000 CC, requested: 1 CC` — which proves the endpoint works.
- `POST /api/bridge/wallet/send/execute` body `{ requestId, signature }` — same prepare→sign→execute shape
  as orders. Full rotation flow: prepare → sign hash with Ed25519 pk → execute → next account.

### 8. Swap destination: partyId is NOT accepted for Solana — external wallet required (VERIFIED)
The web UI (bundle) creates orders two ways:
- `/order/canton` `{ tokenA, tokenB, amount, userPartyId, destinationAddress }` — direct treasury routes
  (CC↔SOL), requires `canton_party_id` + unlocked wallet, sign `hashB64` from `/order/canton/:id/prepare`.
- `/order/erc20` `{ tokenA, tokenB, amount, destinationAddress }` — exchange routes (ETH).
The web "Receiving wallet address" field for Solana destinations requires a **real Solana address**
(base58 32-44 chars); user confirmed partyId is rejected for the Solana leg and SOL→CC needs a wallet
approve (Phantom/Solflare/WalletConnect `solana:signAndSendTransaction`). So a fully-automated CC↔SOL bot
needs a per-account Solana keypair (or operator-supplied Solana address) + Solana signing — partyId only
works for the internal Canton leg. This remains the open design decision for the swap bot; verify with one
small order before building the full rotation scheduler.
