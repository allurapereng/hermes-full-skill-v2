# Exhaustive Attack Vector Checklist (38 vectors)

Developed during Morpho bounty audit ($2.5M, 1,559 prior findings, ~12K lines).
Use when auditing mature, heavily-audited protocols where pattern matching returns 0.

## How to Use

For each vector: state the hypothesis, trace the code path, calculate economic viability, assign verdict.
Verdicts: EXPLOITABLE (MEDIUM+) | THEORETICAL (unrealistic precondition) | BY DESIGN | TRUSTED ROLE | MEV | NEGLIGIBLE

## Batch 1: Core Protocol (vectors 1-10)

| # | Vector | What to Check |
|---|--------|---------------|
| 1 | Flash loan + vault exit | Can flash loan fund vault entry → in-kind redemption → profit? |
| 2 | Bundler try/catch manipulation | Silent failure in multi-offer loops — state leak? |
| 3 | Reallocate sandwich | Frontrun allocator reallocation for yield? |
| 4 | Interest rate approximation | Taylor/exp approximation error exploitable? |
| 5 | Referral fee rounding | Dust amounts avoid fee via integer division? |
| 6 | Oracle vault donation | Donate to ERC4626 vault used as oracle → price manipulation? |
| 7 | Force withdraw penalty bypass | Can penalty be avoided via idle assets or timing? |
| 8 | Multi-collateral correlation | Correlated collaterals avoid liquidation? |
| 9 | Consumed/nonce truncation | uint128 cast of uint256 consumed — overflow wrap? |
| 10 | Callback authorization chain | Authorized account drains callback contract positions? |

## Batch 2: IRM + EVM-level (vectors 11-18)

| # | Vector | What to Check |
|---|--------|---------------|
| 11 | IRM rate manipulation (flash loan) | Supply/borrow in same tx to manipulate utilization → rate? |
| 12 | lostAssets share price smoothing | Bad debt smoothing inflates share price for new depositors? |
| 13 | Cross-protocol reentrancy | Callback chains across 3+ protocols — state inconsistency? |
| 14 | EIP-7702 delegation attacks | EOA delegates to malicious code — bypasses auth? |
| 15 | Signature replay across forks | Same chainId fork — EIP-712 signatures replayable? |
| 16 | Transient storage cross-contract | delegatecall leaks transient storage across contracts? |
| 17 | Supply/withdraw try/catch griefing | Make markets revert → vault skips them → suboptimal allocation? |
| 18 | ExpLib wExp precision | 2nd-order Taylor error compounds over time? |

## Batch 3: Exotic (vectors 19-28)

| # | Vector | What to Check |
|---|--------|---------------|
| 19 | SSTORE2/CREATE2 code storage | Can attacker deploy different code at market address? |
| 20 | Cross-market rate arbitrage | Fixed vs variable rate spread — protocol bug or feature? |
| 21 | extSloads arbitrary storage read | Public storage read function leaks sensitive data? |
| 22 | Permissionless updatePosition griefing | Force early slashing/fee accrual on any user? |
| 23 | Post-maturity LIF timing | Wait for max LIF before liquidating — unfair to borrower? |
| 24 | Supply queue ordering griefing | Allocator reorders queue to favor bad market? |
| 25 | forceDeallocate penalty interaction | Penalty double-counted or avoided in multi-step exit? |
| 26 | Tick spacing manipulation | Decrease spacing → front-run existing offers? |
| 27 | Multi-step rounding accumulation | N offers × rounding per take = accumulated drift? |
| 28 | Cross-chain nonce divergence | Same address on multiple chains — nonce desync? |

## Batch 4: Obscure edge cases (vectors 29-38)

| # | Vector | What to Check |
|---|--------|---------------|
| 29 | IRM multi-block manipulation | Persist low utilization across blocks → rateAtTarget drift? |
| 30 | Offer calldata front-running (MEV) | Mempool visibility of signed offers → stolen fills? |
| 31 | ERC4626 inflation attack | Direct transfer or permissionless supply inflates share price? |
| 32 | Management fee on loss | Fee taken on declining assets amplifies loss? |
| 33 | claimContinuousFee underflow | Fee claimer drains withdrawable → lenders stuck? |
| 34 | Bad debt socialization timing | Frontrun liquidation → withdraw before share price drop? |
| 35 | Market creation front-running | Create market before protocol → griefing? |
| 36 | firstTotalAssets transient edge cases | Relative cap bypass via flash loan deposit? |
| 37 | Bundles permit front-running | Consume user's permit nonce → bundle fails? |
| 38 | Zero-unit take callback abuse | Take with 0 units triggers callbacks with side effects? |

## Morpho Results (verified 2026-08)

```
38 vectors analyzed → 0 EXPLOITABLE
  12 by design (documented trade-offs)
   8 trusted role (allocator/curator/feeClaimer)
   6 MEV (external, not protocol bug)
   5 negligible (wei-level rounding, dust)
   4 mathematically bounded (Z3 verified)
   2 gas griefing only ($3 impact)
   1 theoretical (consumed uint128 truncation, needs >10^38 assets)
```

## Key Lessons

1. **Mature protocols document their own risks.** Check NatSpec before declaring a finding — if the behavior is documented AND the actor is trusted, it's by design.
2. **Economic viability kills most vectors.** Calculate gas cost vs profit. If profit < gas, not exploitable.
3. **Permissionless ≠ exploitable.** Permissionless functions that don't move attacker's balance are not attacks.
4. **Transient storage is per-contract.** Cross-contract leaks require delegatecall, which requires trusted adapter.
5. **Flash loan attacks need same-tx profit.** If the position has maturity/lockup, flash loan can't capture the spread.
6. **uint128 truncation is the only real finding** — but requires maxAssets > 3.4×10^38, which exceeds all real token supplies. INFORMATIONAL only.
