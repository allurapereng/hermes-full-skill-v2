## Report Structure (platform-agnostic)

A complete report has these sections. Platforms split them across form fields differently, but the content is the same:

1. **Title** — `<function>() <bug class>: <impact>`. Specific, points at the function and the consequence.
   - Good: `donateToTranche() Missing Inflation Protection Leads to LP Fund Loss`
   - Bad: `Bug in lending pool` / `Funds can be stolen`

2. **Summary** — 2-3 sentences: what's vulnerable, where, what's the impact.

3. **Vulnerability Details** — the technical root cause:
   - Exact function + file + line
   - What the code does wrong (show the vulnerable snippet)
   - If a protection was removed/changed from a prior version, show the diff
   - On-chain verification evidence (see below)

4. **Attack Scenario / Steps** — numbered, concrete, with real or realistic numbers showing the profit math.

5. **Impact** — who loses what, permissionless or not, repeatable or one-shot, which contracts/pools affected.

6. **Proof of Concept** — a runnable Foundry test (preferred) or fork-mainnet script. Must PASS and demonstrate the exploit. Attach the `.sol` file.

7. **Recommended Mitigation** — concrete fix (show the patched code), ideally multiple options (immediate + proper).

8. **References** — links to relevant EIPs, prior incidents, the OZ issue tracker, etc.

