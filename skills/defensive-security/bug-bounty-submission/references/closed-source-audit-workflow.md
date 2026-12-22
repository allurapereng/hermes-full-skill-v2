# Closed-Source / Deployed-Contract Audit Workflow

When a bug bounty targets contracts whose source is NOT in a public GitHub repo (common for live mainnet programs like Usual Labs), you must reconstruct the codebase from on-chain + block explorer data. This is the proven workflow.

## Step 1: Resolve proxy → implementation

Most deployed contracts are EIP-1967 proxies. The proxy bytecode is tiny (~2261 bytes) and useless for auditing — you need the implementation.

```bash
RPC=https://ethereum-rpc.publicnode.com
PROXY=0xde6e1F680C4816446C8D515989E2358636A38b04

# EIP-1967 implementation slot
IMPL_SLOT="0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"
cast storage $PROXY $IMPL_SLOT --rpc-url $RPC
# → 0x0000...0eec861d49f15f585d6bb4301fc4f89bce22af4e  (last 20 bytes = impl)
```

Other proxy standards if EIP-1967 returns zero:
- EIP-1967 beacon: `0xa3f0ad74e5423aebfd80d3ef4346578335a9a72aeaee59ff6cb3582b35133d50`
- OpenZeppelin legacy: slot 0 or `keccak256("org.zeppelinos.proxy.implementation")`
- Check `cast call $PROXY "implementation()(address)"` if there's a getter

## Step 2: Extract verified source from Blockscout (NO API KEY)

Etherscan's API now requires an API key (V1 deprecated, V2 needs key). **Blockscout's public API works keyless** and returns verified source + all imported files:

```bash
IMPL=0x0eec861d49f15f585d6bb4301fc4f89bce22af4e
curl -s "https://eth.blockscout.com/api/v2/smart-contracts/$IMPL" | python3 -c "
import json,sys,os
d=json.load(sys.stdin)
name = d.get('name','')
src = d.get('source_code','')
os.makedirs('src', exist_ok=True)
open(f'src/{name}.sol','w').write(src)
# additional_sources = all imported project files (interfaces, libs)
for a in d.get('additional_sources', []):
    fp = a.get('file_path','')
    if 'openzeppelin' in fp or 'forge-std' in fp:
        continue  # skip libs, install via forge instead
    full = f'src/{fp}'
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full,'w').write(a.get('source_code',''))
"
```

**Caveat:** Blockscout's `name` field can be mislabeled (e.g. an oracle impl returned "RegistryAccess"). Always verify by reading the extracted source, not trusting the name. Cross-check the contract's actual function selectors against what you expect.

## Step 3: Set up Foundry project for PoC

```bash
mkdir -p poc/src poc/test poc/lib && cd poc
cat > foundry.toml << 'EOF'
[profile.default]
solc = "0.8.20"        # MATCH the deployed compiler version!
evm_version = "cancun" # must match chain's active fork
optimizer = true
[rpc_endpoints]
mainnet = "https://ethereum-rpc.publicnode.com"
EOF
forge install OpenZeppelin/openzeppelin-contracts@v5.0.2 --no-git
forge install OpenZeppelin/openzeppelin-contracts-upgradeable@v5.0.2 --no-git
forge install foundry-rs/forge-std --no-git
```

Match the OZ version to what the source imports (check pragma + import paths). v5.x for `openzeppelin-contracts/...` paths without `@openzeppelin` prefix variations.

## Step 4: Fork-mainnet PoC against deployed contracts

Write minimal interfaces for the deployed contracts (don't import the full source — just the functions you call), then test against live state:

```solidity
contract PoC is Test {
    address constant TARGET = 0xde6e...;  // deployed proxy
    function setUp() public {
        vm.createSelectFork("mainnet");
    }
    function test_exploit() public {
        // call deployed contract directly, assert on live state
    }
}
```

Run with a pinned block for reproducibility:
```bash
BLOCK=$(cast block-number --rpc-url $RPC)
forge test --fork-url $RPC --fork-block-number $BLOCK -vvv
```

## Foundry fork-test pitfalls (hit these every time)

1. **`emit` is not allowed in `view`/`pure` functions.** If your test helper is declared `view`/`pure` and contains `emit log_named_*(...)`, compilation fails with "Function cannot be declared as view because this expression modifies state." Fix: `sed -i 's/public view {/public {/g; s/public pure {/public {/g'`. Test functions don't need view/pure anyway.

2. **`EvmError: NotActivated` on fork calls** = the `evm_version` in foundry.toml is older than the chain's active hardfork (e.g. `paris` when chain runs Cancun opcodes like PUSH0). Fix: set `evm_version = "cancun"` (or current). This shows up as a confusing `NotActivated` revert on otherwise-valid calls.

3. **Pin `--fork-block-number`** — without it, the fork drifts to latest between runs and state assertions become flaky.

4. **Unicode in string literals** — box-drawing chars (═, →) in `emit log_named_string("═...")` fail with "Invalid character in string." Use plain ASCII in test strings.

## What this workflow CANNOT do

- **Aderyn/Slither on the reconstructed source** usually fails: Blockscout extraction lacks the exact remappings/build config, and OZ import paths differ. Run static analysis on the *original* repo if one exists; otherwise rely on manual review + fork PoC.
- **Medusa/Echidna fuzzing** needs a compilable project with the full contract graph. Reconstructed source often won't compile cleanly enough. Fork-PoC + manual review is the realistic path for closed-source targets.

## Case study: Usual Labs (Sherlock bounty #56, $16M max)

- 8 core contracts, all EIP-1967 proxies → resolved impls via storage slot
- Extracted 68 source files (656K) from Blockscout keyless
- Fork PoC (7/7 PASS) confirmed: CBR coefficient already 0 on-chain (activateCBR missing zero-check → redemption freeze), $527M USD0 backing exposed to instant `emergencyWithdraw`, fee precision loss, double-floor rounding, nonce-threshold griefing
- All findings required admin/privileged role → MEDIUM max, no CRITICAL (bounty Critical = permissionless 5-100% TVL loss)
