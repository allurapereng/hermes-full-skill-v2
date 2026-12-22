# 3. Audit Techniques

## 3. Audit Techniques

### Unified 7-Firm Framework
See `references/unified-audit-framework.md` — the complete 7-step process combining
Halborn (recon) → ToB (tooling) → Spearbit (independent review + collision) →
Sherlock (economic modeling) → Quantstamp (formal verification) → Hacken (pattern
matching). Use this sequence on every audit target.

### 8-Firm Deep Dive + Red Team Methodology
See `references/audit-firms-red-team.md` — comparative analysis of all 8 major audit
firms (CD, ToB, Spearbit/Cantina, Cyfrin, Sherlock, Hacken, Quantstamp, Halborn),
the updated 8-step IRONCLAW pipeline, Halborn-style red team practice (6 attack paths
on Monetrix), and Q2 2026 attack trend data from Quantstamp Security Beat.

### Solodit Vulnerability Database + Attack Pattern Checklists
See `references/solodit-attack-patterns.md` — how to use Solodit (52,697 findings from
all audit firms) for pre-audit pattern research, plus per-protocol-type checklists
(lending, DEX/AMM, vault/ERC4626, bridge) built from real findings.

### Consensys Diligence Methodology (Step 0 — Security Specification)
**ALWAYS do this BEFORE reading code.** See `references/consensys-diligence-methodology.md` for full details.

```
Step 0: Define Actors + Trust Model + Invariants + State Machine
Step 1: Scribble annotations → Echidna fuzz (50K+, assertion mode)
Step 2: Mythril symbolic execution (pure math, access control)
Step 3: State machine mapping → per-transition verification
Step 4: Economic lifecycle (value enters/exits, fee enforcement)
Step 5: Write findings in CD report format (8 sections + limitations)
```

**Key lesson from 5 CD reports:** State machine analysis found 2 CRITICAL in Lido V3 that tools/fuzzing missed. Fix review found ANOTHER Critical in Denaria (regression from a fix). Always re-audit fixes.

### Black-box on-chain audit (closed-source protocols)

When source is unavailable (private GitHub, no Etherscan API key), reconstruct architecture via on-chain probing:

**Step 1: Extract selectors from bytecode**
```bash
cast code $IMPL --rpc-url $RPC > /tmp/bytecode.txt
python3 -c "
with open('/tmp/bytecode.txt') as f: bc = f.read().strip()[2:]
sels = set(); i = 0
while i < len(bc) - 9:
    if bc[i:i+2] == '63': sels.add('0x' + bc[i+2:i+10]); i += 10
    else: i += 2
for s in sorted(sels): print(s)
"
```
**Pitfall:** Some extracted "selectors" are ASCII text fragments (e.g., `0x65000000` = "e\x00\x00\x00"). Filter by probing — real functions return data or revert with error codes, false positives revert with `0x`.

**Step 2: Lookup on 4byte.directory**
```bash
curl -s "https://www.4byte.directory/api/v1/signatures/?hex_signature=$sel"
```
**Pitfall:** 4byte returns COLLISIONS — cross-reference with known patterns (e.g., `0x06fdde03` = `name()`).

**Step 3: Probe functions + decode values**
```bash
cast call $CONTRACT "$selector" --rpc-url $RPC  # no-arg views
# Decode: values 1e9-2e9 = timestamps, values ~1e18 = token amounts/rates
```

**Step 4: Identify token type (determines attack class)**
| Token type | Inflation attack? | Key risk |
|-----------|-------------------|----------|
| Share-based rebasing (stETH, eETH) | No | Oracle rate manipulation |
| ERC4626 with virtual shares | No | Virtual shares = 0? |
| ERC4626 without virtual shares | YES | Donation attack |
| Plain mintable ERC20 (rsETH) | N/A | Mint access control |

**Step 5: Map architecture via storage + related contracts**
```bash
for i in $(seq 0 20); do cast storage $CONTRACT $i --rpc-url $RPC; done
cast call $CONTRACT "lrtConfig()(address)" --rpc-url $RPC  # find related contracts
```

**Limitations:** Can identify attack surface but CANNOT confirm bugs. Cannot verify internal logic, reentrancy, or rounding. Useful for triage, insufficient for submission.

### Standard bytecode analysis
- Look for known proxy, Ownable, ERC20 patterns
- `NotImplementedError(bytes4)` on ALL function calls = function whitelist/router pattern
- **Check contract is actually a contract:** `cast code <ADDR> --rpc-url <RPC> | wc -c` — if < 10 bytes, it's an EOA
- **Proxy detection**: standard EIP-1967, UUPS, Beacon; also PUSH20 + DELEGATECALL pattern
- **Cross-chain check**: same address on different chains may have different implementations

