## Simple Contract Quick-Triage (before investing hours)

**If the target contract is <150 lines, standard OZ patterns, no DeFi logic:**

```
LIKELY FINDINGS: LOW/INFO only
  - Overpayment not refunded (user error, not vuln)
  - Owner bypasses limits (by design for team mint)
  - Solc version known bugs (informational)
  - Missing events on state changes (informational)
  
UNLIKELY FINDINGS: HIGH/CRITICAL
  - No complex math → no rounding exploits
  - No external calls → no reentrancy/composability
  - No oracle → no manipulation
  - No flash loan surface → no economic attacks

DECISION: Run Slither + Aderyn + quick manual review (30 min max).
If only LOW/INFO → recommend PIVOT to more complex target.
Do NOT spend hours running Echidna/Medusa/Halmos on 86-line NFT mint.
```

**Confirmed case (UACatsDivision, HackenProof):** 86-line ERC721 mint contract. Ran all 10+ tools. Result: 0 HIGH, 0 MEDIUM, 2 LOW (overpayment + no refund), 2 INFO. Hours spent for findings that won't pay. Should have triaged in 15 minutes and pivoted.

