# Cantex-Style Smart Swap Upgrade — Nuxaris swap-bot.js (Aug 14, 2026)

Operator supplied the Cantex weekly-rebate bot ZIP (`CANTEX-WEEKLY-REBATE-ACCOUNTING-v5.1.8-HELD-EQUITY.zip`)
as a **reference example** (not a mandate) for making the Nuxaris swap bot "pinter".
This reference records: (1) what makes the Cantex engine smart, (2) which parts were
ported to `swap-bot.js` (additive only), (3) the exact bugs/valuation traps hit while
porting, and (4) dashboard integration. All work stays in DRY RUN (`swapEnabled:false`,
`autoSwap:false`) until the operator explicitly enables it.

## What the Cantex engine (10,549-line engine-service.js) does that the Nuxaris bot didn't

Read order that worked: `bot-controller.js` (controller/snapshot), `config.json`
(tuning), `engine-service.js` key functions, `risk-manager.js`, `README-SETTLEMENT-RECONCILIATION.md`,
`CHANGELOG-PERBAIKAN.md`. The zip is ~30k lines total — do NOT read linearly; grep for
function names (`runSmartSwapStrategy`, `pickBestDestinationByProfit`, `getRiskConfig`,
`reconcileUnconfirmed`, `recoverStrandedAssets`, `executeScheduledSwap`, `quoteDeteriorationBps`).

| Cantex feature | What it does | Ported to Nuxaris? |
|---|---|---|
| `pickBestDestinationByProfit` | Quote ALL candidate destinations, compute `netProfitUSD = (buyValueUSD - sellValueUSD) - gasValueUSD`, sort by net profit, pick best | ✅ `selectBestRouteByProfit` |
| Fresh quote before execute | Re-quote at execution seam; reject if deterioration > 20bps (`quoteDeteriorationBps`) | ✅ `getFreshQuote` |
| Gas reserve | Keep a min CC reserve; never swap below it | ✅ `gasReserveCheck` |
| Circuit breaker | `maxConsecutiveFailures` (3) → pause account; cooldown, auto-resume | ✅ `breakerRecordFailure/Success/ShouldBlock` |
| Daily target + cooldown | Count swaps from history (survives restart); stop at target; reset at day boundary | ⏳ not ported (operator chose "inti aja") |
| Random delay / pool spacing | Anti-detection jitter between swaps | ⏳ not ported |
| Recovery of stranded assets | Return out-of-list assets to CC | ⏳ not ported |
| Reconciliation gap | Compare quoted vs actual settlement; pause on repeated breach | ⏳ not ported (Nuxaris has no settlement endpoint) |
| Economic-cost limits | Max cost per swap / per account / per day | ⏳ not ported |
| Rebate accounting | Weekly rebate `this_week`→`last_week`, equity, P&L | N/A (Nuxaris has no rebate model) |

Decision rule: only port what maps to a real Nuxaris API capability. Cantex's multi-pool
rebate machinery is platform-specific and would be dead weight.

## Profit-based route selection — implementation + the valuation trap

```js
async function selectBestRouteByProfit(account, direction) {
  const candidates = latestQuotes.filter(q => q.route.startsWith(direction));
  const results = await Promise.all(candidates.map(async (q) => {
    const fresh = await getQuote(q.tokenA, q.tokenB, q.amountIn);
    const prices = fresh.prices || {};                       // ← KEY
    const tokenBPrice = parseFloat(prices.tokenB) || ccPriceUsd; // tokenB price, NOT CC
    const returnedUsd = fresh.amountOut * tokenBPrice;
    const inputUsd = fresh.inputValueUsd || (q.amountIn * ccPriceUsd);
    const gasUsd = (fresh.fees.bridgeFee?.usd) || (fresh.fees.totalFeesUsd) || 0;
    const slippageUsd = returnedUsd - inputUsd;
    const netProfitUsd = slippageUsd - gasUsd;
    ...
  }));
  results.sort((a,b) => b.netProfitUsd - a.netProfitUsd);
  // reject if best.netProfitUsd < slippageMaxLossUsd (-0.03 default)
}
```