### V3 Swap Callback Selectors
**Full reference:** `references/oracle-poc-v3-swap.md` — contains the complete swap parameter table, callback code, error hex codes, and pool token order check.

```
Standard Uniswap V3:     uniswapV3SwapCallback  → 0xfa461e33
PancakeSwap V3:          pancakeV3SwapCallback → 0x23a69e75
QuickSwap / Forks:       may use one of above, OR a custom selector
```
**Verify** callback selector in pool bytecode before expecting compatibility:
```bash
# Check if pool's bytecode contains a known callback selector
cast code <POOL_ADDR> --rpc-url <RPC> | grep -c "fa461e33"
cast code <POOL_ADDR> --rpc-url <RPC> | grep -c "23a69e75"
# Neither present → pool likely uses a custom callback OR is not V3-compatible
```

### Foundry fork testing
```solidity
function setUp() public {
    vm.createSelectFork("base", <BLOCK_NUMBER>);
}
function test_access_control() public {
    vm.prank(address(0x1234));
    vm.expectRevert();
    vulnerableContract.sensitiveFunction();
}
```

**Fork testing pitfalls (from Kelp DAO + EigenLayer PoCs):**
- **stETH/rebasing tokens break `deal()`** — stETH uses Aragon proxy + share-based rebasing. `deal(STETH, addr, amount)` fails with `checked_write` error. Workaround: test rate computation via view calls (`getRsETHAmountToMint()`) instead of simulating full deposit. Or use `vm.store()` to write shares directly (requires knowing exact storage slot).
- **Rate linearity has rounding** — `getRsETHAmountToMint(1 ETH) * 100 != getRsETHAmountToMint(100 ETH)` due to `mulDiv` rounding. Don't `assertEq` — use tolerance: `assertTrue(r100 > r1*100 - 100 && r100 < r1*100 + 100)`.
- **Unicode in Solidity strings** — `→` in `emit log_named_string("1 stETH → rsETH")` causes compile error. Use ASCII `->`.
- **`view` functions can't `emit`** — test functions using `emit log_named_*` must NOT be declared `view`.
- **Address checksum** — Solidity 0.8+ enforces EIP-55. Use `cast to-checksum-address <addr>` to fix.
- **Centralization risk ≠ exploitable bug** — Findings like "rate setter is 2/4 multisig without timelock" are DESIGN CHOICES. Bounty platforms reject as "informational / by design / oracle is trusted." Only submit if you can prove a permissionless exploit path (call X → profit Y). Architecture tracing is useful for risk reports, NOT bounty submissions.

### Slither
```bash
pip3 install slither-analyzer
slither /path/to/contracts/ --print human-summary
```

### Halmos (Symbolic Verification)
```bash
pip install halmos
# Run symbolic tests (check_* and invariant_* prefix functions)
halmos --contract MyTest --solver z3 --solver-timeout-assertion 10000
```
- Proves properties for ALL possible inputs (not random sampling like fuzz)
- `vm.expectRevert()` NOT supported — workaround: call function then `assert(false)`; "all paths reverted" = property proven
- Best for: arithmetic invariants, access control proofs, conservation laws
- Combine with Echidna (stateful sequences) for full coverage

### Echidna (Property-Based Fuzzing)
```bash
echidna Contract.sol --contract Harness --test-mode assertion --test-limit 100000
```
**Stateful harness pattern (proven in session — 100K+ runs):**
```solidity
contract VaultFuzz {
    Vault vault;
    address actor1 = address(0xA1);
    constructor() { vault = new Vault(); }
    
    function fuzz_deposit(uint256 amt) public {
        amt = (amt % 1000 ether) + 1;  // ALWAYS bound inputs
        vm_prank(actor1);
        vault.deposit(amt);
    }
    
    function fuzz_donate(uint256 amt) public {
        amt = (amt % 10000 ether) + 1;
        vault.donate(amt);
    }
    
    // INVARIANT: must hold after ANY sequence of operations
    function echidna_solvency() public view returns (bool) {
        return vault.totalAssets() >= vault.totalSupply() || vault.totalSupply() == 0;
    }
    
    function vm_prank(address) internal {} // stub — echidna has no vm
}
```
- Stateless = each call independent; stateful = tests SEQUENCES (deposit→donate→withdraw)
- Echidna does NOT support `vm.prank`/`vm.deal` — use harness with actor addresses
- Corpus saved for regression testing

