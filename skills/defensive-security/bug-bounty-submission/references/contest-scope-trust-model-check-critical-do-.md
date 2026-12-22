# Contest Scope & Trust Model Check (CRITICAL — do this FIRST)

## Contest Scope & Trust Model Check (CRITICAL — do this FIRST)

**STEP 0: READ THE BOUNTY PAGE AND ALL LINKED DOCS BEFORE WRITING ANY CODE.**

**THIS IS NON-NEGOTIABLE. The user has corrected this failure pattern TWICE in a single session.**

The bounty page contains: scope (chains, contracts), reward tiers, severity criteria, known issues (out of scope), previous audit reports, and links to docs/contract addresses. Reading ALL of this takes 10 minutes and saves hours of wasted effort.

**Failure pattern (confirmed TWICE in Flying Tulip #248):**
1. Agent reads bounty page superficially (gets title + reward)
2. Agent immediately clones GitHub repos and runs Slither
3. Agent wastes 30+ minutes trying broken explorers for source code
4. Agent audits peripheral contracts (token, escrow) instead of core logic
5. User: "kau ni malas ya. sudah kubilang baca link tersebut"
6. Agent STILL doesn't read all docs, jumps to execution again
7. User AGAIN: "lebih baik dibaca dulu deh link yg aku kasih baru eksekusi"

**Correct workflow — NO EXCEPTIONS:**
1. Read the FULL bounty page — every section, every link
2. Read EVERY linked doc page (contract addresses, architecture, risks, multisigs, glossary)
3. Read KNOWN_ISSUES.md / previous audit reports (these are OUT OF SCOPE)
4. Map ALL contract addresses + names + chains
5. Identify which chains are IN SCOPE (do NOT audit out-of-scope chains)
6. THEN start source retrieval and auditing

**Confirmed case (Flying Tulip #248):** Agent jumped straight to cloning GitHub repos and running Slither without reading the bounty page. Spent 30+ minutes trying to find source code via Sonic Blockscout (down), Sourcify (brownout), Etherscan (needs key). The bounty page itself linked to `docs.flyingtulip.com/contract-addresses/` which had ALL contract addresses. Web Archive had the full docs page. Reading first → knowing all addresses → fetching from `eth.blockscout.com` (which WORKS) would have taken 15 minutes total.

**Mandatory pre-audit reading checklist:**
- [ ] Read the FULL bounty page (scope, rewards, severity criteria, known issues)
- [ ] Read ALL linked docs (contract addresses, architecture, risk pages)
- [ ] Read `KNOWN_ISSUES.md` or equivalent (these are OUT OF SCOPE)
- [ ] Note which CHAINS are in scope — do NOT audit out-of-scope chains
- [ ] Note which contracts are in scope — peripheral contracts may be out
- [ ] Read the README Q&A section for trust assumptions
- [ ] List ALL declared trust assumptions (roles, admin, oracle, etc.)
- [ ] Mark which bug classes are OUT OF SCOPE
- [ ] Note the exception clause (e.g. "can hurt other users = valid")
- [ ] Check `archived` status on GitHub API (for contests)
- [ ] Check contest deadline on the platform page

**Mandatory multi-layer audit depth (do ALL before declaring "no bugs"):**

The user corrected this failure pattern: agent audits code-level patterns (reentrancy, access control, math), finds nothing, declares "0 HIGH, skip submit." User pushes: "masih bisa dalam lagi." The REAL finding was at the integration layer (external vault withdrawal caps + undocumented strategy swap), invisible from reading the protocol's own source alone.

```
Layer 1 — Code: reentrancy, access control, math, overflow, pause logic
Layer 2 — Cross-contract: state consistency, accounting drift, share tracking
Layer 3 — Integration: external vault liquidity (maxWithdraw vs position),
          oracle bounds, strategy type verification, DSR/queue mechanisms
Layer 4 — Docs-vs-onchain: do deployed addresses match docs? Strategies swapped?
          Parameters changed? Contract types differ from what's documented?
Layer 5 — Economic: bank run scenario, griefing, first-come-first-served races,
          can ALL users exit simultaneously? What % gets stuck?
Layer 6 — Cross-chain: same-address deployments, OFT message integrity,
          domain separators, per-chain state divergence
```

**Only after ALL 6 layers show clean can you say "no bugs found."** Stopping at Layer 1-2 and declaring "well-written codebase, skip" is the #1 missed-finding failure mode. Confirmed: Flying Tulip's code was clean at Layers 1-2 but had a MEDIUM-HIGH at Layer 3-4 (Spark vault caps + undocumented strategy swap, $7.7M affected).

**Scope discipline:** If the bounty says "Sonic + Ethereum", do NOT waste time checking BSC/Avalanche/Base contracts even if the same addresses are deployed there. Out-of-scope chain findings get rejected. User explicitly corrected this: "jangn bsc. itu out of scope."

**Before writing a single line of audit code, read the contest README's Q&A section.** Contests explicitly declare trust assumptions that put entire bug classes OUT OF SCOPE.

**Confirmed case study (Sherlock 2026-07-tare):** Spent significant time auditing PortfolioVault + NavCalculator. Found 3 findings (servicer valuation manipulation, NAV staleness, portfolioFactor inflation). Then read the README:

```
"Servicer is trusted."
"Calculating Agent is trusted to value the portfolio correctly."
"Realistically portfolio factor will be ≤ 1."
```

→ Finding 1 (servicer manipulation) = OUT OF SCOPE
→ Finding 3 (portfolioFactor 2x) = OUT OF SCOPE
→ Only Finding 2 (NAV staleness affecting untrusted investors) potentially valid

**However:** "if they can hurt OTHER loans/users, this can be considered valid issue" — so cross-loan/cross-user impact from a trusted role MAY still be in scope. Read the exact wording carefully.

**Checklist before auditing any contest:**
- [ ] Read README Q&A section completely
- [ ] List ALL declared trust assumptions (roles, admin, oracle, etc.)
- [ ] Mark which bug classes are OUT OF SCOPE
- [ ] Note the exception clause (e.g. "can hurt other users = valid")
- [ ] Check `archived` status on GitHub API
- [ ] Check contest deadline on the platform page

