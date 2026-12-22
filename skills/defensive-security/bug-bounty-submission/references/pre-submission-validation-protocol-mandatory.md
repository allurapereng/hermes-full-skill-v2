# Pre-Submission Validation Protocol (MANDATORY)

## Pre-Submission Validation Protocol (MANDATORY)

**User explicitly demands: "sebelum aku submit, validasi semuanya dengan semua sumberdaya dengan hati hati."**

Before submitting ANY finding, run this full validation gauntlet. Do NOT skip steps.

### Step 1: Re-run PoC on fresh fork
```bash
# Confirm data is CURRENT (not stale from hours-old fork)
ETH_RPC_URL="<rpc>" forge test --match-contract <PoCName> -vvv
# ALL tests must PASS. If any fail, the finding may have been fixed.
```

### Step 2: Cross-check against ALL known issues
- Read the bounty page's "Previous Audits" / "Known Issues" section
- Read `KNOWN_ISSUES.md` from the security repo (full text, not just titles)
- For EACH known issue, check keyword overlap with your finding
- Identify the CLOSEST known issue and write an explicit differentiation table
- **Confirmed case:** Spark withdrawal cap finding had 30% duplicate risk vs AAVE-01. The differentiation table (different strategy type, different root cause, ACTUAL vs theoretical) was essential for the report.

### Step 3: Verify docs still say what you claim
```bash
# Re-fetch docs (they may have been updated since you first read them)
curl -sL "https://docs.protocol.com/contract-addresses/" | grep -i "strategy\|aave\|spark"
# If docs were updated to match on-chain → your "undisclosed" claim is invalid
```

### Step 4: Counter-argument analysis
Write out EVERY possible rejection reason and your counter:
```
Counter 1: "Duplicate of X" → Differentiation: [specific technical difference]
Counter 2: "By design / authorized role" → Counter: [why impact still matters]
Counter 3: "Mitigated by Y" → Counter: [why mitigation is insufficient]
Counter 4: "Temporary / self-resolving" → Counter: [why delay is unacceptable]
Counter 5: "Users can check Z" → Counter: [why Z doesn't eliminate the issue]
```
If you can't counter 3+ of these, the finding is too weak to submit.

### Step 5: Severity honesty check
- Map to the platform's EXACT severity definitions (read them from the bounty page)
- If the finding requires a bank run / simultaneous action → NOT CRITICAL
- If funds exist but are illiquid → MEDIUM, not HIGH (no direct loss)
- If `canDivest()` / `maxDivestable()` correctly warn users → reduces severity
- **Never overclaim.** A MEDIUM submitted as HIGH gets downgraded AND damages credibility.

### Step 6: "Stronger finding" decision
If the finding is MEDIUM with >25% duplicate risk, ask: "Is there a stronger finding I haven't explored?"
- Check: have I read ALL strategy/vault source code? (not just the protocol's own contracts)
- Check: have I probed external integrations (vaults, oracles, bridges) for their own bugs?
- Check: have I tested cross-contract state consistency on-chain?
- User preference (confirmed): **"lebih kuat dulu"** — pivot to find stronger findings rather than submitting weak MEDIUM with high dup risk.