### Mythril (Bytecode Analysis)
```bash
# OFFLINE WORKFLOW (RPC is finicky — download bytecode first):
cast code 0x... --rpc-url https://mainnet.base.org > /tmp/bytecode.txt
python3 -m mythril analyze -f /tmp/bytecode.txt --bin-runtime \
  --execution-timeout 90 --max-depth 8 -t 2
```
- `--rpc` flag format is `HOST:PORT` (NOT a URL) — easier to go offline
- HIGH false positive rate — must manually triage EVERY finding
- Best for: unverified contracts, bytecode verification, low-level bugs

### Scribble (Annotation-Based Fuzzing)

**Full workflow (proven end-to-end):**
```bash
# 1. Setup (git init REQUIRED for metadata detection)
mkdir scribble-test && cd scribble-test && git init
forge init --force --no-git
forge install OpenZeppelin/openzeppelin-contracts --no-git
echo "@openzeppelin/contracts/=lib/openzeppelin-contracts/contracts/" > remappings.txt

# 2. Instrument (all three flags are REQUIRED)
npx scribble src/MyContract.sol --arm \
  --instrumentation-metadata-file .scribble.json \
  --path-remapping "@openzeppelin/contracts/=lib/openzeppelin-contracts/contracts/" \
  --base-path .

# 3. Compile + fuzz
forge build
echidna src/MyContract.sol --contract MyHarness --test-mode assertion --test-limit 50000
```

**Annotation syntax (learned from 5 failed attempts — DO NOT deviate):**
```solidity
// ✅ CORRECT — named returns + old() + semicolons:
/// #if_succeeds result == uint64(old(evm6dp) * 100);
function usdcEvmToL1Wei(uint256 evm6dp) external pure returns (uint64 result) {
    result = TokenMath.usdcEvmToL1Wei(evm6dp);
}

/// #if_succeeds old(decimals) == 0 ==> result == uint64(old(amount));
function convert(uint256 amount, int8 decimals) external pure returns (uint64 result) {
    result = Lib.convert(amount, decimals);
}

// ❌ ALL WRONG — each of these fails with a different error:
/// #if_succeeds __ret == old(x) * 100;     // "Unknown identifier __ret"
/// #if_succeeds RET == old(x) * 100;        // "Unknown identifier RET"
/// #if_succeeds _ret == old(x) * 100;       // "Unknown identifier _ret"
/// #if_succeeds {:old x} * 100;             // "Expected ... but { found"
/// #if_succeeds result == old(x) * 100      // missing semicolon → parse error
// Anonymous returns also fail: returns (uint64) → "Unknown identifier"
```

