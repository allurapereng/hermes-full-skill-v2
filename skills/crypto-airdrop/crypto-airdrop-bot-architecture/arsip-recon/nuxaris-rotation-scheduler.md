# Nuxaris Fase 2 — Per-Account Quest + Transfer CC + Rotation Scheduler (Aug 14, 2026)

Follow-on to `nuxaris-manual-import-and-quest.md` (global quest tracker) and
`nuxaris-solana-wallet-and-pm2.md` (Solana wallets + pause/resume). All still DRY RUN
(`swapEnabled:false`, `autoSwap:false`, `rotation.enabled:false`).

## 1. Quest tracker refactor: global → PER ACCOUNT

Problem the operator called out: the quest tracker was ONE global state object, so all
accounts' swap volume/route-done merged into a single number — impossible to see who had
farmed what.

Pattern (durable for any multi-account farming bot):
```
let questStateByAccount = {};                    // username → state
function questStateFor(username) {               // lazy-init per account
  if (!questStateByAccount[username]) questStateByAccount[username] = { dayKey:null, daySwaps:0, dayVolumeUsd:0, dayRouteDone:false, weekKey:null, weekSwaps:0, weekVolumeUsd:0, weekActiveDays:0, weekActiveDates:{}, lastReset:null };
  return questStateByAccount[username];
}
```
- `recordQuestSwap(username, route, volumeUsd, now)` — signature changed to take username FIRST.
- `ensureQuestReset(now, username=null)` — reset one account, or all when username null.
- `questProgress(username=null)` — returns ONE account's object, or `{user: progress}` map for all.
- Caller in executeSwap: `recordQuestSwap(account.username, quote.route, volumeUsd)`.
- Module export getter renamed `questState` → `questStateByAccount`; check ALL references
  (dashboard_server.js `/api/status` + `/api/quest` consumers) after such a rename.
- Dashboard Quest Tracker card renders one row/card per account (name, route done, volume
  harian/mingguan, progress bar, bridge count, active days, swap count). Bar color logic:
  pct>=100 → emerald, >=50 → cyan, else yellow.

Field-name gotcha when verifying (not a bug): `questProgress()` returns
`dayVolumeUsd/daySwaps/dayRouteDone` — NOT `dailyVolumeUsd` (that's the TARGET from config).
A quick test using the wrong names prints `undefined` and looks broken; check the actual keys.

## 2. transferCC — cross-account CC transfer (Fase 2)

`async transferCC(sender, receiver, amount, dryRun = null)`:
```
const shouldDryRun = (dryRun !== null) ? dryRun : !(config && config.swapEnabled);
```
- DRY RUN (default while swapEnabled=false): appends `{type:'transfer_dryrun', from, to,
  amountCC, receiverPartyId, timestamp, note}` to ledger and returns — NO real transfer.
- LIVE: find receiver by username in registered → `receiverPartyId` (required field),
  1) `POST ${BRIDGE_API}/wallet/send/prepare {receiverPartyId, amount}` → requestId + hashB64/hash
  2) `signature = signBase64(sender.privateKey, hashB64)` (same Ed25519 sign as orders)
  3) `POST ${BRIDGE_API}/wallet/send/execute {requestId, signature}`
  Ledger entry `{type:'transfer', from, to, amountCC, receiverPartyId, requestId, status}`.
- Transfer amount on rotation = full balance minus gas reserve (see below), never MAX.

## 3. Rotation scheduler — multi-account quest farming (Fase 2)

Config (swap-config.json) — note `premiumOnly: true` and premium account FIRST + as seed:
```json
"rotation": { "enabled": false, "premiumOnly": true,
  "order": ["nabillahdestyra","Whale2earn","GMagnuscrlsen","sagarazeno20"],
  "dailyTargetUsd": 100, "transferToNext": true, "seedAccount": "nabillahdestyra" }
```
State: `rotationState = { activeAccount, lastRotationAt, rotationCount, transfersToday[] }`.

