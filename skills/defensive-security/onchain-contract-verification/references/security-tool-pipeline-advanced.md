# Security Tool Pipeline — Advanced Patterns

Real execution results from auditing Arcadia V2, Morpho Blue, and Aave V3.

## Echidna: Stateful Fuzzing Harness

Stateless fuzzing tests individual calls. Stateful fuzzing tests SEQUENCES of operations (deposit → donate → withdraw).

```solidity
contract VaultFuzz {
    Vault vault;
    address actor1 = address(0xA1);
    uint256 totalDeposited;

    constructor() { vault = new Vault(); }

    // Each fuzz_ function is a possible action in the sequence
    function fuzz_deposit(uint256 amt) public {
        amt = (amt % 1000 ether) + 1;  // BOUND INPUTS
        vm_prank(actor1);
        vault.deposit(amt);
        totalDeposited += amt;
    }

    function fuzz_donate(uint256 amt) public {
        amt = (amt % 10000 ether) + 1;
        vm_prank(actor1);
        vault.donate(amt);
    }

    function fuzz_withdraw(uint256 shares) public {
        uint256 bal = vault.balanceOf(actor1);
        if (bal == 0) return;  // SKIP if nothing to withdraw
        shares = (shares % bal) + 1;
        vm_prank(actor1);
        vault.withdraw(shares);
    }

    // Invariant: must hold after ANY sequence of operations
    function echidna_solvency() public view returns (bool) {
        return vault.totalAssets() >= vault.totalSupply() || vault.totalSupply() == 0;
    }
}
```

Key patterns:
- Bound inputs: `amt = (amt % MAX) + 1` — Echidna generates huge values
- Skip invalid states: `if (bal == 0) return;` — don't revert, just skip
- Track expected state in harness for accounting invariants
- Run 100K+ iterations: `echidna Test.sol --contract VaultFuzz --test-mode assertion --test-limit 100000`
- `--test-mode assertion` catches `assert()` failures; `--test-mode property` checks `echidna_*` return values

## Slither: Custom Detector

Write detectors for protocol-specific vulnerability patterns:

```python
# donation_detector.py
from slither.detectors.abstract_detector import AbstractDetector, DetectorClassification

class DonationInflationDetector(AbstractDetector):
    ARGUMENT = "donation-inflation"
    HELP = "Function increases assets without minting shares"
    IMPACT = DetectorClassification.HIGH
    CONFIDENCE = DetectorClassification.MEDIUM

    def _detect(self):
        results = []
        for contract in self.contracts:
            for function in contract.functions_declared:
                if function.visibility not in ["public", "external"]:
                    continue
                has_asset_increase = False
                has_share_mint = False
                for node in function.nodes:
                    node_str = str(node)
                    if any(k in node_str for k in ["totalAssets", "realisedLiquidity", "_totalAssets"]):
                        if "+=" in node_str:
                            has_asset_increase = True
                    if "_mint" in node_str or "totalSupply" in node_str:
                        has_share_mint = True
                if has_asset_increase and not has_share_mint:
                    results.append(self.generate_result([function,
                        " increases vault assets without minting shares\n"]))
        return results
```

Run: `slither src/ --detect all` for full scan, then filter false positives manually.

Useful printers:
- `--print human-summary` — overview
- `--print data-dependency` — variable dependency graph
- `--print inheritance-graph` — contract hierarchy
- `--print function-summary` — visibility/coverage

## Mythril: Offline Bytecode Analysis

Mythril's RPC flags are finicky. Download bytecode first, analyze offline:

```bash
# Download bytecode
cast code 0xCONTRACT --rpc-url https://mainnet.base.org > /tmp/bytecode.txt

# Analyze offline (no RPC needed)
python3 -m mythril analyze -f /tmp/bytecode.txt --bin-runtime \
  --execution-timeout 120 --max-depth 10 -t 3

# JSON output for automation
python3 -m mythril analyze -f /tmp/bytecode.txt --bin-runtime -o json -j results.json
```

Expect false positives (e.g., "integer overflow" in string handling). Manual triage required for every finding.

## Halmos: Access Control Proofs

Halmos doesn't support `vm.expectRevert()`. Use "all paths reverted" pattern:

```solidity
// PROVEN if "all paths have been reverted"
function check_onlyOwner(address caller, address newOwner) public {
    vm.assume(caller != target.owner());
    vm.prank(caller);
    target.setOwner(newOwner);  // should revert for ALL non-owners
}
```

Result interpretation:
- `[PASS]` — property holds for all inputs
- `[ERROR] all paths reverted` — ACCESS CONTROL PROVEN (all non-owner paths revert)
- `[ERROR] counterexample found` — BUG (specific input breaks property)

## Full Pipeline Order

```
1. Slither (5 min)     → triage, hot spots, custom detectors
2. Manual review       → read code, apply framework
3. Echidna (30-120 min) → stateful fuzzing on critical invariants
4. Halmos (30 min)     → symbolic proofs for access control + arithmetic
5. Mythril (30 min)    → bytecode-level analysis (unverified contracts)
6. forge test          → PoC verification
```

## What Each Tool Catches

```
                    Slither  Echidna  Halmos  Mythril  Manual
Reentrancy            ✅       ⚠️       ❌      ✅       ✅
Access control        ✅       ⚠️       ✅      ⚠️       ✅
Integer overflow      ✅       ✅       ✅      ✅       ✅
Unchecked return      ✅       ❌       ❌      ✅       ✅
Logic errors          ❌       ⚠️       ❌      ❌       ✅
Economic attacks      ❌       ✅       ❌      ❌       ✅
Oracle manipulation   ❌       ❌       ❌      ❌       ✅
Cross-contract        ❌       ⚠️       ❌      ⚠️       ✅
```
