---
name: troubleshooting-flow
description: 'Use when flow macet: pool premium, handoff, syncing.'
version: 3.1.0
author: Hermes Agent
license: private
category: debugging
tags: [bot, state-machine, scheduler, capital-handoff, debugging, syncing]
triggers: ["flow macet padahal sumber punya saldo", "akun COMPLETE tapi rotasi berhenti", "pool eligible dihitung salah"]
dependencies: [node, pm2]
metadata:
  hermes:
    category: debugging
    tags: [bot, state-machine, scheduler, capital-handoff, debugging, syncing]
    related_skills: [futures-exec-gate, vps-housekeeping-and-resource-audit]
---
# Troubleshooting Flow — Premium Eligible Pool + Syncing Fallback

## When to Use
Troubleshoot stuck flows and capital handoff issues.


**Use when**: Capital handoff not executing despite sources having SOL/CC, or all accounts marked COMPLETE but rotation stalled.

Bukan untuk: bot di luar arsitektur pool premium + capital handoff ini, atau pemilihan ukuran posisi trade (`futures-exec-gate`); ini debugging state mesin, bukan strategi.

## Scope Rules (CRITICAL)

### 1. Eligible Account Pool = Premium AND API Eligible ONLY
- **Business pool** = 5 premium+eligible accounts, NOT 8 registered accounts
- `eligibleForAutoSwap(account)` MUST check:
  ```javascript
  const premium = account.tier === 'premium' || account.tier === 'PREMIUM'
  const apiEligible = account.eligibleForAutoSwap === true
  return premium && apiEligible && account.inactive !== true
  ```
- **Non-premium accounts excluded from ALL computation**: scheduler, rotation, completion evaluation, capital source/receiver, ALL_ACCOUNTS_COMPLETE trigger

### 2. DEADZONE Premium ≠ DONE
- Accounts in `DEADZONE` phase (balance CC ~0.96–0.99, SOL=0, ETH=0) are **NOT done** if:
  - Tier = PREMIUM
  - `eligibleForAutoWrite = true`  
  - Session valid
  - Quests not completed
- These are **receiver candidates** with `NEEDS_CAPITAL` status
- Do NOT treat DEADZONE → DONE/COMPLETE → ALL_ACCOUNTS_COMPLETE

### 3. Syncing State Must Be Earned, Not Faked
- **SYNCING badge only valid if**: `quests.length === 0` (quest state not fetched yet)
- If quests array EXISTS with data → assume ACTIVE/WAITING based on balance
- Dashboard `resolvePhase()` must NOT fallback to SYNCING just because `phase` field is empty
- Source of truth: actual quest data presence, not phase field emptiness

### 4. All_Accounts_Complete Rule
```
ALL_ACCOUNTS_COMPLETE = TRUE only if:
  ALL 5 premium+eligible accounts are either:
    - DONE (both quests completed) OR
    - TERMINAL_HOLD / ACCOUNT_DAY_COMPLETE
  
NOT if:
  - Any premium eligible account = SYNCING/STALE/AUTH_COOLDOWN → WAITING_FOR_FRESH_STATE
  - Non-premium accounts counted toward completion
  - Deadzone accounts assumed complete
```

## Capital Flow Logic

### Sources (DONE or TERMINAL with capital):
1. `phase === PHASE.ACCOUNT_DAY_COMPLETE` OR `PHASE.TERMINAL_HOLD` → TERMINAL source
2. Both quests `progress.current >= 100` → DONE source
3. Check balances: `CC >= 51` or `SOL >= 0.0132` → has transferable capital

