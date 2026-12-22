## Cross-Validation Methodology (highest confidence)

When auditing high-value targets (>$10M TVL or bounty), run ALL THREE verification layers on the SAME contract:

```
Layer 1: Echidna/Medusa (fuzz)     → FINDS bugs (counterexamples)
Layer 2: Certora CVL (formal)      → PROVES invariants that prevent those bugs
Layer 3: Kontrol proofs (formal)   → CONFIRMS same invariants with exact EVM semantics
```

**Workflow:**
1. Write Echidna invariants → fuzz 100K calls → find violations
2. Fix the bugs (update k, add bounds, etc.)
3. Write Certora spec proving the FIXED invariants hold for ALL inputs
4. Write Kontrol-style proofs (`test_prove_` prefix) as dual-use Foundry tests
5. If all 3 agree → mathematical confidence. If Certora SAFE but Kontrol FAILS → EVM-level bug the abstraction missed.

**Certora typechecker is a spec-bug-finder:** Always run `certoraRun certora.conf --compilation_steps_only` before cloud submission. It catches:
- `mathint` vs `uint256` underflow in intermediate calculations
- Invalid Solidity types in CVL (`type(uint128).max` → use literal `340282366920938463463374607431768211455`)
- Missing method declarations for public state variable getters
- Incorrect `envfree` annotations

**Kontrol dual-use pattern:** Write proofs as `test_prove_*` Foundry tests. They run immediately as fuzz tests (256 runs) AND are ready for `kontrol prove` once K Framework is fully built. Use `bound()` not `vm.assume()` for multi-param proofs (avoids 65536 rejection limit).

