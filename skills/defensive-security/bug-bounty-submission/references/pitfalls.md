# Pitfalls

## Pitfalls

- **Overclaiming severity** — the #1 credibility killer. A CRITICAL claim that's really HIGH gets downgraded and the triager trusts your future reports less. When in doubt between two levels, the exploitability-conditions test resolves it.
- **⚠️ ZeroShares/ZeroAssets revert checks convert "fund loss" into "DoS"** — Before claiming HIGH/CRITICAL on an inflation/donation attack, TRACE THE FULL DEPOSIT PATH. If the vault's `deposit()` has `if (shares == 0) revert ZeroShares()`, then a victim whose shares round to 0 gets a REVERT, not a loss. The attack degrades from "steal all funds" (HIGH) to "prevent deposits" (DoS/MEDIUM). The attacker can still exploit via rounding (victim deposits > donation amount → gets 1 share instead of proportional amount), but this requires larger victim deposits and is MEDIUM severity. **Always check: does the deposit function revert on zero shares, or silently mint 0?** This single check prevented a severity overclaim in a real Arcadia V2 submission.
- **Submitting without on-chain verification** — claiming a bug from source code alone, when the deployed contract has a mitigation (e.g. virtual shares actually set), gets rejected as invalid. ALWAYS verify the vulnerable condition is live.
- **Wrong category** — routing a DeFi bug into a web-security category. Read the actual dropdown.
- **Non-runnable PoC** — a PoC that doesn't compile or whose tests fail. Run it before attaching.
- **Bundling findings** — one report per bug. Multiple findings = multiple submissions.
- **Vague title** — "Bug in contract" gets triaged slowly. Name the function and the impact.

