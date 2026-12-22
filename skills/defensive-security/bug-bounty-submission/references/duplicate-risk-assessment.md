# Duplicate Risk Assessment

## Duplicate Risk Assessment

Before investing time in a full report + PoC, assess duplicate probability:

**HIGH duplicate risk (40-60%):**
- Well-known patterns (ERC4626 inflation, reentrancy, access control)
- Protocol live 3+ years with multiple audits
- Public source code with obvious diff from prior version
- 50+ submissions already on the program

**LOW duplicate risk (10-20%):**
- Novel cross-contract composability bugs
- Protocol deployed < 3 months
- Recent upgrade/migration that changed invariants
- Logic errors specific to the protocol's unique mechanism
- Edge cases in liquidation/auction mechanics

**Decision rule:** If the bug is a "textbook pattern" (any auditor would check for it) AND the protocol is mature AND many hunters have already submitted → expect duplicate. Still submit (it's confirmed valid), but don't count on payout. Prioritize finding novel bugs in fresh protocols.

**Confirmed case study (Arcadia V2, HackenProof):** ERC4626 inflation attack via `donateToTranche()` with VAS=0. Valid bug, solid PoC (5/5 tests pass), on-chain verification. Result: **DUPLICATE**. The pattern was well-known (51 prior submissions on the program), and another researcher submitted the same finding first. The $5 submission fee was NOT refunded. Lesson: the duplicate risk assessment (predicted 40-50%) was accurate — always run this assessment BEFORE investing time in a full report.

**Speed matters:** When you find a valid bug, submit the SAME DAY. Don't wait for a "perfect report." A PoC + 1-paragraph explanation submitted today beats a polished 10-page report submitted next week. Every day you wait, another hunter may submit the same finding.

**Centralization risks are NOT submittable bugs:** Findings like "rate setter is 2/4 multisig without timelock" or "oracle updater can set arbitrary rate" are design choices. Platforms reject these as "informational / by design / oracle is trusted." Only submit if you can demonstrate a permissionless exploit path (call function X → get profit Y). Architecture tracing (admin chains, multisig thresholds, timelock coverage) is useful for risk reports and learning, but NOT for bounty payouts. Confirmed via Kelp DAO analysis: rate manipulation impact = 1140% supply inflation, but requires compromising 2/4 multisig signers first → not a bug, it's a trust assumption.

**Competitive audits avoid duplicates:** On Code4rena/Sherlock/Cantina, all findings are pooled and scored — there's no "first to submit wins." This makes them strictly better for new researchers who can't guarantee speed. Use competitive audits to build track record, then move to Immunefi/HackenProof for direct bounties once you have credibility.