Three functions (all exported):
- `rotationAccounts()` — order from config, mapped to registered accounts, then:
  1. **PREMIUM-ONLY filter** (operator rule): `premiumOnly = cfg.premiumOnly !== false` (default
     true); `filtered = accounts.filter(a => isPremiumAccount(a.username))` — standard accounts
     are dropped BEFORE pause/breaker checks, so they can NEVER enter the rotation. This is
     enforced in code, NOT by relying on the operator pausing them manually.
  2. Then FILTER OUT: `isAccountPaused(u)` (manual pause) AND `breakerShouldBlock(u)`
     (circuit breaker). This is the mechanism that answers "akun yang dipause gak masuk schedule
     farm kan?" — YES, by construction.
  Result when only one account is premium (nabillahdestyra): `['nabillahdestyra']` — a
  single-account rotation. Verified live via `/api/rotation`.
- `rotationActiveAccount()` — first account (in rotation order) whose quest
  `dayVolumeUsd < dailyTarget`; if all capped, restart cycle at accounts[0]. Returns null if no
  active accounts (all paused/breaker). Never returns a standard account (they're filtered out).
- `rotateToNextAccount()` — active = rotationActiveAccount(); next = (idx+1) % len;
  amount = balance - gasReserveCC (default 1); `transferCC(sender, next, amount)`; records
  transfer into rotationState.transfersToday.

mainLoop integration (after the per-account loop, only when `rotCfg.enabled && config.autoSwap`):
```
const active = rotationActiveAccount();
if (active) {
  const prog = questProgress(active);
  if (prog.dayVolumeUsd >= dailyTarget) await rotateToNextAccount();  // cap → transfer to next
  else log "aktif (giliran), progress $x/$target — lanjut farming"
}
```
`rotationProgress()` returns `{enabled, order, activeAccount, dailyTargetUsd, accounts:[{username,
dayVolumeUsd, dailyTarget, dailyVolumePct, dayRouteDone, weekVolumeUsd, weekActiveDays}],
transfersToday, lastRotationAt, rotationCount}` for the dashboard Rotasi Scheduler card.

## 4. VERIFIED: paused/breaker accounts are skipped from rotation

Live node test (the operator's exact concern):
```
pauseAccount('GMagnuscrlsen', 3600)
rotationAccounts()  → [Whale2earn, sagarazeno20, nabillahdestyra]   // GMagnuscrlsen ABSENT
rotationActiveAccount() → 'sagarazeno20'  // the one still under $100; not Whale2earn (already
                                          // capped), not GMagnuscrlsen (paused)
resumeAccount('GMagnuscrlsen')
rotationAccounts()  → GMagnuscrlsen back in the list
```
Test recipe: seed per-account quest with recordQuestSwap (e.g. Whale2earn 120, GMagnuscrlsen 30,
sagarazeno20 5) so the target logic is deterministic, then assert active account selection.

## 5. Pitfall: premium badge flips to STANDARD right after a restart — NOT a bug

After `pm2 restart`, a burst of token refreshes trips the auth API rate limit (HTTP 429) for some
accounts; `refreshAccountState` fails → `accountStates[user].premium` stays false → dashboard
briefly shows STANDARD for a premium account. `ensureValidToken` retries with 5s backoff and the
periodic state refresh heals it in seconds-to-a-minute. Do NOT "fix" this as a code bug; verify by
re-polling `/api/account-states` after the cooldown. Same root cause as the 429 storm pitfall in
`nuxaris-manual-import-and-quest.md` — prefer querying the running dashboard over spawning many
`node -e` processes.

## 5b. Operator correction: pause must be PERMANENT (not a countdown)

The first version of dashboard pause was `pauseAccount(username, seconds || 3600)` — a 60-minute
timed countdown. The operator rejected it: "itungan detik 3000 kan mending bener-bener dipause aja
sampe gue resume sendiri" (a countdown that auto-unpauses is useless as a manual override — the
account comes back on its own). Implemented durable pattern (in `swap-bot.js`):

```js
let accountPaused = {}; // username → { pausedUntil, permanent, reason }
function pauseAccount(username, seconds, reason) {
  const permanent = !seconds || seconds <= 0;
  accountPaused[username] = {
    pausedUntil: permanent ? Infinity : Date.now() + seconds * 1000,
    permanent, reason: reason || 'manual'
  };
}
function isAccountPaused(username) {
  const p = accountPaused[username];
  if (!p) return false;
  if (p.permanent) return true;               // short-circuit — never expires
  if (Date.now() >= p.pausedUntil) { delete accountPaused[username]; return false; }
  return true;
}
function accountPauseState(username) {
  const p = accountPaused[username];
  if (!p) return { paused: false };
  if (p.permanent) return { paused: true, permanent: true, reason: p.reason };
  const remain = Math.max(0, Math.ceil((p.pausedUntil - Date.now()) / 1000));
  return { paused: true, remainSec: remain, reason: p.reason };
}
```

- Dashboard pause button sends `seconds: 0` → permanent. Badge shows `⏸ PAUSED (PERMANEN)` when
  `permanent` (no countdown text). `/api/pause-account` default became `seconds || 0`.
- Timed pause (`seconds > 0`) is still supported and used by the circuit breaker cooldown — the
  two are distinguished by the `permanent` flag, not by separate state stores.
- Verified live: `pauseAccount('x', 0)` → still paused after 5s; `pauseAccount('y', 2)` → timed;
  `resumeAccount` clears both.
- Design note: this operator treats "pause from the dashboard" as a hard STOP of that account
  until they explicitly resume — never auto-recover. When building pause/resume UI for this
  operator, default to permanent.

## 5c. Bug found: "ORDER AKTIF" panel was never populated

Symptom: dashboard always showed "Tidak ada order aktif" even while the bot was (in principle)
swapping; only "RIWAYAT ORDER" could ever fill. Root cause: `executeSwap` called `createOrder`
but never pushed to `activeOrders` — only `mainLoop` pushed completed results to `orderHistory`,
so the live-orders array stayed empty forever.

Fix (in `executeSwap`):
1. Right after `createOrder` succeeds, push an active entry:
   `{ orderId, route, account, tokenA, tokenB, amountIn, amountOut, status:'submitted', createdAt }`
   into `activeOrders` (cap ~50).
2. During the status-monitoring loop, update that entry's `status` on each poll so the panel is
   real-time.
3. On final status (completed/expired/failed), copy to `orderHistory` (with `feesUsd`,
   `completedAt`), then REMOVE from `activeOrders`.

Lesson: when a dashboard has separate "active" and "history" panels backed by two arrays, check
BOTH arrays have writers — the history side is the obvious one and gets wired, the active side is
easy to forget. Verify both panels populate for both directions (CC→SOL and SOL→CC) before
calling order recording "done".

## 6. Dashboard/API additions for Fase 2

- `/api/status` adds `rotation: bot.rotationProgress()` alongside `quest`.
- `GET /api/quest?username=<u>` — per-account quest (no query = all accounts).
- `GET /api/rotation` — rotation status.
- HTML: Quest Tracker card title → "Quest Tracker (per Akun)"; new Rotasi Scheduler card
  (status AKTIF/NONAKTIF, giliran aktif ▶, target harian, transfer terakhir, total rotasi,
  per-account progress bars).

## 7. Operator workflow reinforcement (this session)

- Operator asked to EXPLAIN the mechanism (Smart Protection detail + rotation flow) BEFORE
  executing; approval came as "gass semuanya opsi 1". Keep the confirm-then-execute rhythm:
  explain structure clearly → offer options via clarify → only then implement.
- Operator explicitly wants proof a feature works ("pastiin gak ada bug lagi kan?") — run live
  node tests for the exact scenario they asked about (pause-skip) and report pass/fail output,
  not just "it's implemented".
- Prepare-to-fund note: tell the operator the deposit target (seedAccount) so the rotation has
  capital; quest math $1000 weekly = $200/day over 5 active days (see
  `nuxaris-live-feature-verification.md`).
