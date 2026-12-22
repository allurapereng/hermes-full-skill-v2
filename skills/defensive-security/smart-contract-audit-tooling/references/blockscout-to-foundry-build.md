# Blockscout Source → Foundry Build → Slither Pipeline

When source code is only available via Blockscout verified contracts (no GitHub repo), this pipeline gets from raw extraction to a fully compilable Foundry project with Slither running. Confirmed working on Flying Tulip (8 contracts, ~3,000 lines, Jul 2026).

## Step 1: Extract source from Blockscout

```bash
curl -s "https://eth.blockscout.com/api/v2/smart-contracts/$IMPL_ADDR" | python3 -c "
import json,sys
d = json.load(sys.stdin)
# Main source
with open('src/ContractName.sol','w') as f: f.write(d.get('source_code',''))
# Additional sources (interfaces, libs)
for s in d.get('additional_sources',[]):
    fp = s.get('file_path','?')
    sc = s.get('source_code','')
    if sc and len(sc) > 100:
        fname = fp.split('/')[-1]
        with open(f'src/interfaces/{fname}','w') as f: f.write(sc)
"
```

## Step 2: Install OZ dependencies

```bash
forge install OpenZeppelin/openzeppelin-contracts@v5.3.0 --no-git
forge install OpenZeppelin/openzeppelin-contracts-upgradeable@v5.3.0 --no-git
# If Permit2 used:
forge install Uniswap/permit2 --no-git
```

## Step 3: Create missing interfaces

Blockscout `additional_sources` includes OZ library files but often MISSES project-specific interfaces. Create them manually from the contract's import statements:

```bash
# Check what's missing
forge build 2>&1 | grep "not found" | sort -u
# Create each missing interface in src/interfaces/
```

**Common interfaces to create:** IStrategy, ICircuitBreaker, IftYieldWrapper, IftACL, IftPut, IFlyingTulipOracle, IAaveOracle, etc. Derive signatures from how the contract CALLS them.

## Step 4: Fix import path conflicts

Blockscout additional_sources may include files with relative imports that break:
```bash
# Remove conflicting OZ files from interfaces/ (they belong in lib/)
rm -f src/interfaces/Initializable.sol src/interfaces/UUPSUpgradeable.sol ...
# Fix relative import paths
sed -i 's|"../interfaces/|"./interfaces/|g' src/Contract.sol
```

## Step 5: Resolve struct vs tuple conflicts

**Critical pattern:** A `mapping(uint256 => Put) public puts` auto-generates a TUPLE getter, but interfaces may declare `function puts(uint256) returns (Put memory)`. These conflict.

**Fix options:**
1. Interface declares tuple return: `function puts(uint256) returns (address, uint96, uint96, ...)`
2. Contract uses tuple destructuring: `(address token,, uint96 ft,,,, uint96 strike,,) = pFT.puts(id);`
3. Remove duplicate struct definitions from contracts that inherit the interface

**Field order matters:** Count fields carefully. A 9-field struct needs exactly 9 tuple components (use empty slots for skipped fields).

## Step 6: Fix override conflicts

When a contract inherits both ERC20 and a custom interface with `balanceOf`:
```solidity
// Add explicit override
function balanceOf(address account) public view override(ERC20, IStrategy) returns (uint256) {
    return super.balanceOf(account);
}
```

For `decimals()` in OZ v5.3: use `override(ERC20)` not `override(ERC20, IERC20Metadata)`.

## Step 7: Enable via_ir for stack-too-deep

Contracts with 6+ constructor params or complex functions:
```toml
# foundry.toml
[profile.default]
via_ir = true
optimizer = true
optimizer_runs = 200
```

## Step 8: Run Slither

```bash
slither . --filter-paths "lib/" 2>&1 | grep -v "^INFO"
```

## Slither False Positive Triage

**ReentrancyGuardTransient makes reentrancy findings noise:**
- `reentrancy-balance` and `reentrancy-no-eth` on functions with `nonReentrant` modifier → FALSE POSITIVE
- The transient storage guard (EIP-1153) prevents ALL re-entry to nonReentrant functions
- Only investigate reentrancy findings on functions WITHOUT nonReentrant

**Cross-function reentrancy (reentrancy-no-eth):**
- Slither flags state writes after external calls even with nonReentrant
- Check: can the external call's target call a DIFFERENT function that reads the stale state?
- If the other function is also nonReentrant → safe
- If the other function is NOT nonReentrant AND reads the stale state → potentially real (but usually requires trusted role)

**divide-before-multiply:**
- If the contract uses `Math.mulDiv()` → FALSE POSITIVE (mulDiv handles precision)
- Only real if raw `(a / b) * c` pattern exists

## Time Budget

This pipeline takes 30-60 minutes for a typical 5-8 contract codebase. If still not compiling after 60 minutes, consider:
- Auditing the source files directly (manual review without Slither)
- Using Semgrep (doesn't need compilation): `semgrep --config rules.yaml src/`
