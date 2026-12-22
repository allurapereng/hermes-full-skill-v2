# Novel Attack Combination Technique

## Novel Attack Combination Technique

**Expert-level skill:** combine 2+ known exploit patterns into a novel attack that hasn't been seen in public exploits. This is what separates pattern-matching (reactive) from predictive auditing.

### Method
1. Identify which patterns apply to the target (from the 11-pattern library)
2. Look for functions that satisfy MULTIPLE pattern conditions simultaneously
3. Write a PoC that chains them in a single transaction
4. Write the DEFENSE PoC showing which single check blocks the combo

### Example: Pattern #7 (balance delta as proof) + #10 (donation without health check)
```solidity
// Target has: trackDeposit() reads balanceOf() delta as "proof"
// Target has: donateToTreasury() removes collateral without health check
// ATTACK:
//   1. Flash loan → send ETH to contract
//   2. trackDeposit() → fake deposit (balance delta)
//   3. Borrow against fake deposit
//   4. donateToTreasury(all collateral) → position underwater
//   5. Self-liquidate via second contract → profit from discount
// DEFENSE: require(healthFactor(msg.sender) >= 100) after donation
```

### The 11 Patterns (from real exploits)
```
#1  Access control bypass         (Crypto DAO $8.2M)
#2  Accounting/rounding errors    (systematic)
#3  State machine violations      (invalid transitions)
#4  Oracle manipulation           (flash loan price)
#5  Reentrancy                    (callback re-entry)
#6  Economic exploits             (inflation, donation)
#7  Balance delta as proof        (Projekt $560K — skim() fake deposit)
#8  Multiset integrity violation  (Lien $542K — unbacked mint)
#9  Oracle protection backfire    (Aave $27.78M — CAPO misconfiguration)
#10 Donation without health check (Euler $197M — donateToReserves)
#11 Concentrated liquidity tick   (KyberSwap $48M — double counting)
```

**80% of real exploits map to patterns #1, #7, #8, #9.** Check these first on every audit.

### Kontrol-Style Proofs (dual-use: Foundry fuzz + formal)
Write proofs as Foundry tests with `test_prove_` prefix. They run as fuzz tests immediately AND are ready for Kontrol formal verification once installed:
```solidity
// Use bound() NOT vm.assume() for multi-param proofs
function test_prove_accountingIntegrity(uint256 d1, uint256 d2, uint256 wd) public {
    d1 = bound(d1, 1, type(uint64).max);
    d2 = bound(d2, 1, type(uint64).max);
    wd = bound(wd, 1, d1); // can't withdraw more than deposited
    // ... multi-user operations ...
    assert(vault.totalShares() == vault.shares(user1) + vault.shares(user2));
}
```

### CRITICAL: `bound()` vs `vm.assume()` in fuzz proofs
`vm.assume()` with tight ranges on 3+ params causes **>65536 rejections** → test fails with "rejected too many inputs". Hit repeatedly in practice (3 of 6 proofs failed this way).

```solidity
// BAD: 4 params × tight ranges → 99%+ rejection rate → FAIL
vm.assume(usdc >= 1e20 && usdc <= 1e24);
vm.assume(asset >= 1e20 && asset <= 1e24);
vm.assume(margin >= 1e18 && margin <= 1e20);
vm.assume(lev >= 1 && lev <= 5);

// GOOD: bound() maps ANY input to valid range → 100% hit rate → PASS
usdc = bound(usdc, 1e20, 1e24);
asset = bound(asset, 1e20, 1e24);
margin = bound(margin, 1e18, 1e20);
lev = bound(lev, 1, 5);
```

**Rule of thumb:** `vm.assume()` OK for 1-2 params with wide ranges. `bound()` for 3+ params or tight ranges. Always prefer `bound()` in Kontrol-style proofs since they need to pass as Foundry fuzz tests first.

