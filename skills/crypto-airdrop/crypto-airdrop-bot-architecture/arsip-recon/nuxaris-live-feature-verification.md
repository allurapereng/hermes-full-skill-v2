# Nuxaris — Live-Feature Verification, All-in-to-All-in Loop, Quest Math (Aug 14, 2026)

Operator demanded PROOF that the "Quote Terkini (Real-time)" dashboard panel actually drives order
placement (not decoration) and that every recording feature on the dashboard works end-to-end.
Also asked how the all-in-to-all-in CC↔SOL loop avoids stuck SOL, and confirmed $1000 weekly = $200/day.

## Proving a dashboard feature is live, not decorative

This operator rejects "yes it's active" claims — they want the trace. Method that worked:

1. **Trace the full code path** from the panel's data source to the execution seam:
   `pollQuotes()` → `latestQuotes` → `selectBestRouteByProfit()` (re-quotes ALL candidates fresh,
   values with `prices.tokenB`/`inputValueUsd`) → `getFreshQuote()` (re-quotes at the execution seam)
   → `executeSwap()`.
2. **Show the config flags that gate it**: `smart.profitSelection`, `smart.freshQuoteBeforeExecute`,
   `smart.maxQuoteDeteriorationBps` (20), `quotePollInterval` (30s). Confirm in the live config file,
   not just defaults.
3. **Run a live demo that shows BOTH outcomes**: a route SELECTED (CC→SOL, net -$0.0177) and another
   REJECTED by the slippage gate (SOL→CC, net -$15.12 < slippageMaxLossUsd -$0.03). A gate that only
   ever passes is suspicious; showing a rejection proves the gate is real and wired in.

Key fact to cite: `getFreshQuote` is invoked in `mainLoop` only when `smart.freshQuoteBeforeExecute`
and it SKIPS the order when the fresh quote deteriorated >20 bps vs the selection-time quote. It
applies to BOTH directions (CC→SOL and SOL→CC) because it wraps whichever quote was chosen.

## All-in-to-all-in loop (no stuck SOL) — design pattern

Goal: CC → SOL → CC round-trips continuously, no SOL parked in the wallet, no CC parked except a gas
reserve. This is the "bener-bener pinter" loop the operator described.

- **Monitor the Solana wallet**: `getSolanaBalance(address)` via `@solana/web3.js` RPC; trigger
  SOL→CC as soon as SOL arrives (don't wait for the next CC-side cycle).
- **Gas reserve**: keep a configurable min CC (e.g. 1) before any all-in swap.
- **Dust handling**: if the SOL remainder is below the SOL→CC minimum (0.0132 SOL), ACCUMULATE across
  legs until it clears the minimum — never swap dust.
- **Pre-swap layering**: before swapping, compute whether X CC returns enough SOL to be swapable back
  (min + fee); skip if it doesn't clear the return leg's minimum.
- **Recovery on restart**: on boot, detect any SOL already in the wallet and process SOL→CC first
  (stranded-asset recovery — the Cantex `recoverStrandedAssets` pattern).
- **Fee reality**: premium account = $0 both legs (waive); standard = 0.1%+0.1% = ~0.2% per round trip
  + slippage → this is a FARMING COST, not profit. Record `solanaFeeUsd` per bridge (SOL→CC pays gas
  from SOL) so the dashboard shows the true per-bridge minus.

## Quest target math (operator-confirmed)

- Weekly "The long haul" = 10 bridge + $1000 volume + 5 active days → **$1000 / 5 = $200/day**, NOT
  the $100/day daily-quest target. Chasing only the daily $100 quest misses the weekly $1000 cap.
- Per-order cap CC→SOL is ~$20.7 → ~**10 CC→SOL swaps/day** to hit $200.
- With modal rotation (3 accounts, one ~300 CC modal transferred via `/wallet/send`), $200–300 CC
  suffices for all 3 accounts because the modal moves between them.

## Verification sweep: know which stores persist (and the field names)

Running a full feature test (quest, profit, fee, ledger) surfaced gotchas that cost a cleanup pass:

- `questProgress()` returns `dayKey, daySwaps, dayVolumeUsd, dailyVolumeTarget, dailyVolumePct,
  dayRouteDone, dailyRoute, weekKey, weekSwaps, weekVolumeUsd, weeklyVolumeTarget, weeklyVolumePct,
  weekActiveDays, weeklyActiveDaysTarget` — NOT `dailyVolumeUsd` / `weeklyBridges` / `activeDays`.
- `feeStore` keys: `totalUsd, totalCc, byType {bridge,trading,withdraw}, byRoute, swapCount,
  feeHistory`. The route breakdown key is `byRoute`, NOT `routes`.
- **Persistence**: `questState` and `profitLedger` are IN-MEMORY only (no file). `fee-store.json`
  (results/) IS persisted. So a verification sweep that calls `recordFee` leaves test data in the
  persisted fee store — reset it afterward; in-memory stores clear on restart.
- Don't delete a nonexistent file expecting it to clear a store (profit-ledger.json doesn't exist);
  the in-memory store clears by process restart.

## PM2 mode note

`ecosystem.config.js` showed `mode cluster` in `pm2 list` even with `instances: 1`. For a stateful
Node bot (in-memory pause/resume + questState), prefer `exec_mode: 'fork'` — cluster with >1 instance
would split in-memory state across workers. With instances:1 it's harmless but fork is the safe default.
