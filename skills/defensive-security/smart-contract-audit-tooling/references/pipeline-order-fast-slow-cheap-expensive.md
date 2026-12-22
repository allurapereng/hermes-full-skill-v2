# Pipeline Order (fast → slow, cheap → expensive)

## Pipeline Order (fast → slow, cheap → expensive)

```
1. Semgrep      (seconds)   — pattern matching, custom rules
2. Slither      (minutes)   — built-in Solidity detectors
3. Aderyn       (minutes)   — Cyfrin's Rust analyzer (88 detectors vs Slither ~30)
4. Medusa       (minutes)   — coverage-guided fuzzer (preferred over Echidna)
5. Echidna      (minutes)   — cross-validation, same test format as Medusa
6. Scribble     (variable)  — runtime verification annotations + instrument
7. Z3           (seconds)   — SMT solver: overflow detection, counterexamples, quick proofs
8. Mythril      (hours)     — symbolic execution on critical paths + bytecode disassembly
9. Halmos       (hours)     — formal proofs for specific properties
10. Certora     (hours)     — mathematical proofs via CVL (cloud, free API key)
11. Coq         (hours)     — interactive theorem prover (manual proofs, mathematical certainty)
12. Kontrol     (hours)     — K-Framework EVM-exact proofs (local, Solidity-based)
13. K Framework (hours)     — kompile+kprove directly (no Kontrol CLI needed, local)
14. CodeQL      (minutes)   — taint-flow analysis for Python/JS/Java audit scripts (NO Solidity)
```

Run 1-3 on every codebase. Run 4+5 for any audit. Run 6-9 for critical invariants. Run 10-13 for >$100M TVL protocols or when mathematical certainty is needed. Run 14 on audit tooling/scripts (not Solidity). For deployed contracts without source, use Mythril bytecode disassembly (step 8) — see `references/bytecode-analysis-and-mev.md`.

**Z3** is the fastest formal tool — use it FIRST for quick proofs and overflow detection before heavier tools. **Certora** proves properties for ALL inputs (mathematical). **Coq** gives library-grade certainty but requires manual proof construction. **Kontrol** models exact EVM semantics (catches EVM-level edge cases Certora's abstraction may miss). **CodeQL** has NO Solidity support — use Semgrep/Slither for Solidity, CodeQL for Python/JS audit scripts. Cross-validate: if Certora says SAFE but Kontrol finds an issue, it's an EVM-level bug the abstraction missed. See `references/formal-verification-certora-kontrol.md` for CVL syntax, setup, and comparison. See `references/z3-coq-codeql.md` for Z3/Coq/CodeQL workflows and pitfalls.

