# Capital Handoff Audit — 2026-08-22

**Date**: 2026-08-22  
**Problem**: Capital handoff stalled despite sources having capital, all accounts marked COMPLETE but rotation stuck

## Root Causes Identified

### 1. Eligible Pool Mismatch (8 vs 5 accounts)
**Symptom**: Scheduler shows `accountsTotal=8`, `accountsReady=8` instead of matching premium eligible pool

**Root Cause**: `eligibleForAutoSwap()` only checked `tier === 'premium'`, ignored API field `eligibleForAutoSwap: true`

**Fix**: Patched to require BOTH conditions:
```javascript
const premium = account.tier === 'premium' || account.tier === 'PREMIUM'
const apiEligible = account.eligibleForAutoSwap === true
return premium && apiEligible && account.inactive !== true
```

**Accounts Excluded**: 3 non-premium registered accounts removed from business pool

---

### 2. Fake SYNCING State on Dashboard
**Symptom**: Nabila & Baihaki show "SYNCING..." badge despite balance/quests/session already loaded

**Root Cause**: Dashboard `resolvePhase()` fallback logic at line 39-43:
```javascript
if (accountState && Object.keys(accountState).length > 0) return 'SYNCING';
// then later
return 'SYNCING'; // unconditional default
```

Empty phase field treated as SYNCING even with fresh data

**Fix**: SYNCING only if `quests.length === 0`:
```javascript
const quests = accountState?.quests || [];
if (accountState && Object.keys(accountState).length > 0 && quests.length === 0) {
  return 'SYNCING';
}
return 'ACTIVE'; // fallback when quests exist
```

---

### 3. DEADZONE Premium Treated as Complete
**Symptom**: Whale2earn/botol6400/arsyilak848 showed DEADZONE + SOL=0 → assumed DONE/COMPLETE

**Root Cause**: Logic didn't distinguish:
- Phase=DEADZONE + zero-balance ≠ quest complete
- These accounts were PREMIUM+ELIGIBLE but had no capital to START quests

**Result**: `canReceiveCapital()` returned SYNCING reason (quests=[]), thus invalid receiver → ALL_ACCOUNTS_COMPLETE triggered prematurely

**Fix**: Added FALLBACK logic in `aggregateCapitalHandoff()`:
```javascript
const allSyncingOrDeadzone = pending.length === receiverStatuses.length && sources.length > 0;
if (allSyncingOrDeadzone) {
  const fallbackReceiver = rotOrder.find(c => !sources.some(s => s.username === c));
  if (fallbackReceiver) {
    console.log('[CAPITAL_HANDOFF] FALLBACK: ' + sources.length + ' sources → ' + fallbackReceiver + ' (SYNCING/DEADZONE but ELIGIBLE PREMIUM)');
    target = fallbackReceiver;
    targetReason = 'FALLBACK_SYNCING_DEMAND';
  }
}
```

---

## Verification Results

### Code Changes
| File | Lines | Change |
|------|-------|--------|
| swap-bot.js | 66-73 | `eligibleForAutoSwap()` check API field |
| swap-bot.js | 3977-4003 | FALLBACK logic for all-syncing scenario |
| dashboard_server.js | 31 | Deadzone label remove "(SYNCING)" suffix |
| dashboard_server.js | 36-52 | `resolvePhase()` only SYNCING if quests empty |

### Test Suite Results
**test-capital-handoff.js**: **21/21 PASS**

- PASS A: 1 source + 4 SYNCING → WAITING_FOR_FRESH_STATE
- PASS B: 1 source + 3 DONE + 1 SYNCING → NOT ALL_COMPLETE
- PASS C: 1 source + 4 DONE → ALL_COMPLETE
- PASS D: 1 source + 4 STALE → WAITING_FOR_FRESH_STATE
- PASS E: 1 source + 4 AUTH_COOLDOWN → WAITING_FOR_FRESH_STATE
- PASS F: 0 sources → NO_SOURCES
- PASS G-J + STALE: Various edge cases

### Runtime Snapshot (Post-Patch, Pre-Restart)
```
PID: 2809006
SHA: e42c25a27adfdf5e4e1ce48cedfd73658872ad01fe0fd3ea38285fd6124f0be0
Seed: nabillahdestyra (SOL=0.239702)
Queue: nabillahdestyra → whale2earn → botol6400 → arsyilak848 → baihakipratama66

accountsTotal: 5
accountsEligible: 5
accountsReady: 8 ← scheduler counts all 8 registered, still needs fix
```

**Capital Flow Expected**:
1. nabillahdestyra (SOL source) → whale2earn (receiver)
2. baihakipratama66 (CC source) → whale2earn (same receiver)
3. whale2earn refresh → quest active
4. Next cycle finds next unfinished (botol6400)
5. Repeat until all 5 complete → wait reset

---

## Logs Captured

### Before Fix
```
[CAPITAL_HANDOFF] ALL_ACCOUNTS_COMPLETE — 1 sources, no valid receiver
```

### After Fix (Expected Pattern)
```
[CAPITAL_HANDOFF] FALLBACK: 1 sources → whale2earn (SYNCING/DEADZONE but ELIGIBLE PREMIUM)
```

---

## Related Files
- `/root/nuxaris-bot/swap-bot.js:66-73` — `eligibleForAutoSwap()` filter
- `/root/nuxaris-bot/swap-bot.js:3940-4020` — `aggregateCapitalHandoff()` with FALLBACK
- `/root/nuxaris-bot/swap-bot.js:770-880` — `canReceiveCapital()` validation chain
- `/root/nuxaris-bot/dashboard/dashboard_server.js:35-52` — `resolvePhase()` logic
- `/root/nuxaris-bot/tests/test-capital-handoff.js` — regression tests A-J + STALE

---

## Notes
- User explicitly requested NO restart PM2 until briefing confirmed
- Dashboard restart required to apply sync-fix patches
- No live swaps/transfers performed during debugging