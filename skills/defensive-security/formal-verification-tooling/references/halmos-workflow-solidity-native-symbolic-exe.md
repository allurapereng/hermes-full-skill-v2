# Halmos Workflow (Solidity-native symbolic execution)

## Halmos Workflow (Solidity-native symbolic execution)

Halmos runs symbolic tests directly on Foundry test contracts — no separate spec language.

### Install: `pip3 install halmos` (needs `forge` on PATH)

### Test prefix: functions must start with `check_` (not `test_`)
```solidity
function check_depositRedeem_roundtrip(uint256 amount) public {
    vm.assume(amount > 0 && amount < 500_000e18);
    // ... deposit, redeem ...
    assertLe(amount - assetsOut, 1, "ROUNDTRIP_LOSS");
}
```
To run the SAME file under Foundry fuzz, `sed 's/function check_/function test_/'` — Foundry needs `test_` prefix.

### CLI pitfalls (learned the hard way):
- `--solver-timeout` is **AMBIGUOUS** → errors with "could match --solver-timeout-branching, --solver-timeout-assertion". Use the full flag names.
- There is **NO `--bound` flag** for bit-width bounding (some docs suggest it — it doesn't exist).
- Solvers: `--solver {yices,z3,cvc5,bitwuzla}`. Default yices.

### CRITICAL: `bound()` is NOT a Halmos cheatcode — use `require()` instead

Halmos explores the FULL uint256 range for symbolic inputs. `bound()` is a Foundry cheatcode that Halmos ignores completely. This causes spurious counterexamples at extreme values.

```solidity
// WRONG — Halmos ignores bound(), explores 0 and type(uint256).max
function check_invariant(uint256 amt) public {
    amt = bound(amt, 1, 1e30);  // IGNORED by Halmos
    // ...
}

// CORRECT — Halmos respects require() as path constraints
function check_invariant(uint256 amt) public {
    require(amt >= 1 && amt <= 1e30, "range");  // Halmos prunes these paths
    // ...
}
```

**Verified:** Halmos with `bound()` → counterexamples at `amt=0xe000...`. Same property with `require()` → PASS.

### CRITICAL limitation: nonlinear integer division → TIMEOUT on ALL solvers
Any invariant involving `(a * b) / c` with symbolic a,b,c (nested division, multi-user cross-terms, conversion roundtrips) will TIMEOUT on Yices2, Z3, cvc5, AND bitwuzla. This is fundamental to SMT nonlinear integer arithmetic, not a config issue. Linear invariants, state consistency, and preview-vs-actual matching solve in <1s.

### CRITICAL: ALWAYS run multiple solvers — timeout ≠ safe

**Verified:** `check_inflationAttackUnprofitable` on a MiniVault:
- Z3: **TIMEOUT** (31.6s, no answer)
- Yices: **FAIL** (3.8s, counterexample found!)
- Bitwuzla: **FAIL** (3.4s, counterexample found!)

If only Z3 was run, the conclusion would be "timeout, probably safe." Yices/Bitwuzla proved a REAL inflation attack in <4s.

**Rule:** Run EVERY property with at least 2 solvers. If one times out, the other may solve it instantly. Solver strengths differ:
```
Z3:       Best for linear arithmetic, Int proofs. Weak on nonlinear bitvector.
Yices:    Best for bitvector + nonlinear. Fast counterexamples. DEFAULT choice.
Bitwuzla: Similar to Yices, sometimes faster on bitvector-heavy properties.
cvc5:     Good for strings/arrays, rarely needed for Solidity.
```

**Workflow:**
```bash
# Run all 3 in sequence (each <60s for typical properties):
halmos --contract Props --solver yices --solver-timeout-assertion 30000
halmos --contract Props --solver z3 --solver-timeout-assertion 30000
HALMOS_ALLOW_DOWNLOAD=1 halmos --contract Props --solver bitwuzla --solver-timeout-assertion 30000
# Compare: if ANY solver finds FAIL → real bug. If ALL timeout → use Z3 Int cross-check.
```

### CRITICAL: run Halmos in a MINIMAL standalone project, not the full repo
Halmos runs `forge build --ast` which compiles the ENTIRE project. On a large multi-contract repo (58 contracts, 24K+ lines of deps), compilation alone exceeds any reasonable timeout — even for a trivial 1-line property. This is a compile bottleneck, NOT a solver issue.

```bash
# WRONG: hangs >120s compiling the whole monorepo
cd /tmp/flywheel && halmos --contract CashbackProps

# CORRECT: extract logic into a self-contained project, solves in <1s
mkdir -p /tmp/halmos-minimal && cd /tmp/halmos-minimal
forge init --no-commit --force .
# Write property contracts that replicate the exact math inline (no imports from main repo)
halmos --contract CashbackProps --solver-timeout-assertion 10000 --statistics
```

Verified: a property that times out at 120s in the full repo solves in 0.28s standalone. Replicate the exact arithmetic/logic inline; don't import the real contract.

### Calling external functions from a property: use `this.`
Inside a `check_` function, calling another external function on the same contract needs `this.foo()` (external dispatch). Bare `foo()` fails with "Undeclared identifier".
```solidity
function check_supply(address a, uint256 amt) external {
    this.mint(a, amt);   // CORRECT — external call
    // mint(a, amt);     // WRONG — Undeclared identifier
}
```

### Property classes: what solves fast vs times out
```
FAST (<1s):  addition/subtraction, comparisons, overflow checks, state tracking,
             bug-existence proofs (buggy-vs-correct), supply consistency, transfer conservation
TIMEOUT:     multiplication of large bitvectors, division by non-power-of-2,
             monotonicity-through-multiplication
```

### Halmos + Foundry fuzz are COMPLEMENTARY — run both
Halmos PASS does NOT mean safe. In one session Halmos proved `inflation_attack_resistance` PASS, but Foundry fuzz (10K runs) found a counterexample Halmos's symbolic paths never explored:
```
ERC4626 virtual offset +1 (OZ default) is INSUFFICIENT:
deposit(1 wei)→1 share; donate(6041 ETH); victim deposit(1 ETH)
shares = (1e18 * 2) // 6041e18 = 0  ← victim gets nothing
Fix: offset +1 → +1e6
```
**Workflow:** write `check_` invariants → run Halmos (proves linear ones) → rename to `test_` → run `forge test --fuzz-runs 10000` (catches nonlinear counterexamples). A clean Halmos run + clean fuzz run = real confidence.