**VALUATION TRAP (hit live):** amountOut for CC→SOL is in SOL (0.1268 per 100 CC), so
valuing it with `ccPriceUsd` gives a wildly wrong net profit (looked like -$9.58 loss on a
0.1%-fee route). The quote response carries authoritative `prices.tokenA` / `prices.tokenB`
and `inputValueUsd` / `outputValueUsd` — always prefer those over converting with a single
asset price. After the fix, real values: CC→SOL net -$0.0216 vs CC→ETH net -$0.1677, so the
bot correctly picks CC→SOL and rejects SOL→CC (-$15.09) via the slippage gate.

## Circuit breaker (Cantex risk-manager v5 essentials)

Config in `smart.maxConsecutiveFailures` (3) + `circuitBreakerCooldownSec` (300).
State per username in a module-level `circuitBreakers` object: `{consecutiveFailures,
pausedUntil, lastFailureAt, lastReason}`. `breakerShouldBlock` checks `pausedUntil` and
auto-resets when cooldown expires; `breakerRecordFailure` increments and trips at max;
`breakerRecordSuccess` clears. Wire into mainLoop: check block BEFORE fee gate, record
failure in the catch around executeSwap, record success after a completed swap.

## 429 handling in ensureValidToken

Live testing tripped auth rate limits (429) after several `node -e` test processes each
did a proactive refresh. `ensureValidToken` originally only handled 401; add a 429 branch:
log, `await sleep(5000)`, retry `/api/auth/me` once, throw only if still limited. This makes
the bot resilient to the burst of refreshes that happens when the dashboard + test harness
both call `ensureValidToken` near the token-expiry buffer.

## Dashboard: session status + tier + breaker (the "perbarui status session" ask)

- New `loadRegisteredWithSessions()` in swap-bot.js: `loadRegistered()` returns identity-only
  (by design, tokens stripped in saveRegistered); merge each `config/session-<user>.json`
  into the account so the dashboard can show real token freshness.
- `/api/status` per-account additions: `session {hasToken, lastRefresh, refreshNeeded}`
  (uses `tokenNeedsRefresh(acc, buffer)`), `breaker {paused, pausedUntil,
  consecutiveFailures, lastReason, lastFailureAt}`, `tier` (`premium`|`standard`),
  `balanceCC`, `weekPoints`, `lifetimePoints`.
- Top-level `smart: {config, breakers}` in the status payload.
- HTML badges: `.badge.premium` (gold/purple gradient), `.badge.standard` (gray),
  `🔑 SESSION OK` / `🔄 REFRESH` / `🔑 NO SESSION`, `⛔ BREAKER`; new "Smart Protection"
  card renders the smart config + paused-account count. CSS class `.card-head-icon.smart`.
- Export `tokenNeedsRefresh` from swap-bot.js — the dashboard server needs it for
  `refreshNeeded`; forgetting this export makes the field silently `false` forever.

## Verification sequence that worked

1. `node --check swap-bot.js && node --check dashboard_server.js`
2. Standalone node test MUST call `bot.init()` first (module-global `config`/`latestQuotes`
   are null until init). Without init: `pollQuotes` throws `Cannot read properties of null`.
3. Test profit selection with a real token: init → pollQuotes → selectBestRouteByProfit →
   print net/profit/evaluations.
4. Test circuit breaker: 3x `breakerRecordFailure` → assert `shouldBlock` true → success → reset.
5. Restart dashboard (`process kill` + relaunch via terminal background=true — a plain
   `kill` of the old PID can leave a zombie holding the port; verify with `ss -tlnp | grep 3010`
   and `curl /api/status` before declaring done).
6. Verify HTML serves the new elements: `curl / | grep -o 'Smart Protection\|badge premium\|SESSION OK'`.

## Pitfalls

- Do NOT copy the 10.5k-line Cantex engine wholesale — it's built for a multi-pool API with
  a weekly rebate model. Port the *patterns*, gate by what the target API actually exposes.
- `pollQuotes`/`selectBestRouteByProfit` need `init()` — test scripts that skip it give
  false nulls. Also beware that each fresh `node -e` process re-runs proactive token refresh,
  which can trip 429s if run back-to-back.
- Gas-reserve check only applies to CC-out routes (SOL/ETH balance isn't readable via the
  Nuxaris bridge API); keep the check one-sided or it blocks everything.
- When adding exports for the dashboard, verify each with `typeof bot.<fn>` — a missing
  export degrades silently (e.g. `refreshNeeded` stuck false).
