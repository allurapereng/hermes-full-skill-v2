## Medusa Config Pitfalls (learned through 8+ failed attempts)

1. **Invariant functions MUST `returns (bool)`**, not use `assert()`:
   ```solidity
   // WRONG — Medusa ignores:
   function invariant_solvency() public view { assert(voc >= ts); }
   // CORRECT:
   function invariant_solvency() public view returns (bool) { return voc >= ts; }
   ```
2. **Constructor CANNOT deploy sub-contracts** — Medusa deployment reverts. Use flat single-contract with all logic inline.
3. **`targetContracts` causes revert** for non-payable contracts — omit entirely.
4. **`bound()` NOT available** in `src/` (forge-std helper). Use: `if (x > MAX) x = x % MAX + 1;`
5. **Test prefixes:** `invariant_` OR `property_` for property testing. Assertion testing uses all public functions.
6. **CRITICAL: Test file must be in `contracts/` (or `src/`), NOT `test/`.** Medusa uses crytic-compile which runs `forge build --skip test/ script/`. Files in `test/` are SKIPPED and Medusa reports "no tests found". Fix: `cp test/MyTest.t.sol contracts/mocks/MyTest.sol` and fix import paths.
7. **`targetContracts` in medusa.json is REQUIRED** — without it, Medusa says "specify target contract(s)" and exits. Example: `"targetContracts": ["MedusaSwap"]`.
8. **Assertion-style tests work too** — functions using `require(condition, "msg")` are detected as assertion tests. Both `property_` prefix (returns bool) and assertion style work, but the file MUST be in the compiled source path.

