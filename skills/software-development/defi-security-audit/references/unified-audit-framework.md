# Unified 7-Firm Audit Framework

Synthesis of 7 top audit firms' specializations into one repeatable process.
Use this sequence on every audit target instead of ad-hoc code reading.

## Step Ownership

| Step | Firm | What to do |
|------|------|-----------|
| 1. Recon | Halborn | Map FULL attack surface (contracts + infra + admin keys + frontend) |
| 2. Automated scan | Trail of Bits | Slither + Echidna + Halmos (triage only, NOT final findings) |
| 3A. Architecture | Spearbit | Independent pass: constructor, inheritance, access matrix, trust boundaries |
| 3B. Function-by-function | Spearbit | 25 questions per external function (ACCESS/INPUT/STATE/EXTERNAL/MATH × 5) |
| 3C. Economic modeling | Sherlock | "TVL=$X, attacker capital=$Y, can they extract >$Y?" with concrete numbers |
| 3D. Dependencies | Quantstamp | Oracle/DEX/token/bridge trust analysis |
| 3E. Collision | Spearbit | Cross-validate findings from 3A-3D, combine complementary findings |
| 4. Pattern matching | Hacken | Sweep against known-vuln database (26-item checklist) |
| 5. Formal verification | Quantstamp | Halmos prove/disprove for 3-5 critical functions |
| 6. Report | Industry std | PoC + concrete impact + fix (see bug-bounty-submission skill) |
| 7. Fix review | Trail of Bits | Re-test + attack variants + regression check |

## Key Principles

1. **Process, not profiles.** The value is the SEQUENCE, not knowing firm names.
2. **Combine specializations.** Each firm is best at one phase; use all.
3. **Economic modeling is mandatory (3C).** A finding without profit math is incomplete.
4. **Define invariants BEFORE reading logic (Step 1).** Write solvency/access/
   conservation/monotonic invariants first, then try to violate them.
5. **Independent → Collision (Spearbit).** Review passes independently, then
   cross-validate. Prevents anchoring bias.

## The 25 Questions Per Function (Step 3B)

**ACCESS (5):**
1. Who can call? 2. Modifier protection? 3. Callable via delegatecall?
4. Callable from contract (not EOA)? 5. Reentrancy guard present?

**INPUT (5):**
6. amount=0 → what? 7. amount=max uint → overflow? 8. address=0 → burn/stuck?
9. Array length mismatch → revert? 10. Empty bytes → handled?

**STATE (5):**
11. State update BEFORE external call? (CEI) 12. Callable 2× in 1 tx?
13. State transition valid? 14. Race condition? 15. Lazy update → stale state?

**EXTERNAL (5):**
16. Return value checked? 17. Target can revert → DoS? 18. Target can re-enter?
19. Target can be malicious? 20. Gas forwarded correctly?

**MATH (5):**
21. Rounding favors protocol or user? 22. Division before multiplication?
23. Precision loss in conversion? 24. Fixed-point decimals consistent?
25. mulDiv vs sequential mul/div?

## Firm Pricing Reference (2026)

| Firm | Price | Speed | Specialty |
|------|-------|-------|-----------|
| Trail of Bits | $200-500K | 3-6mo | Research + own tools (Slither/Echidna/Manticore) |
| Spearbit | $100-300K | 2-4mo | Senior-only, independent→collision |
| Cyfrin | $30-150K | 1-2mo | Aderyn + education + video reports |
| Sherlock | Variable | 1-2wk | Insurance model + open contests |
| Quantstamp | $50-200K | 1-3mo | Formal verification + multi-chain |
| Halborn | $50-300K | 1-3mo | Full-stack (infra + contracts + pentest) |
| Hacken | $20-100K | 2-4wk | HackenProof platform + accessible pricing |

## The Audit Mindset

```
Junior:  "Is this code correct?"
Senior:  "How can I break this?"
Elite:   "How can I PROFIT from this?"
```

3 questions per function: WHO can call? WHAT if weird inputs? HOW to profit?
