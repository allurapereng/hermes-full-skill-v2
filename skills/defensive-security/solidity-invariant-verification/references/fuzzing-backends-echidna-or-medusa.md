# Fuzzing Backends (Echidna or Medusa)

## Fuzzing Backends (Echidna or Medusa)

Both use the **same `echidna_` test prefix** and the same assertion/property modes. Scribble-instrumented code works with either backend unchanged. **Prefer Medusa** — it's 2x faster and generates coverage reports.

### Medusa (preferred — 26K calls/sec, coverage reports)

Install from GitHub releases (NOT cargo — times out):
```bash
curl -sL "https://github.com/crytic/medusa/releases/download/v1.5.1/medusa-linux-x64.tar.gz" -o /tmp/medusa.tar.gz
tar -xzf /tmp/medusa.tar.gz -C /usr/local/bin/
medusa --version  # medusa version 1.5.1
```

Config (`medusa.json`) — **CRITICAL: `testing` must be INSIDE `fuzzing`, NOT at top level:**
```json
{
  "fuzzing": {
    "workers": 4,
    "testLimit": 100000,
    "callSequenceLength": 100,
    "corpusDirectory": "corpus-medusa",
    "coverageEnabled": true,
    "targetContracts": ["MyHarness"],
    "deployerAddress": "0x30000",
    "senderAddresses": ["0x10000", "0x20000", "0x30000"]
  },
  "compilation": {
    "platform": "crytic-compile",
    "platformConfig": { "target": "." }
  }
}
```

**Simplest working pattern (assertion mode — auto-detected, no prefix needed):**
Put `assert()` calls inside action functions. Medusa calls ALL public functions and checks for assertion failures automatically:
```solidity
contract MyHarness {
    Target public target;
    constructor() { target = new Target(); }
    
    function doSwap(uint256 amt) public {
        amt = _bound(amt, 1e15, 50e18);
        uint256 kBefore = target.k();
        try target.swap(amt) {
            assert(target.k() >= kBefore); // Medusa checks this
        } catch {}
    }
    
    function echidna_solvency() public view returns (bool) { ... } // also works
    
    function _bound(uint256 x, uint256 lo, uint256 hi) internal pure returns (uint256) {
        if (x < lo) return lo; if (x > hi) return hi; return x;
    }
}
```

**Verified:** Medusa 1.5.1, 50K calls, 365 branches, 10/10 PASS with this exact pattern.

Run:
```bash
medusa init                          # generate default config
medusa fuzz                          # run with medusa.json
medusa fuzz --config custom.json     # custom config
```

Output: `corpus-medusa/coverage/coverage_report.html` + `lcov.info` — use these to identify untested code paths and focus manual review.

**Medusa pitfalls:**
- `targetContractsBalances` causes deploy revert if constructor doesn't accept value — omit it for vaults that get ETH via deposit
- Config is JSON (not YAML like Echidna)
- Same `echidna_` prefix works — no code changes needed when switching backends
- **`medusa fuzz` "no tests found" despite config:** Medusa discovers tests via Slither's echidna printer. If it reports "no assertion, property, optimization, or custom tests were found to fuzz" even with `targetContracts` + `testPrefixes` set, the harness functions are not being detected. Common causes: (1) functions have arguments (property functions MUST be zero-arg), (2) prefix mismatch (config says `property_` but functions use `invariant_` or vice versa), (3) harness contract not in `targetContracts`. Fix: ensure zero-arg `property_*` or `echidna_*` functions, matching prefix in config, and contract name in `targetContracts`. If still failing, fall back to Echidna (same harness works).
- **Medusa needs `medusa fuzz` subcommand** — running bare `medusa` just prints help. Always `medusa fuzz` (optionally `--config medusa.json`).

### Echidna (cross-validation — 12K calls/sec)

#### Property mode
```yaml
testMode: property
testLimit: 100000
shrinkLimit: 2000
prefix: "echidna_"
```

#### Assertion mode (Scribble-instrumented)
```yaml
testMode: assertion
testLimit: 50000
```

### Shared rules for both backends
- `echidna_*` functions: **NO arguments**, return `bool`.
- Action functions (with args): do NOT use `echidna_` prefix.
- Constructor args: use a wrapper contract with hardcoded params.
- **Echidna "Test has arguments, aborting":** If you see this, your `echidna_*` function takes parameters. Fix: use an internal state variable + a separate setter function with args. The property function reads the state var, the setter mutates it.
  ```solidity
  uint256 private _input;
  function setInput(uint256 v) public { _input = v; }  // action (has args)
  function echidna_bounded() public view returns (bool) {  // property (NO args)
      uint256 x = _input % BAL;
      if (x == 0) return true;
      // ... check invariant ...
      return result <= x;
  }
  ```

### Z3 SMT Proofs for Swap/AMM Math (complementary to fuzzing)
Use Python Z3 to PROVE math properties hold for ALL inputs (not just sampled). Especially effective for:
- Monotonicity (higher input → higher output)
- Anti-monotonicity (price inversion)
- Fee bounds (LP fee ≤ gross input, protocol fee ≤ LP fee)
- Position bounds (result within valid range)

```python
from z3 import *
avail, curr, f1, f2, MAX = Ints('avail curr f1 f2 MAX')
s = Solver()
s.add(avail > 0, curr >= 0, curr < MAX, f1 >= curr, f2 >= curr, f1 <= MAX, f2 <= MAX, f1 < f2)
out1 = avail * (f1 - curr)
out2 = avail * (f2 - curr)
s.add(out2 <= out1)  # negate the property
print("PROVEN" if s.check() == unsat else "COUNTEREXAMPLE")
```
**Key:** Z3 proves ABSENCE of bugs (unsat = no counterexample exists). Fuzzing only samples. Use both: Z3 for algebraic properties, Echidna/Medusa for stateful multi-step invariants.

### Cross-contract harness pattern
```solidity
contract CrossContractTest {
    TokenA public tokenA;
    Vault public vault;
    constructor() {
        tokenA = new TokenA();
        vault = new Vault(tokenA);
        tokenA.mint(address(this), 1000000e18);
        tokenA.approve(address(vault), type(uint256).max);
    }
    function doDeposit(uint256 amount) external {
        amount = _bound(amount, 1, 500e18);
        try vault.deposit(amount) {} catch {}
    }
    function echidna_solvency() external view returns (bool) {
        return tokenA.totalSupply() <= tokenA.balanceOf(address(vault));
    }
    function _bound(uint256 x, uint256 lo, uint256 hi) internal pure returns (uint256) {
        if (x < lo) return lo;
        if (x > hi) return hi;
        return x;
    }
}
```

