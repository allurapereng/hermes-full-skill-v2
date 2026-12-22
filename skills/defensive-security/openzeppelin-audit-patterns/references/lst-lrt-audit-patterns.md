# LST/LRT Protocol Audit Patterns
# From studying: EtherFi (eETH), Lido (stETH/VaultHub), Kelp (rsETH)
# Complements safe-defi-patterns-morpho-aave.md (lending focus)

## Token Architecture Types

### Share-based rebasing (stETH, eETH)
```
balanceOf(user) = shares[user] * TVL / totalShares
Mint: deposit ETH → compute shares → mint shares
Burn: withdraw → compute shares → burn shares → send ETH
Rate: computed on-chain (TVL / totalShares) — transparent
```
**Audit focus:** oracle rate computation, rebase access control, share rounding

### Plain mintable ERC20 (rsETH / Kelp)
```
balanceOf(user) = exact token balance (no shares)
Mint: deposit asset → oracle rate → mint rsETH amount
Burn: burn rsETH → receive asset (queue or instant)
Rate: SET externally by oracle operator — centralization risk
```
**Audit focus:** mint role access control, rate setter, period caps

### ERC4626 wrapper (weETH, Stata)
```
Wraps a rebasing token into non-rebasing ERC4626 vault
Rate-based conversion (Stata): shares = assets * RAY / liquidityIndex
```
**Audit focus:** virtual shares, conversion rounding, wrapper-rebase interaction

## EtherFi Defense Patterns (6 layers)

### 1. Snapshot + Verify (PriorityWithdrawalQueue)
Every operation: snapshot → execute → verify post-conditions.
```solidity
(uint256 lpEthBefore, uint256 queueEEthSharesBefore,) = _snapshotBalances();
// ... execute ...
_verifyRequestPostConditions(lpEthBefore, queueEEthSharesBefore, amountOfEEth);
```

### 2. nonDecreasingRate modifier
```solidity
modifier nonDecreasingRate() {
    (uint256 P0, uint256 S0) = _snapRate();
    _;
    (uint256 P1, uint256 S1) = _snapRate();
    if (S0 != 0 && S1 != 0 && P1 * S0 < P0 * S1) revert EETHRateDeflation();
}
```

### 3. Rebase cap (hardcoded, not governance-configurable)
```solidity
uint256 public constant MAX_POSITIVE_REBASE_BPS = 25; // ~1 month at 3% APR
```

### 4. Dual reentrancy guard (upgrade-safe)
DeprecatedOZReentrancyGuard (storage slot preserved) + ReentrancyGuardTransient (EIP-1153).

### 5. Escrow segregation
totalValueInLp (staking ETH) vs totalValueOutOfLp (withdrawal ETH).

### 6. Rate limiting on mint/burn
Global bucket per operation type via IEtherFiRateLimiter.

## Lido VaultHub Patterns (newest code, 0.8.25)

### Reserve ratio (overcollateralization)
```
locked = liability + max(reserve, minimalReserve)
reserve = liability * reserveRatioBP / (10000 - reserveRatioBP)
```
Example: 30% reserve → 100 ETH liability requires 142.86 ETH locked.

### Permissionless forceRebalance
ANYONE can fix unhealthy vault. Uses vault's own funds. Requires fresh report.

### Bad debt handling (most flexible studied)
1. socializeBadDebt → transfer to another vault (same operator only)
2. internalizeBadDebt → protocol absorbs (all stETH holders)

### Anti-loop in report application
maxLiabilityShares prevents: fund → mint → burn → apply old report → withdraw.

### Report freshness (2-day window)
No operations on stale data. Hardcoded constant.

## Kelp rsETH On-Chain Evidence

```
Token: plain mintable ERC20 (NOT share-based, NOT ERC4626)
Rate: 1.170254 (externally set, stored on-chain)
Period cap: 5,000 ETH/day (anti-flash-loan)
Mint: access-controlled (reverts "NotLRTManager")
Source: CLOSED (all GitHub repos private)
```
**Red flag:** closed source at $1.5B TVL. Can triage via black-box but can't confirm bugs.

## LST/LRT Audit Checklist

- [ ] Token type: share-based / plain ERC20 / ERC4626?
- [ ] Rate: computed on-chain or set externally?
- [ ] Rebase cap: exists? hardcoded or configurable?
- [ ] Mint access: who can mint? multisig? timelock?
- [ ] Period/rate caps: per-tx, per-block, or per-period?
- [ ] Withdrawal: queue or instant? can large withdrawals drain liquidity?
- [ ] Validator exit: who can trigger? griefing possible?
- [ ] Restaking: does slashing cascade to LST holders?
- [ ] Source: open or closed? (closed = can't confirm bugs)
- [ ] Upgrade: proxy type? timelock on upgrade?
