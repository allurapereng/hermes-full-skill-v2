## 3. ERC4626 Virtual Shares Verification (CRITICAL)

### Why this matters
ERC4626 vaults vulnerable to first-depositor inflation unless virtual shares used. Many protocols CLAIM virtual shares but deploy with VAS=0.

### Verification technique
```bash
TRANCHE=0x...
SUPPLY=$(cast call $TRANCHE "totalSupply()(uint256)" --rpc-url $RPC 2>&1 | grep -oP '^\d+')
ASSETS=$(cast call $TRANCHE "totalAssets()(uint256)" --rpc-url $RPC 2>&1 | grep -oP '^\d+')
RESULT=$(cast call $TRANCHE "convertToShares(uint256)(uint256)" 1000000 --rpc-url $RPC 2>&1 | grep -oP '^\d+')

echo "On-chain: $RESULT"
echo "VAS=0:    $(python3 -c "print(1000000 * $SUPPLY // $ASSETS)")"
echo "VAS=1e18: $(python3 -c "print(1000000 * ($SUPPLY + 10**18) // ($ASSETS + 10**18))")"
```

### Interpretation
- Matches VAS=0 → **NO virtual shares → VULNERABLE**
- Matches VAS=1e18 → mitigated
- Also check: `convertToShares(1)` — if returns 0, likely no meaningful virtual shares

### Source code patterns
```solidity
// SAFE: shares = assets.mulDivDown(supply + VAS, totalAssets() + VAS);  // VAS > 0
// VULNERABLE: shares = assets.mulDivDown(supply, totalAssets());  // no offset
```

### Arcadia V2 case study
- V1: `require(totalSupply >= 10**decimals)` in donateToTranche → safe
- V2: threshold REMOVED, relies on Tranche VAS parameter
- On-chain: convertToShares matches VAS=0 → **BOTH protections absent**
- Attack: deposit 1 wei → donate X → victim gets 0 shares (rounding) → redeem drains victim

---

