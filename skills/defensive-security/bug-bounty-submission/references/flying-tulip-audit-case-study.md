# Flying Tulip Bounty #248 — Full Audit Case Study (Jul 2026)

## Bounty Overview
- Platform: Sherlock bug bounty (ongoing, not contest)
- Max reward: $1,000,000 USDC (Critical), $100K (High), $5K (Medium)
- Chains in scope: Sonic, Ethereum (NOT BSC/Avalanche/Base despite same-address deployment)
- Protocol: Cash-secured PUT options with yield-generating collateral

## Architecture (7 core contracts)
```
PutManager (proxy 0xbA49...  impl 0x90AE...)  — entry point: invest, divest, withdrawFT
pFT/ftPUT  (proxy 0xa421...  impl 0xc552...)  — ERC721 NFT PUT positions
ftYieldWrapper (0x095d... per asset)           — yield wrapper, manages strategies
Strategy (per asset)                           — yield strategy (Aave OR Spark Savings)
CircuitBreaker (0xCb17...)                     — dual-buffer rate limiter (ERC-7265)
FlyingTulipOracle (0xC8C8...)                  — Aave oracle wrapper + bounds
YieldClaimer (0x8843...)                       — keeper/owner yield operations
pFTMarketplace (proxy 0x3124... impl 0x758e...) — NFT marketplace + Permit2
```

## Source Retrieval Journey (lessons)
1. GitHub: only FT token (370 lines) + Escrow (49 lines) — NOT core contracts
2. Sonic Blockscout API: 404 for ALL endpoints (backend down)
3. Sourcify V1: brownout until 2027-01-08
4. Sourcify V2: metadata only, NO /files endpoint
5. Etherscan V2: needs API key
6. **eth.blockscout.com: WORKS** — all 7+ contracts verified on Ethereum
7. Web Archive: got full contract address list from docs.flyingtulip.com

**Key lesson:** multichain protocols deploy same address on multiple chains. If primary chain explorer is down, try Ethereum Blockscout.

## CRITICAL WORKFLOW LESSON: Don't Declare "No Bugs" Too Early

**The agent initially audited code-level patterns (reentrancy, access control, math, pause logic) and declared "0 HIGH, 0 CRITICAL, skip submit." The user pushed TWICE ("kau ni malas ya", "masih bisa dalam lagi") before the agent checked integration-level risks.**

**The real finding was at the INTEGRATION layer, not the CODE layer:**
- Code was well-written (ReentrancyGuardTransient, SafeERC20, mulDiv, uint96 checks)
- But the protocol's EXTERNAL DEPENDENCIES (Spark Savings vaults) had withdrawal caps
- And the strategies were SWAPPED from Aave to Spark without disclosure
- Neither issue is visible from reading the protocol's own source code alone

**Multi-layer audit depth (mandatory before declaring "no bugs"):**
1. **Code layer:** reentrancy, access control, math, overflow, pause logic
2. **Cross-contract layer:** state consistency between contracts, accounting drift
3. **Integration layer:** external vault liquidity (maxWithdraw vs position), oracle bounds, strategy type verification
4. **Docs-vs-onchain layer:** do deployed addresses match docs? Were strategies swapped?
5. **Economic layer:** bank run scenario, griefing, first-come-first-served liquidity races
6. **Cross-chain layer:** same-address deployments, OFT message integrity, domain separators

**Only after ALL 6 layers show clean can you say "no bugs found."**

## FINDING: Spark Savings Vault Withdrawal Caps Lock 35-48% of PUT Collateral

### Severity: MEDIUM-HIGH

### Root Cause
1. USDC and wETH strategies were CHANGED from AaveStrategy to Spark Savings ERC4626 vaults
   - Docs say: AaveStrategy at 0x0987... (USDC), 0x2e43... (wETH)
   - On-chain: Spark strategy at 0xCFb9... (USDC), 0x3f53... (wETH)
   - NOT disclosed in docs, NOT in KNOWN_ISSUES.md

2. Spark Savings vaults deploy most assets to MakerDAO DSR:
   - spUSDC: totalAssets=$268M, liquid USDC=$10M (3.7% liquid)
   - maxWithdraw(strategy) = liquid balance = $10M
   - Strategy's full position = $15.4M → **$5.4M (35%) LOCKED**

3. wETH (spETH): 4,792 ETH position, maxWithdraw = 2,500 ETH → **2,291 ETH (48%) LOCKED**

