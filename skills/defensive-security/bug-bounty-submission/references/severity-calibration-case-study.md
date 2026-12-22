# Severity Calibration Case Study: Arcadia V2 donateToTranche

## The Overclaim

Initial report claimed **HIGH** severity for `donateToTranche()` inflation attack:
- V1 had threshold check (`totalSupply >= 10^decimals`), V2 removed it
- VAS (virtual shares) deployed as 0 on Base
- Attack: deposit 1 wei → donate 100 WETH → victim gets 0 shares → victim loses deposit

## What Was Missed

The Tranche's `deposit()` function has a **ZeroShares revert check**:
```solidity
// Tranche.sol line 163
if ((shares = previewDepositAndSync(assets)) == 0) revert TrancheErrors.ZeroShares();
```

This means when a victim's shares round to 0, the transaction **REVERTS** — the victim does NOT lose funds. The attack degrades from "steal all funds" to "prevent deposits" (DoS).

## Correct Severity: MEDIUM

The rounding exploitation still works for larger deposits:
- Victim deposits 200 WETH (> donation of 100 WETH)
- Gets 1 share instead of proportional ~1.33 shares
- Attacker redeems 1 share → gets 150 WETH (profit 50 WETH)
- But: requires victim to deposit > donation amount
- And: victim can check `previewDeposit()` and skip if unfavorable

## The Rule

**Before claiming HIGH/CRITICAL on any inflation/donation attack:**
1. Read the deposit function — does it revert on zero shares?
2. If YES → severity drops to MEDIUM (DoS + rounding, not total loss)
3. If NO (silently mints 0 shares) → HIGH/CRITICAL stands
4. Check if there's a slippage check or preview function users can call

## Lesson

The full 7-step framework (specifically Step 3E: Collision/cross-validation) would have caught this by comparing `Tranche.deposit()` protections against `LendingPool.donateToTranche()` bypass. The partial audit read the LendingPool but didn't cross-reference the Tranche's deposit guard.
