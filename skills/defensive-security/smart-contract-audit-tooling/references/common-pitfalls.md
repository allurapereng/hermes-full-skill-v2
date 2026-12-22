# Common Pitfalls

## Common Pitfalls

### LayerZero OFT projects — build setup
LayerZero OFT tokens (e.g., Flying Tulip FT) have complex remapping requirements:
```
# Correct remappings (OFT is under oapp/, NOT oft/):
@layerzerolabs/oft-evm/contracts/=lib/LayerZero-v2/packages/layerzero-v2/evm/oapp/contracts/oft/
@layerzerolabs/oapp-evm/contracts/=lib/LayerZero-v2/packages/layerzero-v2/evm/oapp/contracts/
@layerzerolabs/lz-evm-protocol-v2/contracts/=lib/LayerZero-v2/packages/layerzero-v2/evm/protocol/contracts/
@layerzerolabs/lz-evm-messagelib-v2/contracts/=lib/LayerZero-v2/packages/layerzero-v2/evm/messagelib/contracts/
@openzeppelin/contracts/=lib/openzeppelin-contracts/contracts/
```
- **OZ version matters:** FT.sol overrides `DOMAIN_SEPARATOR()` which is non-virtual in OZ ≥5.5. Use `v5.1.0` or `v5.0.2`.
- **Stack too deep:** OFT constructor with 6+ params → enable `via_ir = true` + `optimizer = true` in foundry.toml.
- **Install:** `forge install LayerZero-Labs/LayerZero-v2 --no-git` + `forge install OpenZeppelin/openzeppelin-contracts@v5.1.0 --no-git`

### Foundry symlink crash — "path should be a child of root: StripPrefixError"
**Symptom:** `forge build` panics with Rust backtrace: `path should be a child of root: StripPrefixError(())`.
**Cause:** Symlinks in `dependencies/` or `lib/` pointing OUTSIDE the project root (e.g., `ln -sf /tmp/lz-v2/... dependencies/...`). Foundry's path resolver cannot handle absolute symlinks to external dirs.
**Fix:** Create a STANDALONE project — copy only the in-scope source files, install deps via `forge install` (which clones INTO `lib/`), and set remappings to `lib/` paths:
```bash
mkdir -p /tmp/audit-standalone/src && cd /tmp/audit-standalone
cp -r /path/to/repo/src/primary-chain src/  # only in-scope files
forge install OpenZeppelin/openzeppelin-contracts@v5.1.0 --no-git
# foundry.toml remappings point to lib/ (inside project root)
forge build
```
**Also:** Remove files importing out-of-scope deps (e.g., LayerZero secondary-chain adapters) before building. They're not in scope anyway.

### Foundry Test Pitfalls (confirmed through 10+ failures)
- **`console.log("label:", 0.065 ether)` fails** — ether literal creates ambiguous overload. Use: `console.log("label:", uint256(65000000000000000))` or store in a variable first.
- **`_safeMint` to test contract requires IERC721Receiver** — add `import "@openzeppelin/contracts/token/ERC721/IERC721Receiver.sol"` and implement `onERC721Received` returning `IERC721Receiver.onERC721Received.selector` (NOT `this.onERC721Received.selector` — that fails if function name differs).
- **Stack too deep in test functions with 10+ emits** — split into multiple test functions, or use `console.log` (lower stack pressure than `emit log_named_*`).
- **`vm.toString(uint256)` nested** — `vm.toString(vm.toString(i))` fails. Use single level only.
- **Unicode in string literals** — `→`, `—`, `✅`, `≈` cause parser errors. Replace with ASCII before building.
- **Fork test with `makeAddr()` + `_safeMint`** — `makeAddr` creates EOA without ERC721Receiver. Use `vm.prank` on an existing holder or deploy a receiver contract.
- **Fuzz testing library functions: respect documented input assumptions.** When fuzzing pure library functions directly (e.g., SwapMath, LiquidityLib), the contract's NatSpec documents bounds like "Assumes <= type(uint128).max" or "Product ≤ 2^232 < 2^256". Violating these causes overflow panics that are NOT protocol bugs — they're out-of-spec inputs. Use `bound()` to constrain inputs to the documented ranges. Confirmed: Metric OMM SwapMath fuzz tests failed 3x on `SafeCastOverflowedUintDowncast` and arithmetic overflow because fuzz inputs exceeded the contract's uint104/uint128 balance assumptions. Fix: `bound(_token0Bal, 1e6, 1e20)` instead of `bound(_token0Bal, 1, type(uint104).max)`.
- **Multi-repo Foundry projects (monorepo with submodules):** Each sub-project may have its own `foundry.toml`, `remappings.txt`, and `lib/`. Run `forge build` from within each sub-project directory, not the monorepo root. Install deps per-project: `cd metric-core && forge install OpenZeppelin/openzeppelin-contracts --no-git && forge install foundry-rs/forge-std --no-git`. Check `remappings.txt` for `@openzeppelin/contracts/` and `forge-std/` paths.