### On-Chain Proof (8/8 fork tests PASS)
```
test_proof1_strategies_changed()     — Strategies differ from docs
test_proof2_usdc_cap()               — USDC maxWithdraw < full position
test_proof3_weth_cap()               — wETH maxWithdraw < full position
test_proof4_usdc_bank_run()          — collateralSupply > availableToWithdraw
test_proof5_weth_bank_run()          — collateralSupply > availableToWithdraw
test_proof6_canWithdraw_false()      — canWithdraw(full collateral) = false
test_proof7_aave_liquid()            — Aave strategies fully liquid (contrast)
test_proof8_dsr_root_cause()         — maxWithdraw == liquid balance (DSR holds rest)
```

### Impact
- Bank run: 35-48% of USDC/wETH PUT holders CANNOT divest → divest() reverts
- Perpetual PUT's core promise ("Exit at par whenever you choose") broken for these tokens
- Griefing: early divesters drain vault liquidity, later users stuck
- No guaranteed timeline for DSR to release funds

### Why NOT a Duplicate of AAVE-01
| | AAVE-01 (known) | This finding |
|---|---|---|
| Strategy | AaveStrategy | Spark Savings ERC4626 |
| Root cause | Aave pool might lack reserves | Spark deploys to DSR, explicit maxWithdraw cap |
| Status | Theoretical | ACTUAL — 35-48% locked on-chain NOW |
| Docs | References Aave | Strategies CHANGED to Spark, docs NOT updated |

### Other Findings (lower severity)
- Escrow: owner can drain FT via generic withdraw() — MEDIUM (trusted role)
- divest/withdrawFT missing whenNotPaused — MEDIUM (likely intentional)
- CB fail-open — MEDIUM (likely duplicate of CB-01)
- Oracle no staleness check — LOW (mitigated by bounds)
- 12 stale marketplace listings (burned NFTs) — INFO (harmless, safeTransferFrom reverts)

### Strategy Distribution (on-chain)
| Token | Strategy Type | Collateral | Available | Gap |
|-------|--------------|-----------|-----------|-----|
| USDC | Spark (spUSDC) | $15.4M | $10.0M | **35%** |
| wETH | Spark (spETH) | 4,792 ETH | 2,500 ETH | **48%** |
| USDT | Spark (spUSDT) | $17.2M | $17.2M | 0% ✅ |
| USDS | Aave | $2.38B | $2.38B | 0% ✅ |
| USDTb | Aave | $109.8M | $109.8M | 0% ✅ |
| USDe | Aave | $70.9B | $70.9B | 0% ✅ |

## Pre-Submission Validation Results

### Full validation gauntlet (user demanded: "validasi semuanya dengan hati hati")
1. **PoC re-run on fresh fork:** 8/8 PASS (confirmed current)
2. **Known issues cross-check:** 12 known issues read, closest = AAVE-01 (30% dup risk)
3. **Docs re-verified:** docs.flyingtulip.com STILL says "Generic Aave V3 deposit strategy" with old addresses
4. **Counter-arguments analyzed:**
   - "Duplicate AAVE-01" → Different strategy type, root cause, ACTUAL vs theoretical
   - "By design / authorized role" → Undisclosed impact, docs mismatch
   - "canDivest mitigates" → Race condition during bank run, first-come-first-served
   - "Temporary" → No guaranteed timeline, PUT promises instant exit
   - "Strategy change authorized" → True, but UNDISCLOSED impact is the bug
5. **Severity honesty:** MEDIUM ($1K-$5K), NOT HIGH (no direct loss, illiquid not lost)
6. **User decision:** "lebih kuat dulu" → pivot to find stronger finding before submitting

### Additional deep-dive results (post-validation)
- `divestUnderlying()` → DOES NOT EXIST in PutManager (no Spark cap bypass path)
- `wrapper.withdrawUnderlying()` → DOES NOT EXIST
- SparkStrategy.withdrawUnderlying bypasses maxWithdraw (transfers shares) BUT no path from PM
- Strategy USDC balance = 0 (execute approve useless)
- PM FT balance = 428M (sufficient for all withdrawFT)
- Marketplace nonce EXISTS (replay protected)
- PM not paused (normal operation)

### Foundry build pitfalls (confirmed)
- Stack too deep: >10 emit log_named_* per function → split into 1-2 emits per test
- Unicode in strings (→, ≈, —) → compile errors, replace with ASCII
- Fork tests scanning 9159 PUTs timeout → use PM.collateralSupply() instead of scanning
- via_ir=true required for OFT + complex contracts

## Report + PoC Files
- Report: `REPORT_SparkWithdrawalCap.md`
- PoC: `test/SparkWithdrawalCapPoC.t.sol` (8 tests, all PASS)
- Run: `ETH_RPC_URL=<rpc> forge test --match-contract SparkWithdrawalCapPoC -vvv`
