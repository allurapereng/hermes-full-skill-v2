# Formal Verification: Certora Prover + Kontrol (K-Framework)

## Certora Prover

### Install
```bash
pip3 install certora-cli   # v8.18.0+
apt-get install -y openjdk-21-jre-headless  # needed for local typechecking
export CERTORAKEY=<key>    # free signup: https://www.certora.com/signup
```

### CVL Spec Structure
```
methods {}          → declare function signatures (envfree = no msg.sender dep)
ghost {}            → track cumulative state across txs (init_state axiom)
hook Sstore {}      → update ghosts on storage writes
invariant {}        → must hold in EVERY reachable state
rule {}             → properties across function calls
mathint             → arbitrary precision (avoids overflow in intermediate calcs)
```

### Key CVL Syntax
```cvl
methods {
    function totalAssets() external returns (uint256) envfree;
    function shares(address) external returns (uint256) envfree;
}

ghost uint256 ghostCumulativeDeposits {
    init_state axiom ghostCumulativeDeposits == 0;
}

invariant feeBounded()
    feeBps() <= 1000;

invariant userSharesBounded(address user)
    shares(user) <= totalShares();

rule depositIncreasesShares(env e, uint256 amount) {
    require amount > 0;
    uint256 sharesBefore = totalShares();
    deposit(e, amount);
    assert totalShares() > sharesBefore, "Shares must increase";
}

// Universal quantification over ALL function calls:
rule noSharesExceedTotal(method f, env e, calldataarg args) {
    address user;
    require shares(user) <= totalShares();
    f(e, args);
    assert shares(user) <= totalShares(), "Invariant violated";
}
```

### Critical CVL Pitfalls (all learned through typechecker errors)
- `uint256 a - b` → typechecker error if underflow possible. Use `mathint` for intermediate subtraction.
- `type(uint128).max` → **NOT valid CVL**. Use the literal: `340282366920938463463374607431768211455`.
- `envfree` only for view/pure functions with no msg.sender/value dependency.
- `preserved with (env e)` required for invariants needing induction (require invariant holds BEFORE call).
- Public mapping `shares` generates getter `shares(address)` — declare in methods block.
- Public state vars (e.g. `uint256 public totalAssets`) generate getters — declare in methods block as `function totalAssets() external returns (uint256) envfree;`.
- Use `--compilation_steps_only` to typecheck locally before cloud submission.
- `.conf` file is required — passing `.spec` directly as a file arg fails ("files must end with .sol/.vy/.json/.conf").
- Java 21+ required for local typechecking (`apt-get install -y openjdk-21-jre-headless`).

### Execution
```bash
# .conf file format (NOT passing .spec directly as file arg)
cat > certora.conf << 'EOF'
{
  "files": ["src/MyContract.sol"],
  "verify": "MyContract:specs/MySpec.spec",
  "optimistic_loop": true,
  "loop_iter": 3
}
EOF
certoraRun certora.conf --compilation_steps_only  # local typecheck
certoraRun certora.conf                            # cloud execution (needs CERTORAKEY)
```

## Kontrol (K-Framework)

### What it does
- Formal verification using KEVM (complete EVM semantics)
- Proofs written as **Solidity test functions** (no new language!)
- Local execution (no cloud/API key)
- Slower than Certora but catches EVM-level edge cases

### Install (requires K Framework)
```bash
# K Framework .deb (Ubuntu noble/jammy):
curl -sL "https://github.com/runtimeverification/k/releases/download/v7.1.337/kframework_7.1.337_amd64_ubuntu_noble.deb" -o /tmp/k.deb
dpkg -i /tmp/k.deb && apt-get install -f -y
kompile --version  # K version: v7.1.337

# Kontrol from source (pip package is yanked/alpha only):
git clone --depth 1 https://github.com/runtimeverification/kontrol.git
cd kontrol && pip3 install --no-deps -e .

# CRITICAL dependency: kontrol needs kevm-pyk (NOT pip pyk)
# pip pyk 0.1.779 lacks pyk.cli.pyk.parse_toml_args → ImportError
pip3 install "kevm-pyk @ git+https://github.com/runtimeverification/evm-semantics.git@v1.0.921#subdirectory=kevm-pyk"
# Full build alternative: kdist build -j2 "kontrol.*" (30-60 min)
```

**Install reality (verified):** K Framework .deb installs `kompile` binary successfully. Kontrol pip installs but CLI fails on `pyk.cli.pyk.parse_toml_args` import. The kevm-pyk install above may timeout on slow connections. **Workaround:** write proofs as `test_prove_*` Foundry tests — they run as fuzz tests immediately and are ready for `kontrol prove` once the full K stack is built.

### Kontrol Proof Style (Solidity-based)
```solidity
// Written as Foundry tests — run with `kontrol prove` or `forge test`
// Use bound() not vm.assume() for multi-param proofs (see below)
function test_prove_depositProportional(uint256 amount) public {
    amount = bound(amount, 1, type(uint128).max);
    uint256 minted = vault.deposit(amount);
    assert(minted == amount);  // first deposit: 1:1
}

function test_prove_accountingIntegrity(uint256 d1, uint256 d2, uint256 wd) public {
    d1 = bound(d1, 1, type(uint64).max);
    d2 = bound(d2, 1, type(uint64).max);
    wd = bound(wd, 1, d1);
    // ... multi-user deposit/withdraw ...
    assert(vault.totalShares() == vault.shares(user1) + vault.shares(user2));
}
```

