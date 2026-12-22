## 8. Fork-Test Verification Pitfalls

When verifying closed-source or rebasing-token behavior with Foundry fork tests:

- **Rebasing tokens break `deal()`**: stETH-like tokens may fail `deal()` because balance is derived from shares/proxy storage. Prefer view-call verification (`getRsETHAmountToMint`, `convertToShares`, etc.) or direct `vm.store()` if you know the slot.
- **Expect rounding, not exact equality**: rate conversions using `mulDiv` may differ by small amounts across input sizes. Use tolerance assertions, not exact `assertEq`.
- **ASCII-only strings**: avoid Unicode arrows in Solidity string literals.
- **No `view` with `emit`**: test functions that emit logs must not be declared `view`.
- **Checksum addresses**: Solidity 0.8+ enforces EIP-55 checksums. Use `cast to-checksum-address`.

**Pattern:** for closed-source protocols, the strongest verification is often:
1. on-chain storage reads (rate, cap, last update, threshold)
2. view-call math checks (rate computation, linearity with tolerance)
3. admin-chain tracing (EOA vs Safe vs timelock)
4. fork-test impact simulation (what would happen if rate were malicious)

This can prove risk/impact, but may still be insufficient for a bounty unless a permissionless exploit path is demonstrated.

---

