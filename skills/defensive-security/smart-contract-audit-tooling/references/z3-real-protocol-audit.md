# Z3 Applied to Real Protocol Audit (Aave V4, $2.5M bounty)

Session-verified techniques from auditing Aave V4 (127 files, 23K lines, commit cdacec50).

## Z3 Properties Verified on Aave V4

### SharesMath virtual offset (inflation attack prevention)
```python
VIRTUAL = 10**6
# toSharesDown: assets * (totalShares + VIRTUAL) / (totalAssets + VIRTUAL)
# With virtual offset, even totalAssets=0, totalShares=0:
# shares = assets * VIRTUAL / VIRTUAL = assets (1:1, safe)
# Z3: shares > assets? → unsat → PROVEN inflation blocked
```

### Premium underflow reachability
```python
# calculatePremiumRay: (premiumShares * drawnIndex).toInt256() - premiumOffsetRay
# Underflow if premiumOffsetRay > premiumShares * drawnIndex
# Z3 found: premiumShares=0, premiumOffsetRay=1 → underflow
# REACHABILITY CHECK:
#   In liquidation: restoredPremiumRay capped by .min(premiumDebtRay)
#   Z3 proven: restoredPremiumRay <= premiumDebtRay ALWAYS
#   → underflow state NOT reachable via liquidation
#   In updateUserRiskPremium: newPremiumShares > 0 when riskPremium > 0
#   → calculatePremiumRay = premiumDebtRay (positive, safe)
# VERDICT: UNREACHABLE in practice → INFORMATIONAL
```

### Liquidation bonus bounds
```python
# calculateLiquidationBonus: linear interpolation between minBonus and maxBonus
# Z3 with Int division: "bonus can exceed maxBonus" ← FALSE POSITIVE
# Z3 with mulDivDown (actual implementation): PROVEN bonus <= maxBonus
# LESSON: Always re-check Z3 counterexamples with actual rounding mode
```

### Rounding direction analysis (Hub add/remove/draw/restore)
```python
# draw: toDrawnSharesUp (ceil) → user gets MORE debt shares → protocol-favoring
# restore: toDrawnSharesDown (floor) → user burns FEWER debt shares → USER-favoring
# Gap: ceil(amount*RAY/index) - floor(amount*RAY/index) = 0 or 1 share
# User OWES phantom share (debt), doesn't gain → NOT exploitable → LOW severity
```

### Interest rate manipulation
```python
# usageRatio = drawn / (liquidity + drawn + swept)
# Flash loan: supply → liquidity up → usageRatio down → rate down → borrow cheap
# BUT: Hub.draw accrue() uses STORED rate (from last updateDrawnRate)
# → manipulation affects FUTURE interest only, not current tx
# Cross-tx: interest saved per block < supply opportunity cost
# Z3: profitable? → only with borrow >> supply (impossible due to collateral)
# VERDICT: NOT profitable → INFORMATIONAL
```

### totalAddedAssets underflow
```python
# totalAddedAssets = liquidity + swept + owed.fromRayUp() - realizedFees - unrealizedFees
# Z3: can underflow if fees > liquidity + owed
# Reachability: owed grows faster than fees (fees = % of interest growth)
# Exception: deficit reporting reduces owed → theoretically possible
# Solidity 0.8+ reverts on underflow → DoS on all Hub operations
# VERDICT: Extremely unlikely → MEDIUM at most (DoS, not theft)
```

## SignatureGateway / Intent System Analysis

### EIP712 + NoncesKeyed security properties verified:
- Cross-chain replay: PREVENTED by chainId in domain separator
- Nonce overflow: uint64 wraps after 2^64 txs (584,942 years at 1M tx/sec) → UNREACHABLE
- withdrawWithSig: amount capped by Spoke.withdraw → no amplification
- repayWithSig: amount capped by totalDebt → no over-repayment
- Multicall: explicitly documented as non-atomic → not a bug
- borrowWithSig: Hub → Gateway → User flow → user signed for this

### TokenizationSpoke (ERC4626 wrapper) inflation check:
- Direct donation to Hub: doesn't call add() → totalAssets unchanged → SAFE
- TreasurySpoke.supplySkimmed: calls Hub.add without transfer → onlyOwner → SAFE
- Preview/execute gap: previewDeposit (view, no accrue) vs Hub.add (accrue first)
  → If preview > 0 but post-accrue = 0 → Hub.add require(shares > 0) REVERTS
  → Tokens NOT pulled → attack BLOCKED

## Key Insight: Mature Protocol Audit Results

Aave V4 findings after full pipeline (Semgrep 348 + Z3 15+ proofs + manual 23K lines):
- 0 CRITICAL, 0 HIGH
- 2 LOW (repay rounding dust, totalAddedAssets theoretical underflow)
- 4 INFO (nonce overflow, preview gap, rate manipulation, sweep centralization)

This is a VALID result. The protocol is well-designed. Don't overclaim.
Time better spent on protocols <3 months old with no prior audits.
