## Mature Protocol Audit Strategy

When auditing protocols with multiple prior audits (Aave, Morpho, Compound, etc.):

1. **Pattern matching is insufficient.** These teams have seen all 11 exploit patterns. You need cross-contract reasoning and economic modeling.
2. **Focus on NEW features** not present in prior versions (e.g., Aave V4's intent system, TokenizationSpoke, premium debt).
3. **Preview/execute gap:** View functions (`previewDeposit`) don't call `accrue()`, but state-changing functions (`Hub.add`) do. This creates a timing gap where preview returns >0 but execute returns 0. Check if `require(shares > 0)` blocks the attack.
4. **Virtual offset verification:** ERC4626 vaults with `VIRTUAL_ASSETS`/`VIRTUAL_SHARES` (Aave V4 uses 1e6 each) block inflation attacks. Verify with Z3: `shares = assets * (totalShares + V) / (totalAssets + V)` — can victim get 0 shares?
5. **Interest rate manipulation:** Check if `accrue()` uses the STORED rate (from last update) or the CURRENT rate. If stored → manipulation only affects future interest, not current tx → not exploitable within single tx.
6. **Honest severity:** If all findings are LOW/INFO on a mature protocol, that's a valid result. Don't overclaim. The protocol being well-designed IS the finding.

