# K Framework DIRECT (kompile + kprove) — Verified Working

## K Framework DIRECT (kompile + kprove) — Verified Working

When you need mathematical proof that a property holds for ALL inputs (not just fuzz sampling), and Kontrol CLI is broken (pyk version mismatch is common), use K Framework directly. Verified with K v7.1.337.

```bash
# 1. Write K definition
cat > simple.k << 'EOF'
module SIMPLE
    imports INT
    syntax Int ::= "double" "(" Int ")" [function, total]
    rule double(I) => I +Int I
endmodule
EOF

# 2. Kompile
kompile simple.k --main-module SIMPLE --backend haskell

# 3. Write claims (reachability form — functional claims NOT supported on haskell backend)
cat > simple-spec.k << 'EOF'
requires "simple.k"
module SIMPLE-SPEC
    imports SIMPLE
    claim <k> double(I:Int) => I +Int I ... </k>
endmodule
EOF

# 4. Prove — definition = DEFINITION kompiled dir, NOT spec dir
kprove simple-spec.k --definition ./simple-kompiled
# #Top = PROVEN for ALL inputs · "cannot be rewritten further" = REJECTED (false claim)
```

**Key value:** K **rejects false claims** (verified: `double(I) => I *Int 3` correctly fails). This proves *absence* of bugs, unlike fuzzing which only samples. Use for verifying arithmetic/algebraic properties of contract math (share price formulas, fee calculations, k-invariant algebra).

**Limitations:**
- Reachability claims only (`claim <k> ... </k>`); functional claims fail on haskell backend
- KEVM (full EVM semantics) needs full build from `evm-semantics` source — basic `INT` module works out of the box
- For Solidity-level proofs, the dual-use `test_prove_*` Foundry pattern (above) is more practical

See `smart-contract-audit-tooling` skill's `references/formal-verification-certora-kontrol.md` for the full Certora/Kontrol/K comparison and CVL syntax.