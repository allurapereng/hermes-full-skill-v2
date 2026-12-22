# Custom Slither + Semgrep Detectors

5 Slither detectors + 5 Semgrep rules derived from 6,500+ findings across 351 audit reports.

## Slither Detectors (Python API)

All detectors live in `~/.hermes/superagent-v7/tools/custom-detectors/slither/`.

### Loading (CLI --custom-detectors does NOT work):
```python
import sys
sys.path.insert(0, "~/.hermes/superagent-v7/tools/custom-detectors/slither")
from slither import Slither
from inflation_attack import InflationAttackDetector
from oracle_staleness import OracleStalenessDetector
from div_before_mul import DivBeforeMulDetector
from flash_loan_voting import FlashLoanVotingDetector
from cross_chain_replay import CrossChainReplayDetector

slither = Slither("src/Target.sol")
for d in [InflationAttackDetector, OracleStalenessDetector, DivBeforeMulDetector,
          FlashLoanVotingDetector, CrossChainReplayDetector]:
    slither.register_detector(d)
results = slither.run_detectors()
```

### Detector details:

| Detector | File | Impact | Pattern Source | Frequency |
|----------|------|--------|---------------|-----------|
| erc4626-inflation-attack | inflation_attack.py | HIGH | Halborn 8%, OZ-ERC4626 H-01 | ~8% reports |
| oracle-staleness-check | oracle_staleness.py | HIGH | Halborn, SP-Interest, ToB-Fraxlend | ~8-15% |
| div-before-mul | div_before_mul.py | MEDIUM | Halborn 10%, C4 12% | ~10% |
| flash-loan-voting | flash_loan_voting.py | HIGH | Halborn-EsLode, SP-Symbiotic | ~5-8% |
| cross-chain-replay | cross_chain_replay.py | HIGH | Halborn-Bridge, SP-EigenLayer | ~5% |

### Critical: ALL these fields are REQUIRED or Slither crashes:
```
ARGUMENT, HELP, IMPACT, CONFIDENCE, WIKI, WIKI_TITLE,
WIKI_DESCRIPTION, WIKI_EXPLOIT_SCENARIO, WIKI_RECOMMENDATION
```
Missing `WIKI_EXPLOIT_SCENARIO` → `IncorrectDetectorInitialization` crash.

### Detection logic patterns:
- **inflation_attack**: checks for ERC4626 interface (deposit+withdraw+convertToShares), then looks for virtual offset (`totalSupply + 1` or `+ 1e1`) or min deposit require. No protection → HIGH.
- **oracle_staleness**: finds `latestRoundData()` calls, checks if `updatedAt` AND `block.timestamp` appear in same function. Missing either → HIGH.
- **div_before_mul**: traces IR — finds Binary(`*`) where an operand was assigned by Binary(`/`). Skips fixed-point divisors (1e18, 1e27).
- **flash_loan_voting**: finds governance contracts (vote/propose functions), checks if `balanceOf` used without `getVotes`/`getPastVotes`/snapshot.
- **cross_chain_replay**: finds `ecrecover` usage, checks for `DOMAIN_SEPARATOR` with `chainid` and nonce mechanism.

## Semgrep Rules

File: `~/.hermes/superagent-v7/tools/custom-detectors/semgrep/defi-security-rules.yaml`

### Working patterns (tested, 0 parse errors):
```yaml
# Expression-level patterns work:
- pattern: $FEED.latestRoundData()
- pattern: ($A / $B) * $C
- pattern: keccak256("EIP712Domain(string name,string version)")
- pattern: $TOKEN.balanceOf($VOTER)
- pattern: ecrecover($DIGEST, $V, $R, $S)
```

### Patterns that FAIL (ParseError):
```yaml
# Function-level patterns with ellipsis BREAK:
- pattern: |
    function $FUNC(...) ... {
      ...
      vote
      ...
    }
# pattern-inside with wildcards also fragile
```

### Rule design principle:
Match the EXPRESSION, not the enclosing function. Use `pattern-not-inside` for safety-check exclusion (e.g., `require($UPDATEDAT > block.timestamp - $MAXAGE)`).

## Test Contract

`~/.hermes/superagent-v7/tools/custom-detectors/test/VulnTest.sol` — deliberately vulnerable contract with all 5 vulnerability classes. Expected: 5/5 Slither findings, 5/5 Semgrep findings.
