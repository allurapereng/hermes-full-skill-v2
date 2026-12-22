## CRITICAL: Fuzzer Limitations (Medusa + Echidna)

**Fuzzers CANNOT catch these bug classes** — verified through multiple failed attempts:

- **Reentrancy** — senders are EOAs (0x10000 etc.), no `receive()`/`fallback()`, can't re-enter
- **Flash loan attacks** — needs specific multi-step sequence, fuzzer is random
- **Oracle manipulation** — needs price setup, fuzzer doesn't model markets
- **Governance attacks** — needs voting power accumulation
- **Cross-protocol composability** — needs multi-contract wiring
- **Access control bypass** — needs specific caller identity

**Fuzzers ARE good at:**
- Arithmetic bugs (overflow, rounding, div-before-mul)
- Invariant violations (solvency, conservation, k-invariant)
- State machine errors (invalid transitions)
- Boundary conditions (0, max, empty)
- Missing input validation

**Implication:** Reentrancy, flash loans, oracle manipulation MUST be found by manual review. Don't trust a clean fuzz run as evidence of safety.

