# Custom Detector Development — Session-Learned Patterns (2026-08-01)

## Slither Plugin via entry_points (CLI usage)

The `--custom-detectors` CLI flag does NOT exist. For CLI usage (`slither . --detect my-detector`), use the entry_points plugin system:

### Directory structure:
```
slither-plugin/
├── setup.py
└── slither_plugin/
    ├── __init__.py
    └── my_detector.py
```

### setup.py:
```python
from setuptools import setup, find_packages
setup(
    name="slither-plugin", version="0.1", packages=find_packages(),
    entry_points={"slither_analyzer.plugin": ["my-detector = slither_plugin:make_plugin"]},
)
```

### __init__.py — MUST return 2-tuple:
```python
from .my_detector import MyDetector
def make_plugin():
    return ([MyDetector], [])  # NOT just [MyDetector] — causes ValueError
```

### Install: `pip install -e .` → `slither . --detect my-detector`

## Import Pitfalls (5 iterations to get right)

1. `from slither.slithir.variables import StateIRVariable` — NOT `StateVariable` (doesn't exist)
2. `from slither.slithir.operations import Assignment, Binary` — correct
3. Track conditional nodes by `node.node_id` (int), NOT node objects — mixing causes silent 0 results
4. Filter FP: skip constant additions (`i += 1` loop counters) with `if cond_source.isdigit(): continue`
5. `make_plugin()` MUST return `([DetectorClass], [])` — returning just `[DetectorClass]` causes `ValueError: not enough values to unpack`

## Confirmed Working: inconsistent-state-tracking detector

Detects: variable assigned from fieldA unconditionally, then accumulated from fieldB only inside conditional branch.

Pattern (CashbackRewards bug):
```
Node 23: previouslyRewardedAmount = REF_1118          (unconditional)
Node 24: if (operation == ALLOCATE)                    (conditional)
Node 26: previouslyRewardedAmount += REF_1122          (inside if-branch)
```

Result on Flywheel: 2 true positives, 0 false positives.

## Semgrep Logic Rules (5 new rules)

File: `~/.hermes/superagent-v7/tools/custom-detectors/semgrep/defi-logic-rules.yaml`

1. `conditional-state-accumulation` — var reads field1 unconditionally, adds field2 conditionally
2. `missing-refund-payable` — payable function with `>=` check but no refund
3. `stale-balance-after-external-call` — balanceOf before external call, compare after
4. `unchecked-operation-enum` — state field only accumulated for one enum value
5. `incomplete-cap-check` — cap check uses accumulator that's only complete for one operation

Confirmed: rule 4 detects CashbackRewards bug at line 328.

## Mythril solcx Workaround (DNS-blocked solc-bin.ethereum.org)

When `solc-bin.ethereum.org` is unreachable (DNS blocked):
```bash
# Download solc from GitHub releases instead:
curl -sL "https://github.com/ethereum/solidity/releases/download/v0.8.29/solc-static-linux" -o /usr/local/bin/solc-0.8.29
chmod +x /usr/local/bin/solc-0.8.29

# Register in solcx so Mythril finds it:
mkdir -p ~/.solcx
ln -sf /usr/local/bin/solc-0.8.29 ~/.solcx/solc-v0.8.29

# Verify:
python3 -c "import solcx; print(solcx.get_installed_solc_versions())"
```

## Z3 BitVec Proofs (bit-exact, vs Int abstraction)

For uint120/uint128 Solidity types, use 128-bit BitVec with UNSIGNED operations:
```python
BV = 128
payment = BitVec('payment', BV)
cap = UDiv(payment * bps, BitVecVal(10000, BV))  # UDiv, not /
s.add(ULT(total, BitVecVal(2**120, BV)))          # ULT, not <
s.add(UGE(total, cap * BitVecVal(2, BV)))         # UGE, not >=
```

Key: ALL comparisons must be unsigned (ULT, ULE, UGT, UGE, UDiv). Using signed ops or Python `/` gives wrong results for large values.

Confirmed: 3 BitVec proofs on CashbackRewards — bypass SAT, correct impl UNSAT, max ratio = 2x.

## Echidna Advanced Config

```yaml
testMode: assertion
testLimit: 100000
shrinkLimit: 10000        # deeper shrinking for minimal counterexamples
corpusDir: "corpus-name"  # saves corpus for replay/extension
coverage: true            # track code coverage
```

## Medusa Advanced Config

Key differences from basic:
- `"callSequenceLength": 20` (longer sequences for multi-step bugs)
- `"senderAddresses": ["0x30000", "0x40000", "0x50000"]` (multiple senders)
- `"corpusDirectory": "corpus-advanced"` (saves corpus)
- `"coverageEnabled": true` (generates HTML + LCOV reports)
- `"testLimit": 100000` (more thorough)
