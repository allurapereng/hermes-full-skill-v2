# Custom Slither Detectors (from 6,500+ findings)

## Custom Slither Detectors (from 6,500+ findings)

Write detectors for meta-patterns appearing in ≥5% of audit reports. Each detector = one tripwire for manual investigation.

### Required class fields (ALL mandatory or Slither raises `IncorrectDetectorInitialization`):
```python
ARGUMENT = "detector-name"
HELP = "One-line description"
IMPACT = DetectorClassification.HIGH
CONFIDENCE = DetectorClassification.MEDIUM
WIKI = "https://..."
WIKI_TITLE = "Title"
WIKI_DESCRIPTION = "Description"
WIKI_EXPLOIT_SCENARIO = """..."""   # REQUIRED — omitting causes crash
WIKI_RECOMMENDATION = "Fix"
```

### Loading custom detectors (CLI `--custom-detectors` flag does NOT exist):
```python
from slither import Slither
from my_detector import MyDetector
slither = Slither("src/Contract.sol")
slither.register_detector(MyDetector)
results = slither.run_detectors()
```

### 12 proven detectors (see `references/custom-detectors.md` and `references/custom-detector-development.md`):
1. `erc4626-inflation-attack` — missing virtual offset / min deposit (detects Basin/Beanstalk pattern)
2. `oracle-staleness-check` — latestRoundData without updatedAt check
3. `div-before-mul` — (a/b)*c truncation pattern
4. `flash-loan-voting` — balanceOf() in voting without snapshot
5. `cross-chain-replay` — EIP-712 without chainId + no nonce
6. `inconsistent-state-tracking` — var assigned from fieldA unconditionally, accumulated from fieldB only in conditional branch (detects CashbackRewards cap bypass)
7. `erc4626-inflation-balanceof` — totalAssets uses balanceOf(this) without virtual offset
8. `cross-chain-signature-replay` — hardcoded chainId in EIP-712 domain
9. `unlimited-admin-drain` — admin transfer without amount limit or timelock
10. `uncollateralized-borrow` — borrow function writes debt + transfers tokens but never reads a collateral mapping. Pitfall: exclude liquidity vars ("totalDeposits", "totalBorrows") from collateral keyword matching
11. `donation-attack` — balanceOf(address(this)) used to update state. Pitfall: `address(this)` appears as `TypeConversion` IR (CONVERT this to address) → track the temp variable, don't match literal string
12. `cei-violation` — external call (HighLevelCall) before state variable write (StateVariable lvalue). Skips view/pure calls and nonReentrant-guarded functions. Pitfall: token IN (transferFrom) is LOW risk vs token OUT (transfer) is HIGH risk

### Custom detector plugin registration (pip entry_points — the ONLY working CLI method):
```python
# setup.py
from setuptools import setup, find_packages
setup(
    name="slither-plugin",
    packages=find_packages(),
    entry_points={
        "slither_analyzer.plugin": [
            "my-detectors = slither_plugin:make_plugin",
        ],
    },
)

# slither_plugin/__init__.py
from .inconsistent_state_tracking import InconsistentStateTracking
from .donation_attack import DonationAttack

def make_plugin():
    return ([InconsistentStateTracking, DonationAttack], [])  # (detectors, printers)

# Install: pip install -e /path/to/slither-plugin/
# Use: slither src/ --detect inconsistent-state-tracking,donation-attack
```

### Slither IR pitfalls (learned through 6 detector builds):
- **`StateVariable` import**: `from slither.core.variables.state_variable import StateVariable` — NOT from `slither.slithir.operations` (ImportError)
- **`address(this)` is indirect**: In IR, `address(this)` becomes `TMP = CONVERT this to address` (TypeConversion), then `balanceOf(TMP)`. Track TypeConversion lvalues to find indirect self-references
- **Mapping access**: `borrows[msg.sender]` produces a `ReferenceVariable` lvalue, not a `StateVariable`. Check `str(ir.lvalue).lower()` for keyword matching
- **HighLevelCall detection**: `isinstance(ir, HighLevelCall)` + `ir.function_name` for the called function. Skip safe view calls (balanceOf, totalSupply, allowance, etc.)
- **WIKI fields ALL mandatory**: Omitting any WIKI field causes `IncorrectDetectorInitialization` crash at registration time

