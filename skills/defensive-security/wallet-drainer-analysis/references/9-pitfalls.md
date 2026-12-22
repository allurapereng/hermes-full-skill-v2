# 9. Pitfalls

## 9. Pitfalls

1. **Storage mismatch on delegatecall** → silent corruption
2. **EIP-6780 (Cancun) breaks selfdestruct tests** → `selfdestruct` no longer deletes code unless executed in the SAME tx as CREATE/CREATE2. In Foundry tests, `extcodesize(addr) == 0` assertions FAIL for contracts deployed in `setUp()` and killed later. **Fix:** assert ETH transfer (`vm.deal` + balance check) instead of code deletion. Solc ≥0.8.25 emits deprecation warning — safe to ignore for edu/analysis contracts.
3. **Stack too deep** → use `via_ir = true` + split into `_pB`, `_p1` helpers
4. **Unicode in logs** → `emit log("—")` fails, use ASCII
5. **Permit2 tuples** → named structs, not inline tuples, pre-0.8.20
6. **Multiple contracts in one file** → forge compiles all, broken files break build
7. **MockToken for drainer tests** → need a mock ERC20 with public `mint()`, `approve()`, `transferFrom()` tracking allowance. Use `vm.prank(victim)` to simulate phishing approvals. Batch cap tests: create N>M victims, verify only first M processed. See `references/testing-patterns.md`.
8. **Address literal checksum errors** → `address(0xAAAA...)` fails with Error 9429 (invalid checksum). Non-hex like `0xVICTIM` fails with Error 8936. Always use `address(uint160(0x1001))` for test addresses. See `references/testing-patterns.md`.
9. **Drain count ≠ victims × tokens** → when victims have uneven token holdings, some transferFrom calls are skipped (allowance=0). Compute expected count as sum of (victims with allowance > 0) per token, not a flat product.