- Prefix: `prove_` for Kontrol, `test_prove_` for dual Foundry compatibility
- Kontrol explores ALL satisfying values via KEVM (mathematical proof)
- Foundry runs as fuzz test (probabilistic, 256 runs default)

### CRITICAL: `bound()` vs `vm.assume()` in proofs
`vm.assume()` with tight ranges on multi-param functions causes **>65536 rejections** → test fails with "rejected too many inputs". Use `bound()` instead:
```solidity
// BAD: 4 params × tight ranges → 99%+ rejection rate
vm.assume(usdc >= 1e20 && usdc <= 1e24);
vm.assume(asset >= 1e20 && asset <= 1e24);
vm.assume(margin >= 1e18 && margin <= 1e20);
vm.assume(lev >= 1 && lev <= 5);

// GOOD: bound() maps ANY input to valid range → 100% hit rate
usdc = bound(usdc, 1e20, 1e24);
asset = bound(asset, 1e20, 1e24);
margin = bound(margin, 1e18, 1e20);
lev = bound(lev, 1, 5);
```
Rule of thumb: `vm.assume()` OK for 1-2 params with wide ranges. `bound()` for 3+ params or tight ranges.

### Certora vs Kontrol Decision Matrix
| Use Certora when | Use Kontrol when |
|---|---|
| Protocol-level invariants (solvency, access) | EVM-level precision (gas, opcodes, memory) |
| Fast iteration needed (cloud) | No cloud dependency wanted |
| Team already uses Certora | Reusing existing Foundry tests |
| High-level logic properties | Low-level EVM behavior properties |

### Cross-Validation Strategy
1. Write Certora invariants for solvency + access control
2. Write Kontrol proofs for EVM edge cases (rounding, overflow)
3. If Certora SAFE + Kontrol SAFE → high confidence
4. If Certora SAFE + Kontrol FAILS → EVM-level bug abstraction missed

## K Framework DIRECT (kompile + kprove) — No Kontrol CLI Needed

When Kontrol CLI is broken (pyk version mismatch), use K Framework directly. Verified working with K v7.1.337.

### Workflow
```bash
# 1. Write a K definition (.k file)
cat > simple.k << 'EOF'
module SIMPLE
    imports INT
    syntax Int ::= "double" "(" Int ")" [function, total]
    rule double(I) => I +Int I
    syntax Int ::= "triple" "(" Int ")" [function, total]
    rule triple(I) => double(I) +Int I
endmodule
EOF

# 2. Kompile (haskell backend)
kompile simple.k --main-module SIMPLE --backend haskell
# → creates simple-kompiled/ with compiled.bin

# 3. Write claims (spec file)
cat > simple-spec.k << 'EOF'
requires "simple.k"
module SIMPLE-SPEC
    imports SIMPLE
    claim <k> double(I:Int) => I +Int I ... </k>
    claim <k> triple(I:Int) => I +Int I +Int I ... </k>
    claim <k> double(double(I:Int)) => I *Int 4 ... </k>
endmodule
EOF

# 4. Prove (definition = the DEFINITION kompiled dir, NOT the spec)
kprove simple-spec.k --definition ./simple-kompiled
# → #Top = ALL PROVEN
# → Error + "cannot be rewritten further" = CLAIM REJECTED (FALSE)
```

### Critical K Pitfalls (all verified)
- **Reachability claims only:** `claim <k> expr => result ... </k>` works. Functional claims (`claim f(I) => ...` without `<k>` cell) fail with "Functional claims not yet supported" on haskell backend.
- **`--definition` path:** Points to the DEFINITION kompiled dir (e.g. `./simple-kompiled`), NOT the spec kompiled dir. The spec kompiled dir lacks `compiled.bin`.
- **`#Top` = proven.** Any error output = claim failed/rejected.
- **K REJECTS false claims** (verified: `claim <k> double(I:Int) => I *Int 3 ... </k>` correctly fails with "cannot be rewritten further"). This is the key differentiator from fuzzing — K proves absence of bugs, not just random testing.
- **Symbolic variables:** `I:Int` = ANY integer. K proves for ALL values simultaneously.
- **KEVM (EVM semantics):** Needs `plugin/krypto.md` which isn't bundled with the .deb. The KEVM literate K source files are at `kevm-pyk/src/kevm_pyk/kproj/evm-semantics/` in the `runtimeverification/evm-semantics` repo (clone it). `kompile evm.md --main-module EVM --backend haskell` fails with "Could not find file: plugin/krypto.md" until the full KEVM build is done (`make` in the repo root, or `kup install kevm`). The `.md` files in that directory ARE the K definitions (literate K format). Basic K with `imports INT` works out of the box for arithmetic proofs.

### K vs Certora vs Kontrol (updated)
```
Aspect          K Direct    Certora     Kontrol CLI
────────────────────────────────────────────────────
Language        K syntax    CVL         Solidity
EVM model       KEVM*       Abstract    KEVM
Execution       Local       Cloud       Local
API key         NO          YES         NO
Setup           ✅ Easy     ✅ Easy     ❌ Hard (pyk)
Status          ✅ Proven   ✅ Proven   ⚠️ CLI broken
Best for        EVM proofs  Protocol    Foundry reuse
                + disprove  invariants
```
*KEVM requires full build; basic K (INT module) works out of the box.

### When to Use K Direct
- Kontrol CLI is broken (pyk version mismatch — common)
- Need to PROVE a property holds for ALL inputs (not just fuzz)
- Need to DISPROVE a false claim (K rejects, fuzzing might not find counterexample)
- No API key available (Certora needs one)
- Verifying arithmetic/algebraic properties of contract math
