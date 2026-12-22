## Halmos + Foundry Fuzz Complementary Workflow

**Halmos symbolic and Foundry fuzz catch DIFFERENT bugs. Always run both.**

```
Halmos PROVES:   linear invariants, state consistency, preview-vs-actual
Halmos TIMEOUTS: nonlinear division (a*b)/c — ALL solvers (Yices2, Z3, bitwuzla, cvc5)
Foundry fuzz:    FINDS nonlinear counterexamples Halmos can't solve
```

### Halmos CLI pitfalls:
- `--solver-timeout` is AMBIGUOUS → use `--solver-timeout-assertion` and `--solver-timeout-branching`
- No `--bound` flag for bit-width bounding
- `check_` prefix for Halmos, `test_` prefix for Foundry — rename with `patch` to run both
- Nonlinear integer division → TIMEOUT across ALL SMT solvers (fundamental limitation)
- **halmos-cheatcodes install:** `forge install a16z/halmos-cheatcodes --no-commit` sometimes produces an empty dir. Fallback: `git clone https://github.com/a16z/halmos-cheatcodes.git lib/halmos-cheatcodes`. Verify with `find lib/halmos-cheatcodes -name "SymTest.sol"`. Add remapping: `halmos-cheatcodes/=lib/halmos-cheatcodes/`

### Real bug found by fuzz, missed by Halmos:
ERC4626 virtual offset +1 (OZ default) INSUFFICIENT against large donations:
`deposit(1 wei) → donate(6041 ETH) → victim deposit(1 ETH) → shares = (1e18 * 2) // 6041e18 = 0`
Fix: offset +1 → +1e6. Halmos said PASS; Foundry fuzz found counterexample in 1 run.