### Receivers (First eligible pending):
1. `canReceiveCapital()` checks (in order):
   - NOT source itself → SELF_TRANSFER invalid
   - In rotation order → NOT_IN_ROTATION invalid
   - PREMIUM tier → NOT_PREMIUM invalid
   - Wallet address present → NO_WALLET invalid
   - Quests array NOT empty → SYNCING invalid
   - lastStateRefresh within 10 min → STALE invalid
   - Auth cooldown expired → AUTH_COOLDOWN invalid
   - Not TERMINAL_HOLD/ACCOUNT_DAY_COMPLETE → those phases invalid
   - NOT transferred today → ALREADY_TRANSFERRED_TODAY invalid
   - Has unfinished quests → NEEDS_CAPITAL valid
   
2. **FALLBACK logic**: If ALL candidates = SYNCING but SOURCES exist:
   - Pick first eligible premium from rotation as receiver
   - Reason = `FALLBACK_SYNCING_DEMAND`
   - Send capital anyway (they need it to start quest)

## Verification Checklist

Before concluding "no flow", verify:
- [ ] Scheduler shows correct `accountsEligible` count (must match premium+eligible)
- [ ] `eligibleAccounts` array excludes non-premium
- [ ] `canReceiveCapital()` returns `WAITING_FOR_FRESH_STATE` not `ALL_COMPLETE` if any candidate SYNCING/STALE
- [ ] `aggregateCapitalHandoff()` logs `FALLBACK_SYNCING_DEMAND` when all receivers syncing
- [ ] Dashboard shows phase = ACTIVE for accounts with quests loaded
- [ ] No fake DEADZONE → COMPLETE mapping

## Common Pitfalls

1. **Scheduler counting wrong pool**: Uses 8 registered accounts instead of 5 premium eligible → ready count misleading
2. **Dashboard fake syncing**: Empty phase field treated as SYNCING even with fresh quests data
3. **Deadzone false complete**: Zero-balance premium accounts assumed DONE because they can't swap themselves
4. **All_complete premature**: Triggered before 5 premium accounts actually finished, just because non-premium excluded
5. **Syncing stuck**: First boot scenario where quests never fetched due to auth rate limits

## Related Files

- `/root/nuxaris-bot/swap-bot.js:66-73` — `eligibleForAutoSwap()` filter
- `/root/nuxaris-bot/swap-bot.js:3940-4020` — `aggregateCapitalHandoff()` with FALLBACK
- `/root/nuxaris-bot/swap-bot.js:770-880` — `canReceiveCapital()` validation chain
- `/root/nuxaris-bot/dashboard/dashboard_server.js:35-52` — `resolvePhase()` logic
- `/root/nuxaris-bot/tests/test-capital-handoff.js` — regression tests A-J + STALE

## Session Evidence

Session-specific audit at references/capital-handoff-audit-2026-08-22.md (full transcript, log captures, test results).

## Jebakan

- Pola antrean "at least once": job bisa diproses **dua kali** bila lock kedaluwarsa sebelum diperpanjang (BullMQ `lockDuration` vs `lockRenewTime`). Karena itu transfer/handoff wajib idempoten — kunci per `(hari, akun, arah)`, bukan sekadar cek saldo.
- Job yang dianggap *stalled* dikembalikan ke `waiting` lalu diproses worker lain; kalau melewati batas stall ia masuk `failed`. Gejala "SYNCING selamanya" bisa jadi job mati di `failed`, bukan state yang belum di-fetch — cek daftar failed sebelum mengubah logika fase.
- Lock hilang biasanya karena event loop diblokir pekerjaan CPU-berat (proses sinkron panjang), bukan karena worker mati. Pecah pekerjaan atau naikkan `lockDuration`, jangan menambah retry buta.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber diperiksa

- `https://docs.bullmq.io/bull/important-notes` — semantik lock, `lockDuration`/`lockRenewTime`, job bisa diproses dua kali (dibuka 2026-12-21).
- `https://docs.bullmq.io/guide/workers/stalled-jobs` — job stalled kembali ke `waiting`, lalu `failed` setelah batas stall (dibuka 2026-12-21).
- `https://docs.temporal.io/troubleshooting/execution-failures` — kerangka diagnosis eksekusi macet/timeout (hasil pencarian 2026-12-21).
