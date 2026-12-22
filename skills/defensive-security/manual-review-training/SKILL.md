---
name: manual-review-training
description: "Use when drilling hypothesis-first manual code review."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: defensive-security
---

# Manual Review Training — From Checklist Mindset to Expert Nose

## Pemicu

- Pengguna minta "drill", "train", "level up" manual review, atau latihan pola bug.
- Sedang melakukan manual code review pada target audit dan ingin keluar dari mode checklist.
- Perlu memperluas pattern library atau jawaban kunci latihan (`references/drill-series.md`).

**Bukan untuk:** menjalankan tool otomatis (`smart-contract-audit-tooling`, `solidity-audit-toolchain`); pembuktian formal (`formal-verification-tooling`); menulis laporan bounty (`report-writing`); audit kepatuhan OpenZeppelin (`openzeppelin-audit-patterns`).

## When to Use

- User asks to "drill", "train", "level up" manual review
- Performing manual code review on any audit target
- Reviewing code and need to shift from checklist → hypothesis mode
- Building or extending the pattern library


## THE CORE SHIFT

```
AMATIR (checklist):  "cek reentrancy → safe, cek overflow → safe"
AHLI (hypothesis):   "hmm, strategyBalance naik setelah harvest...
                      tapi harvest KIRIM token ke vault...
                      berarti strategy berkurang...
                      tapi strategyBalance NAIK... DOUBLE COUNT!"
```

**Tools confirm. Brain discovers. Never the other way around.**

## 6-PHASE 0-DAY HUNT FRAMEWORK

### Phase 1: MAP THE MONEY (10 min)
Don't read code yet. Answer:
1. Where does money ENTER? (deposit, mint, stake, supply, bridge)
2. Where does money EXIT? (withdraw, burn, unstake, borrow, claim)
3. Where does money MOVE internally? (transfers, strategy calls, swaps)
4. Who controls each exit? (permissionless? admin? timelock?)
5. What's the TRUST MODEL? (what must be true for solvency?)

Draw a diagram. Boxes = contracts. Arrows = money flow. Label with function names.

### Phase 2: FIND THE LIES (15 min)
Every protocol has INVARIANTS. Find them, then BREAK them.

Key invariants to check:
- `totalX == sum of all individual X` (accounting consistency)
- `poolBalance >= totalUserClaims` (solvency)
- `collateralValue >= debtValue * minRatio` (backing)
- `shares * sharePrice == userAssets` (fair pricing)

For each: "Is there ANY tx sequence that breaks this?"

**The #1 real bug pattern: totalX updated differently from individual X.**
Example: `totalDebt -= repayAmount - fee` but `debt[user] -= repayAmount` → drift → insolvency.

### Phase 3: FOLLOW THE STALE STATE (15 min)
The #1 source of real bugs: **state that should update but doesn't.**

For every state variable:
- When SHOULD this update?
- When DOES this update?
- Is there a path where it SHOULD but DOESN'T?

Common stale state:
- Interest index not updated before operation
- Reward accumulator not checkpointed
- Balance cached but underlying changed
- Oracle price stale (no freshness check)
- Epoch not settled before new deposit

### Phase 4: BREAK THE COMPOSITION (10 min)
Each contract safe alone ≠ safe together.

Ask: "Can I call A → B → changes state A assumes constant?"

Common cross-contract bugs:
- Callback changes exchange rate mid-operation
- Reentrancy across contracts (A→B→A)
- Oracle manipulated between check and execution
- Flash loan changes supply between read and write
- Two contracts share a token, one's action affects other's accounting

### Phase 5: THINK LIKE THE ATTACKER (10 min)
Switch from defender ("is this safe?") to attacker ("how do I profit?").

1. Can I get something for NOTHING? (mint without deposit)
2. Can I get something TWICE? (double claim, double withdraw)
3. Can I make SOMEONE ELSE lose so I gain? (dilute stakers, inflate price)
4. Can I do it in a FLASH LOAN? (1-block capital → outsized impact)
5. Can I do it REPEATEDLY? (one-time = MEDIUM, repeatable = CRITICAL)
6. What's my PROFIT after gas? (profit < gas = not exploitable)

### Phase 6: WRITE THE PoC (10 min)
For each finding:
1. Numbered list of transactions
2. State before/after each step
3. Calculate profit
4. ROOT CAUSE in one sentence
5. FIX in one line of code

**If you can't write the PoC, it's not a finding.**

## DRILL PROGRESSION

