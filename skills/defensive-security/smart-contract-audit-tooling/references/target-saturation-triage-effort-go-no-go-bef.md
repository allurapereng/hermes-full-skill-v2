# Target-Saturation Triage (effort go/no-go BEFORE deep audit)

## Target-Saturation Triage (effort go/no-go BEFORE deep audit)

Before committing hours, gauge how saturated the target is. This sets expectations and decides whether to dig deep or pivot — do NOT over-invest in a saturated target expecting a payout.

Saturation signals (check all):
- **Prior audit count** — repo `audits/` dir, SECURITY.md, README. 3+ firm audits = heavily reviewed.
- **Findings already submitted** — bounty platforms show this (e.g., Cantina "Findings submitted: 1,410").
- **Program age** — live since when? Older + high submission count = picked over.
- **Codebase maturity** — battle-tested libs (Solady, OZ) + simple surface = fewer novel bugs.

Decision rule:
```
4+ prior audits AND 1000+ submitted findings  → ~2-5% odds of a NEW finding.
  → Set expectation: likely 0 findings. Audit for reputation/learning, not payout.
  → Time-box source retrieval + deep read, then honest "clean" verdict is acceptable.
Few/no prior audits AND novel logic           → highest expected value. Prioritize.
```

Confirmed: Coinbase Cantina bounty ($5M max) had 4 prior audits (Cantina ×2, Certora, Code4rena) + 1,410 submitted findings across ~5,000 lines of mature Solady-based wallet code → 16 attack vectors analyzed, all SAFE, 0 findings. Honest "clean, heavily audited" was the correct outcome.

Confirmed: Morpho Cantina bounty ($2.5M max) had 1,559 submitted findings, live since Mar 2024. Scope spans 12+ repos (Midnight, Vault V2, Bundler3, Morpho Blue, MetaMorpho, oracles, pre-liquidation, public-allocator). Midnight is NEW (pragma 0.8.34, Osaka EVM) but code quality is exceptional — every rounding direction documented, every edge case in NatSpec. 47 raw scanner findings → 0 true positives. Probability of new MEDIUM+: ~5-10%. Strategy: focus on Midnight (newest) and cross-contract interactions between Midnight ↔ Blue ↔ Vault V2.

Confirmed: Agglayer Vault Bridge Cantina bounty ($250K max) had 544 submitted findings, 11 prior audits (Sigma Prime ×7, Spearbit ×2, Hexens ×1), Certora formal verification in repo. 2,386 lines core (VaultBridgeToken 1:1 peg ERC4626). Slither 23 HIGH → all FP (transient guard, ERC-7201 delegatecall, 1:1 peg = inflation impossible). Echidna 5/5, Medusa 17/17, Halmos 4/5 + Z3 UNSAT. Verdict: 0 findings. **Lesson: 1:1 peg ERC4626 (convertToShares/convertToAssets = identity) makes inflation attack mathematically impossible — Slither's erc4626-inflation-attack detector is always FP on these.**