**Key rules:**
- Return variables MUST be named: `returns (uint256 result)` not `returns (uint256)`
- Use the named return variable in annotations: `result == ...`
- `old(expr)` captures pre-call value (NOT `{:old expr}`)
- Implication: `==>` (e.g., `old(x) == 0 ==> result == 0`)
- Every annotation ends with semicolon
- `--instrumentation-metadata-file` is REQUIRED (auto-detection fails even with git init)
- `--path-remapping` passes solc remappings (NOT `--compiler-config` — that flag doesn't exist)
- Scribble inlines ALL imports into one file (output is large but self-contained)
- Instrumented code changes `pure`/`view` to stateful (adds storage for old values)
- Libraries can't be annotated directly — create a Harness contract with external wrappers

**Advanced annotations (verified hands-on):**
```solidity
// CONTRACT INVARIANTS — checked before/after EVERY transaction
// MUST be in /// docstring directly BEFORE `contract` keyword (NOT inside body!)
/// #invariant feeBps <= 1000;
/// #invariant totalAssets >= totalShares || totalShares == 0;
contract MyVault { ... }

// ASSERT — mid-function checkpoint (place before a statement)
/// #assert assetsOut <= totalAssets;
totalAssets -= assetsOut;

// DEFINE — reusable annotation expressions (NOT usable in Solidity code!)
/// #define wad_mul(uint a, uint b) uint = (a * b) / 1e18;

// #if_updated — NOT supported on public vars (getter conflict)
// Use #if_succeeds on setter functions instead
```

### Tool Pipeline (Optimized Order)
```
Step 1: Slither (5 min)     → triage, low-hanging fruit
Step 2: Z3 (seconds)        → quick proofs, overflow detection, counterexamples
Step 3: Manual Review (hrs) → logic, economics, cross-contract
Step 4: Echidna (1-2 hrs)   → invariants from manual review, 100K+ runs
Step 5: Halmos (30-60 min)  → prove access control + arithmetic
Step 6: Mythril (30-60 min) → bytecode-level, unverified contracts
Step 7: Scribble (optional)  → annotation-based specification testing
Step 8: CodeQL (minutes)    → taint-flow on Python/JS audit scripts (NOT Solidity)
```

### Tool Coverage Matrix
```
                    Slither  Z3    Echidna  Halmos  Mythril  Coq   CodeQL  Manual
Reentrancy            ✅      —      ⚠️       ❌      ✅      —      —       ✅
Access control        ✅      ✅     ⚠️       ✅      ⚠️      ✅     —       ✅
Integer overflow      ✅      ✅     ✅       ✅      ✅      ✅     —       ✅
Logic errors          ❌      —      ⚠️       ❌      ❌      —      —       ✅
Economic attacks      ❌      ✅     ✅       ❌      ❌      ✅     —       ✅
Oracle manipulation   ❌      —      ❌       ❌      ❌      —      —       ✅
Cross-contract        ❌      —      ⚠️       ❌      ⚠️      —      —       ✅
Taint-flow (scripts)  —      —      —        —       —       —      ✅      —
```

**Z3** (step 2): fastest formal tool — negate-to-prove pattern gives counterexamples in seconds. Use BitVec(256) for EVM-exact overflow detection. See `smart-contract-audit-tooling` skill's `references/z3-coq-codeql.md`.
**CodeQL** (step 8): NO Solidity support. Use for auditing Python/JS audit scripts and web apps. Detects command injection, SQL injection, path traversal, unsafe deserialization via taint-flow tracking.

See `references/security-tools-execution.md` for full execution logs and custom Slither detector code.

### Layered Deep Audit (Don't Stop at "No Bug Found")

**User correction (3x in one session):** "kau ni malas ya" / "masih bisa dalam lagi" — the agent concluded "no bug" too early after surface-level analysis. Real bugs hide in deeper layers.

**MANDATORY: Line-by-line review of EVERY file.** User explicitly requires this for accuracy ("harus line by line untuk kedepannya, supaya menambah akurasi"). No grep/skim shortcuts. No "baca nanti" or "skip dulu". Every file, every line, read in full BEFORE declaring audit complete. Track progress explicitly: list every file with line count and ✅/❌ status, and do not report "audit complete" until all files show ✅. This is non-negotiable — it is what separates firm-grade audits from surface scans.

**Mandatory depth layers (do ALL before concluding):**
```
Layer 1: Source code read + Slither/Semgrep/custom detectors
Layer 2: Fork tests on ALL chains in scope (state dump + invariants)
Layer 3: Docs-vs-onchain divergence check (addresses match? strategy types match?)
Layer 4: External dependency analysis (vaults, oracles, bridges — their limits/caps)
Layer 5: Cross-contract interaction (what if A calls B during C's callback?)
Layer 6: Strategy/vault type identification (probe function signatures on-chain)
Layer 7: Withdrawal limit analysis (maxWithdraw vs full position for every external vault)
Layer 8: Access control matrix (who can call what, under what conditions, on which chain)
Layer 9: Pricing math fuzz (50K+ runs with REALISTIC bounds)
Layer 10: Marketplace/signature analysis (EIP-712 domain, nonce, cross-chain replay)
```

**Key lesson from Flying Tulip bounty #248:**
- Layers 1-2 found 0 bugs (code is well-written, all invariants pass)
- Layer 3 found the REAL bug: docs listed AaveStrategy addresses but on-chain had Spark Savings ERC4626 vaults with withdrawal limits locking 35-48% of collateral
- The bug was NOT in the code — it was in the DEPLOYMENT STATE diverging from documentation
- This pattern (docs-vs-onchain divergence) is invisible to Slither, Semgrep, Echidna, and manual code review
- Only found by: reading docs addresses → comparing to on-chain `strategies(i)` → probing the replacement contract type → checking `maxWithdraw()` vs full position

**"Use ALL resources" means:**
- Every chain in scope gets a fork test
- Every deployed contract gets probed (not just "interesting" ones)
- Every external dependency (vault, oracle, bridge) gets its limits checked
- Every docs-listed address gets verified against on-chain reality
- Don't conclude "no bug" until Layer 10 is complete

See `references/layered-deep-audit-case-study.md` for the full Flying Tulip case study.

### V1→V2 Regression Audit Pattern
**When a protocol releases V2, diff against V1 for removed protections:**
```bash
git clone --depth 1 https://github.com/protocol/v1-repo
git clone --depth 1 https://github.com/protocol/v2-repo
# Search for removed require() checks, removed modifiers, changed formulas
diff <(grep -n "require\|revert\|modifier" v1/src/Pool.sol) <(grep -n "require\|revert\|modifier" v2/src/Pool.sol)
```
**Common regressions:**
- V1 threshold check removed, replaced by "virtual shares" that are deployed as 0
- V1 explicit health check removed, replaced by trust in external contract callback
- V1 reentrancy guard removed, replaced by "CEI is sufficient" comment
- V1 access control simplified (multi-sig → single owner)