```
Level 1: Single contract, 1 bug, obvious pattern        (5 min)
Level 2: Single contract, multi-actor, economic          (10 min)
Level 3: Two contracts, cross-contract state             (15 min)
Level 4: Multi-contract, multi-tx, timing                (20 min)
Level 5: Full protocol, governance + economic + cross    (30 min)
Level 6: Real audit code (C4/Sherlock accepted bugs)     (30 min)
Level 7: 0-day hunt on live protocol                     (60 min)
```

Full drill series with answer keys: see `references/drill-series.md`

## TOP 10 BUG PATTERNS (pattern library seed)

```
1. Accounting drift     — totalX != sum(individual X) after fee/interest split
2. Stale state          — variable not updated before use
3. Missing access ctrl  — function callable by anyone (check unused role vars!)
4. Rounding extraction  — dust accumulates → extractable
5. Oracle manipulation  — single source, no TWAP, no bounds, no freshness
6. Flash loan amplify   — 1-block capital → outsized governance/economic impact
7. Cross-contract rentr — A→B→A via callback/hook
8. Governance capture   — voting power without economic commitment
9. Epoch/timing         — boundary conditions, multi-epoch skip
10. Donation/inflation  — balanceOf-based accounting, first-depositor attack
```

## PITFALLS

```
❌ Checklist mindset: "cek reentrancy → safe" without tracing money
❌ False alarm fixation: spending 10 min on MasterChef pattern that's correct
   → Know proven patterns. Focus on what's DIFFERENT from the pattern.
❌ "This might be exploitable" without PoC → not a finding
❌ Ignoring "admin-only" functions → admin can be compromised
❌ Ignoring unused variables → `liquidator` set but never checked = missing access control
❌ Not calculating profit → "it's possible" ≠ "it's profitable"
❌ Skipping prior audit reports → they reveal what was found AND what was missed
```

## DAILY PRACTICE ROUTINE

```
Morning (30 min): Read 1 ACCEPTED bug report. Reconstruct attack in head.
Afternoon (60 min): Hunt 1 contract from live bounty. Apply 6-phase framework.
Evening (30 min): Verify manual findings vs tools. Update pattern library.
Weekly: Submit 1 report minimum. Track acceptance rate.
```

## Alur kerja

1. **Map the money**: deposit/withdraw/mint/burn/claim, siapa yang kontrol tiap pintu keluar, model kepercayaan.
2. **Find the lies**: tulis invariant (`totalX == sum`, solvensi, backing, harga share), cari urutan tx yang mematahkannya.
3. **Follow stale state**: untuk tiap variabel, kapan SEHARUSNYA update vs kapan benar-benar update.
4. **Break composition**: panggil A -> B -> A, callback, oracle di antara cek dan eksekusi.
5. **Think like attacker**: gratis? dua kali? rugikan orang lain? flash loan? berulang? profit > gas.
6. **Tulis PoC**: daftar tx bernomor, state sebelum/sesudah, profit, root cause 1 kalimat, fix 1 baris.
7. Cocokkan temuan dengan tool (slither/halmos) dan laporan audit sebelumnya; perbarui pattern library.

## Perintah nyata

```bash
grep -nE 'function (deposit|withdraw|mint|burn|claim|harvest|borrow|repay|swap)' -r src/ | head -40
grep -nE 'total[A-Z]|balanceOf\(|\.balance|sharePrice|exchangeRate' -r src/ | head -60
forge test --match-test testExploit -vvvv
forge test --match-contract ExploitTest --gas-report
slither . --filter-paths node_modules
halmos --contract ExploitTest --function checkInvariant
```

## Jebakan

Daftar lengkap ada di bagian PITFALLS di atas; yang paling sering kena:

- Mode checklist ("reentrancy aman, overflow aman") tanpa menelusuri uang.
- Terpaku pada pola yang sudah benar (MasterChef); fokus pada yang BERBEDA dari pola.
- "Mungkin exploitable" tanpa PoC bukan temuan.
- Mengabaikan fungsi admin-only: admin bisa dikompromikan/di-phish.
- Variabel tak terpakai (`liquidator` di-set tapi tak dicek) = access control hilang.
- Tidak menghitung profit: mungkin != menguntungkan setelah gas.
- Melewati laporan audit sebelumnya: menunjukkan yang ditemukan DAN yang terlewat.
- Satu kali exploitable = MEDIUM; bisa diulang = CRITICAL.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://swcregistry.io/ — katalog kelas kelemahan smart contract (SWC)
- https://github.com/a16z/halmos — symbolic testing untuk membuktikan invariant
- https://github.com/crytic/slither — static analyzer sebagai pembanding manual review
- https://solodit.cyfrin.io/ — arsip temuan audit publik untuk latihan
