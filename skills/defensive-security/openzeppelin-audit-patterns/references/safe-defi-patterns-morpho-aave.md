# Safe DeFi Patterns — Morpho Blue + Aave V3.1

Reference for auditing: deviations from these patterns are findings.
Extracted from Morpho Blue (555 lines) and Aave V3.1 (21K lines) — two of the most audited DeFi protocols.

## 1. Stored Accounting (NEVER balanceOf)

Both Morpho and Aave V3.1 track token flows explicitly:
```solidity
// Morpho: market[id].totalSupplyAssets += assets;
// Aave:   reserve.virtualUnderlyingBalance += liquidityAdded.toUint128();
```

**Audit rule:** If a protocol uses `token.balanceOf(address(this))` for accounting (totalAssets, reserves, liquidity), flag it. Direct token transfer manipulates the value. Basin sync() and Arcadia totalAssets() both used balanceOf() → both vulnerable.

**Exception:** `balanceOf()` is OK for flash loan repayment checks (transfer → callback → transferFrom) and view-only reporting.

## 2. Virtual Shares (ERC4626 Inflation Mitigation)

| Protocol | Virtual Shares | Status |
|----------|---------------|--------|
| OZ default | `_decimalsOffset() = 0` → 1 virtual share | Minimal |
| Morpho | `VIRTUAL_SHARES = 1e6`, `VIRTUAL_ASSETS = 1` | Strong |
| Aave Stata | Rate-based conversion (no shares/assets ratio) | Immune |
| Arcadia V2 | `VAS = 0` (deployed) | **VULNERABLE** |

**Audit rule:** For any ERC4626 vault, check the conversion formula:
- `assets * totalShares / totalAssets` → no protection → flag
- `assets * (totalShares + VAS) / (totalAssets + 1)` → check VAS value on-chain
- `assets * RAY / rate` (rate-based) → immune to donation attacks

## 3. Rate-Based ERC4626 (Aave Stata Token)

```solidity
// Aave Stata: conversion uses global liquidity index, not vault balance
function _convertToShares(uint256 assets, Math.Rounding rounding) returns (uint256) {
    return assets.mulDiv(RAY, _rate(), rounding);  // rate = POOL.getReserveNormalizedIncome()
}
```

The rate is monotonically increasing (only grows via interest). Direct token donation to the vault doesn't affect the rate → inflation attack impossible by design. No virtual shares needed.

## 4. Optimistic Accounting (No ReentrancyGuard)

Morpho pattern: state update → callback → transferFrom.
```solidity
// supply(): update shares → callback → safeTransferFrom
// Re-entry requires paying tokens again → no free profit
```

**Audit rule:** If a protocol has callbacks BEFORE transferFrom but NO reentrancy guard, check: does re-entry require payment? If yes → safe. If no (state change without payment) → vulnerable.

## 5. Per-Market Isolation (Bad Debt Containment)

| Protocol | Bad Debt Handling | Cascade Risk |
|----------|------------------|--------------|
| Morpho | Per-market (totalSupplyAssets -= badDebt) | None |
| Aave V3.1 | Per-reserve deficit + Umbrella backstop | None |
| Arcadia V2 | Tranche cascade (_processDefault) | **Can brick pool** |

**Audit rule:** If bad debt in one market/pool can cascade to others or permanently break accounting, flag as MEDIUM+.

## 6. Rounding Direction (Favor Protocol)

Morpho convention:
- supply: `toSharesDown` (user gets fewer shares)
- withdraw: `toSharesUp` (user burns more shares)
- borrow: `toSharesUp` (borrower owes more)
- repay: `toSharesDown` (borrower gets less credit)

**Audit rule:** If rounding favors the USER (e.g., deposit rounds shares UP), dust extraction attacks may be possible. Check all conversion functions for consistent rounding direction.

## 7. No Donate/Skim Functions

Neither Morpho nor Aave has a `donateToTranche()` or `skim()` function. There is no way to add assets to the pool without receiving shares/debt in return.

**Audit rule:** If a protocol has ANY function that increases totalAssets/realisedLiquidity WITHOUT minting corresponding shares, it's an inflation attack vector. Check: `donateToTranche()`, `skim()`, `sync()` (if balanceOf-based), direct `transfer` to pool + any function that reads `balanceOf()`.

## 8. uint128 Storage Caps

Both Morpho and Aave cap stored values at uint128 with explicit checks:
```solidity
function toUint128(uint256 x) internal pure returns (uint128) {
    require(x <= type(uint128).max, ErrorsLib.MAX_UINT128_EXCEEDED);
    return uint128(x);
}
```

**Audit rule:** If a protocol casts uint256 → uint128 (or smaller) without checking, silent truncation can corrupt accounting.

## 9. Cache-Update-Validate Pattern (Aave)

```
1. cache() — read all storage into memory (1 SLOAD per variable)
2. updateState() — accrue interest, update indexes
3. validate() — check health, caps, active status
4. execute() — modify state
5. updateRates() — recalculate interest rates
```

Minimizes SLOADs, ensures consistent state during operation. If a protocol reads storage multiple times during a single operation (especially after external calls), state may be inconsistent.

## 10. Target Selection Heuristic

```
SKIP (too mature, too audited):
  → Core contracts of Aave, Morpho, Compound, Uniswap
  → < 1000 lines, audited by 4+ firms, live 2+ years

TARGET (higher probability):
  → Extensions/periphery of mature protocols (Stata, GHO, adapters)
  → Protocols deployed < 3 months
  → Recent V1→V2 upgrades (regression risk)
  → Protocols that DON'T follow these patterns (balanceOf accounting, no virtual shares, donate functions)
```
