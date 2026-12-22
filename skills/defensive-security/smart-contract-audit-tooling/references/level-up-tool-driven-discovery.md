# Level-Up Techniques: Tool-Driven Bug Discovery

Developed 2026-08-01. The gap between "tool as validator" and "tool as discoverer."

## 1. Custom Slither Logic Detectors (beyond pattern matching)

Standard Slither detectors match patterns (reentrancy, unchecked return). Logic detectors match SEMANTIC inconsistencies.

### Three proven logic detectors:

**FeeCapInconsistency:** Finds variables named `*cap*/*limit*/*max*/*fee*` that are checked differently across functions.
- Catches: CashbackRewards-style bugs where `cap` checked against `distributed` in one function but `distributed + allocated` in another
- Detection: Extract all `require()` expressions referencing the cap variable, compare across functions

**MissingHealthCheck:** Finds position-changing functions (debt++, collateral--) without a subsequent health/solvency check.
- Catches: Euler Finance-style bugs (donateToReserves bypasses health check)
- Detection: Look for state writes to debt/collateral mappings NOT followed by isHealthy/solvency call

**RoundingMismatch:** Finds pairs of mulDivDown/mulDivUp or toSharesDown/toAssetsUp used inconsistently.
- Catches: Protocol-favoring rounding applied in user-favoring direction
- Detection: Track rounding direction per function, flag inconsistencies

### Loading custom detectors (Python API — CLI --custom-detectors doesn't exist):
```python
from slither import Slither
from slither.detectors.abstract_detector import AbstractDetector, DetectorClassification

slither = Slither("src/")
for cu in slither.compilation_units:
    detector = MyDetector(slither, cu)
    results = detector.detect()
    for r in results:
        print(r)
```

### Validation: test against KNOWN VULNERABLE contracts
Create a deliberately buggy contract with all 3 bug types. Run detectors. Must catch 3/3.
See `~/.hermes/superagent-v7/tools/level-up/Vulnerable.sol` for the test contract.

## 2. Full-State Echidna Harness (not isolated math)

**Before:** Harness tests one function (mulDiv, wExp). Catches math bugs only.
**After:** Harness models ENTIRE protocol state machine with multiple users.

### Key design:
```solidity
contract LendingHarness {
    // Model: supply, withdraw, borrow, repay, liquidate
    // 3 users with independent balances
    // Share-based accounting (toSharesDown, toAssetsUp)
    // Interest accrual per block
    
    // INVARIANTS (the value):
    function echidna_solvency() returns (bool) {
        return totalSupplyAssets >= totalBorrowAssets;
    }
    function echidna_tokenConservation() returns (bool) {
        // protocolTokenBalance ≈ totalSupplyAssets - totalBorrowAssets
        // Allow 1-wei tolerance per operation
    }
    function echidna_sharePriceMonotonic() returns (bool) {
        // Share price never decreases (without interest withdrawal)
    }
}
```

### What it found:
`echidna_tokenConservation` FAILED after 100K calls. Root cause: `toAssetsUp` rounding in repay path causes 1-wei excess per operation when last borrower repays. Protocol absorbs the dust (like Morpho Blue's `zeroFloorSub`). NOT exploitable — but the tool FOUND it, not manual review.

### Key lesson:
**Set tolerance correctly.** 1-wei per operation × 100K operations = 100K wei tolerance needed. Too tight = false alarm. Too loose = miss real bugs.

## 3. Halmos Multi-Contract Symbolic

**Before:** Single-function properties (mulDivUp >= mulDivDown).
**After:** Two interacting contracts (MiniPool + MiniVault) with cross-boundary properties.

### Pitfalls:
- `build_info = true` REQUIRED in foundry.toml (Halmos needs AST)
- Multiplication-heavy properties TIMEOUT on all solvers (Z3, bitwuzla, Yices2)
- Cross-check timeouts with Z3 Python API (Int arithmetic, not BitVec)
- Constructor deploying sub-contracts works in Halmos (unlike Medusa)

### Z3 cross-check pattern for Halmos timeouts:
```python
from z3 import *
s = Solver()
# Model the property with Int (not BitVec — avoids 256-bit explosion)
amt = Int('amt')
s.add(amt > 0, amt < 2**64)
# ... model the math ...
s.add(property_violated)
print(s.check())  # unsat = verified, sat = counterexample
```

## 4. Bytecode-Level Vulnerability Scanner

Disassemble deployed bytecode and detect vulnerability patterns WITHOUT source code.

### Detection patterns:
1. **UNCHECKED_CALL_RETURN**: CALL/DELEGATECALL → SSTORE without ISZERO/JUMPI between
2. **BALANCE_IN_ARITHMETIC**: SELFBALANCE/BALANCE → SUB/ADD/MUL (donation attack surface)
3. **TX_ORIGIN_AUTH**: ORIGIN → EQ (tx.origin authentication)
4. **REACHABLE_SELFDESTRUCT**: SELFDESTRUCT preceded by JUMPDEST
5. **USER_CONTROLLED_DELEGATECALL**: CALLDATALOAD → DELEGATECALL (proxy or vuln)

### False positive: CBOR metadata
`0xff` bytes in CBOR metadata (IPFS hash `6970667358221220`) look like SELFDESTRUCT. Check context: if preceded by `a264` (CBOR map header), it's metadata, not code.

## 5. Automated Bug Discovery Pipeline (7 phases)

```
Phase 1: RECON     — clone, identify scope, count lines, map contracts
Phase 2: STATIC    — custom logic patterns (regex + AST-like analysis)
Phase 3: HARNESS   — auto-generate Echidna invariants from accounting variables
Phase 4: Z3        — auto-generate properties from math functions
Phase 5: ECONOMIC  — enumerate attack vectors from code patterns
Phase 6: TRIAGE    — deduplicate, rank by severity, filter FP
Phase 7: REPORT    — generate findings with PoC sketches
```

### Auto-generation rules:
- Find `uint* total*Supply*` + `uint* total*Borrow*` → generate solvency invariant
- Find `mulDivDown` + `mulDivUp` → generate ordering property
- Find `flashLoan` in source → add flash loan attack vector
- Find `.price()` or `oracle` → add oracle manipulation vector
- Find `liquidat` → add liquidation manipulation vector

### Pipeline file:
`~/.hermes/superagent-v7/tools/level-up/bug_discovery_pipeline.py`

### Pitfall: interface detection
`'interface' in content[:200]` matches import paths (`import "./interfaces/..."`). Use regex: `re.search(r'^\s*(abstract\s+)?interface\s+', content, re.MULTILINE)`.

## All files saved:
```
~/.hermes/superagent-v7/tools/level-up/
├── logic_bug_detector.py      (3 custom Slither detectors)
├── LendingHarness.sol         (full state machine Echidna)
├── MiniProtocol.sol           (multi-contract Halmos)
├── MultiContract.t.sol        (Halmos test)
├── Vulnerable.sol             (validation target)
└── bug_discovery_pipeline.py  (7-phase pipeline)
```