### Medusa install
- Correct release URL: `medusa-linux-x64.tar.gz` (NOT `medusa_Linux_amd64.tar.gz`)
- Get from: `https://api.github.com/repos/crytic/medusa/releases/latest` → assets

### Mythril invocation
- **`--solc-json` takes a FILE PATH, not inline JSON string.** Passing inline JSON causes "Input file not found".
- Create a config file first: `echo '{"remappings": ["@openzeppelin/contracts/=lib/openzeppelin-contracts/contracts/"], "optimizer": {"enabled": true, "runs": 200}}' > /tmp/mythril-solc.json`
- Then: `python3 -m mythril analyze contracts/MyContract.sol --solc-json /tmp/mythril-solc.json --execution-timeout 60`
- **Do NOT pass compiled JSON artifacts** (e.g., `out/Contract.sol/Contract.json`) — Mythril expects Solidity source, not compiler output.
- Mythril is slow on large contracts — set `--execution-timeout 60` and `--transaction-count 2` for quick triage.
- **Solc version mismatch:** Mythril uses its own bundled solc. If contract pragma doesn't match, use `--solv <version>`. Or rewrite pragma to `^0.8.0`.
- **On-chain analysis:** `python3 -m mythril analyze -a 0xADDR --rpc HOST:PORT --rpctls True -t 3` — RPC format is `HOST:PORT` (NOT a URL). `--rpctls` takes `True` as argument for HTTPS.
- **Foundry mode (`mythril foundry`):** Requires `artifacts/contracts/build-info/` (Hardhat-style). Does NOT work with Foundry's `out/`. Use source-file analysis instead.
- **CFG/statespace BROKEN in v0.24.8:** `-g graph.html` and `-j statespace.json` crash with `KeyError: 'argument'`.
- **Delegatecall detection is WEAK** — misses user-controlled targets even with dfs/weighted-random and -t 5.

### Mythril detection modules (17) and practice results
```
Modules: arbitrary_jump, arbitrary_write, delegatecall, dependence_on_origin,
  dependence_on_predictable_vars, ether_thief, exceptions, external_calls,
  integer, multiple_sends, requirements_violation, state_change_external_calls,
  suicide, transaction_order_dependence, unchecked_retval, unexpected_ether, user_assertions
Select: -m state_change_external_calls,external_calls  |  List: mythril list-detectors

Practice (5 known-vulnerable contracts): 4/5 detected (80%)
  ✅ Reentrancy (SWC-107+114)  ✅ Integer underflow (SWC-101)
  ✅ tx.origin (SWC-115)       ✅ Unchecked send (EtherThief)
  ❌ User-controlled delegatecall MISSED

USEFUL: reentrancy, overflow, tx.origin, unchecked retval, ether theft, TOD, bytecode
NOT USEFUL: business logic, DeFi math, cross-contract, oracle manipulation, rounding
```
Advanced: `--strategy dfs|bfs|weighted-random`, `--parallel-solving`, `safe-functions` subcommand, `disassemble` subcommand, `--custom-modules-directory`, `-o markdown|json|jsonv2`, `concolic --branches` for branch flipping.

### Medusa config
- `targetContractsBalances` causes deploy revert if constructor doesn't accept value — omit it entirely for non-payable contracts
- Use `targetContracts: ["ContractName"]` to scope
- `senderAddresses` are EOAs — for reentrancy testing you need a CONTRACT attacker as target, AND it must be funded, AND it must know the victim address (fuzzer won't wire this automatically)
- **Invariant functions MUST `returns (bool)`** — Medusa ignores `assert()`-style invariants (see "Medusa Config Pitfalls" section above)
- **Constructor cannot deploy sub-contracts** — use flat single-contract design
- **`bound()` unavailable in src/** — use manual clamping (`if (x > MAX) x = x % MAX + 1`)

### Scribble syntax (learned through 5+ failed attempts)
- `__ret` / `RET` / `_ret` → use **named returns** (`returns (uint256 result)`)
- `{:old expr}` → use **`old(expr)`**
- `#invariant` must be in `///` docstring **directly before** `contract` keyword, NOT inside body
- `#if_updated` does NOT work on public variables (getter conflict) — use `#if_succeeds` on setter
- `#define` only usable in annotations, NOT in Solidity code
- `#ghost` variables: declare at file scope with `/// #ghost uint256 name;`, update inside function with `/// #ghost name += amount;`
- CLI requires: `git init` in project + `--instrumentation-metadata-file .scribble.json` + `--path-remapping "@openzeppelin/contracts/=lib/.../contracts/"` + `--base-path .`

### Semgrep YAML
- Solidity syntax `{value: $AMT}` inside a pattern **breaks the YAML parser** ("mapping values not allowed here")
- Workaround: split such rules into separate YAML files, or avoid `call{value: ...}` patterns

### Semgrep false positives
- Expect ~80% noise on first run (233 findings → ~20% real on real codebases)
- `missing-onlyowner-on-mint` triggers on `onlyVault`/`onlyRole` — broaden `pattern-not`
- `division-before-multiplication` triggers on intentional math (e.g. LogExpMath Taylor series) — review before reporting
- Triage skill > rule-writing skill

