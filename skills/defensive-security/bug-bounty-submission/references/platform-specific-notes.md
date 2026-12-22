# Platform-Specific Notes

## Platform-Specific Notes

### HackenProof
- **Program pages ARE readable with plain HTTP** when you send a browser UA: `curl -s -A "Mozilla/5.0" https://hackenproof.com/programs/<slug> | grep -oE '[0-9]+ points required'` gives the reputation gate in one line. Fall back to the archive copy only if that 403s: `https://web.archive.org/web/2026/https://hackenproof.com/programs/<slug>` (parse NUXT data JSON for scope/rewards/rules).
- **Gates, fees and reputation economics are the real submission constraint — see `references/hackenproof-platform-mechanics.md`.** Short version: each program declares a reputation requirement (commonly 50/100/120/150, some have none); programs WITHOUT a gate charge a ~$5 submission fee that is not refunded on duplicate or N/A; a fresh profile earns +80 from profile completion alone. So prefer gated programs (free) as soon as reputation allows, and never spend a fee on a pattern with high duplicate risk.
- **Reading scope/policy verbatim via MCP:** `mcp.hackenproof.com` with header `X-Api-Key` (from the hunter profile) exposes ~28 triage-side tools — program policy, scope table, report history for dedup. There is **no submit tool**: filing stays in the web UI, so keep the copy-paste form files locally.
- **Contract source:** Use Blockscout API (free, no key): `https://eth.blockscout.com/api/v2/smart-contracts/<addr>`
- **Max rewards often low** ($500 for web/mobile programs). Check reward BEFORE investing time.
- **Triaged by HackenProof** = their team reviews first. Response time: 1-4 weeks.
- **Smart contract programs are RARE on HackenProof** — most are web/mobile. Verify "smart contract" is in the category before starting.
- **GitHub org discovery:** `https://api.github.com/orgs/<OrgName>` — check `public_repos`, `blog`, `location`. Even 0 public repos may have verified contracts on-chain.
- **Blockscout token search:** `https://eth.blockscout.com/api/v2/search?q=<ProjectName>` — returns token + contract entries with address, verification status, type.
- **Reputation strategy:** NEVER submit LOW/INFO findings — they get rejected as N/A and DAMAGE reputation. Only submit MEDIUM+ with external attacker path. Quality > volume: 1 accepted MEDIUM builds more credibility than 5 rejected LOWs. Confirmed: UACatsDivision LOW submission was rejected as N/A and damaged HackenProof reputation.

### Cantina (Spearbit)
- **Form fields:** Target Asset (dropdown from scope), Chain, Severity, Finding Title, Finding Description. No separate PoC file upload — paste PoC code inline in description or link a GitHub Gist.
- **Target Asset:** Pick the EXACT asset name from the scope page. If the vulnerable contract is a sub-component (e.g., CashbackRewards hook of Flywheel), pick the PARENT asset listed in scope ("Flywheel"), not the sub-component. If not listed, pick "Other" and write full asset details (name, address, chain, repo, file, function) in description.
- **Quality checker:** Cantina runs an automated "analyst" that scores the submission. It may show "N needs work" — this means the description needs more detail (PoC code inline, line numbers, impact quantification, likelihood justification). Edit and resubmit until it passes.
- **Tier system:** Tier 0 = core products (higher payouts: MEDIUM up to $50k). Tier 1 = everything else deployed by Coinbase (MEDIUM up to $5k). Check which tier your target is in BEFORE setting expectations.
- **Severity matrix:** Uses Impact × Likelihood grid. Low likelihood + Medium impact = MEDIUM. Be honest — overclaiming gets downgraded.
- **Title format:** No parentheses, no brackets. Plain text. E.g. `CashbackRewards maxRewardBps cap bypass via allocate and send inconsistency`
- **Out of scope includes:** "Protocol design choices", "Centralization risks", "Submissions generated using ChatGPT or other LLM tools", "Theoretical exploits without practical proof-of-concept". Frame logic bugs as "inconsistency" not "design choice."
- **KYC required** to join the bounty.
- **High submission volume** on major bounties (1,400+ findings on Coinbase as of Jul 2026) — duplicate risk is HIGH for well-known patterns. Novel logic bugs still have a chance.
- **Confirmed case (Coinbase/Flywheel, MEDIUM submitted):** CashbackRewards maxRewardBps cap bypass. Target Asset = "Flywheel" (Tier 1). Severity = Medium (Low likelihood + Medium impact). Title without parentheses. PoC pasted inline. 1,411 prior submissions → ~40% dup risk.

### Cantina Form Field-by-Field Workflow

**User will ask for each field sequentially. Provide copy-paste-ready content for each.**

| Step | Field | What to provide |
|------|-------|-----------------|
| 1 | **Target Asset** | Pick from scope dropdown. If the vulnerable contract is a hook/sub-component, pick the PARENT asset (e.g., "Flywheel" not "CashbackRewards"). If not in dropdown, pick "Other" and include: Asset name, contract address, chain, repo URL, file path, function name. |
| 2 | **Severity** | Map using their Impact × Likelihood grid. For trusted-role logic bugs: Low likelihood + Medium impact = **Medium**. Never overclaim — Cantina triagers downgrade aggressively. |
| 3 | **Finding Title** | Plain text, NO parentheses, NO brackets. Format: `<Contract> <bug class> via <mechanism>`. E.g. `CashbackRewards maxRewardBps cap bypass via allocate and send inconsistency`. Keep under 120 chars. |
| 4 | **Finding Description** | Full report inline: Summary → Vulnerable Code (with line numbers) → Attack Scenario (numbered steps with concrete numbers) → Impact → PoC (paste full Foundry test code or link Gist) → Recommended Fix (show patched code). Use code blocks. |
| 5 | **PoC delivery** | No file upload on Cantina. Either: (a) paste full PoC code in description, (b) link a GitHub Gist, or (c) both. Include the `forge test` command to run it. |

**Cantina "N needs work" quality checker:** After submitting, Cantina's automated analyst scores the report. If it shows "N needs work", the description needs: more specific line numbers, inline PoC code, quantified impact (how much can be extracted), explicit likelihood justification. Edit the finding and resubmit until the checker passes.

### Reputation Building Strategy (confirmed user goal)
**User wants to build reputation. User explicitly stated: "ga di bayar ga gpp penting bug valid minimal medium aja" — payment doesn't matter, bug must be VALID and minimum MEDIUM.**

This changes the optimization:
- **NEVER submit LOW/INFO findings** — they get rejected as N/A and DAMAGE reputation
- **Minimum bar: MEDIUM severity with external attacker path**
- **User error ≠ vulnerability** — if the "bug" requires the user to make a mistake (overpay, approve malicious contract, etc.), it's NOT submittable
- **Design choice ≠ vulnerability** — if the code intentionally does X (e.g., `>=` instead of `==`), it's not a bug
- **"Established family of reports" = instant N/A** — check if similar reports have been closed before submitting
- **Submit quickly** — 15-min report with PoC beats 2-hour polished report
- **Target selection for reputation:** prefer programs with active triage, smart contract scope, complex DeFi logic (>200 lines), and reasonable duplicate risk
- **Quality > volume:** 1 accepted MEDIUM builds more credibility than 5 rejected LOWs
- **Before submitting ANY finding, ask: "Can an external attacker exploit this WITHOUT the victim making a mistake?"** If no → DO NOT SUBMIT

