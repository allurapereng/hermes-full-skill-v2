# Support Files

## Support Files

- `references/custom-detectors.md` — 5 Slither + 5 Semgrep custom detectors: loading API, required fields, detection logic, test contract
- `references/semgrep-defi-rules.md` — 27 working Semgrep rules for DeFi audits (basic + advanced)
- `references/fuzzer-limitations.md` — detailed writeup of why fuzzers miss reentrancy/flash loans, with reproduction
- `references/exploit-pattern-library.md` — 11 reusable exploit patterns from real post-mortems + novel pattern-combination PoC
- `references/formal-verification-certora-kontrol.md` — Certora CVL syntax + Kontrol K-Framework setup + K Framework DIRECT (kompile+kprove) workflow + comparison
- `references/bytecode-analysis-and-mev.md` — Mythril bytecode disassembly API for deployed contracts + 5 flash loan attack vectors + cross-pool arb detection + fork mainnet pitfalls
- `references/z3-coq-codeql.md` — Z3 SMT proofs for Solidity math + Coq interactive proofs (Nat.div lemmas) + CodeQL taint-flow analysis + cross-validation matrix
- `references/cross-operation-accounting-and-blockscout.md` — Cross-operation cap bypass pattern (CashbackRewards maxRewardBps), Blockscout additional_sources API for full verified source, Z3 pitfalls (URem, Int vs BitVec)
- `references/economic-attack-patterns.md` — 10 economic attack post-mortems, economic audit checklist, Solady guard L2 assembly analysis, Z3 BitVec template, Echidna targeted invariant, Cantina submission notes
- `references/deployed-vs-repo-verification.md` — deployed bytecode ≠ GitHub repo (selector diff workflow), Blockscout verified source extraction, combined campaign hook identification, Echidna targeted invariant pattern, ERC-4337 full-chain event decode
- `references/eth-staking-audit-patterns.md` — ETH staking protocol audit (Kiln V1): CREATE2 FeeRecipient clones, permissionless dispatch, CL 32 ETH exemption, packed storage, Blockscout Ethereum mainnet source extraction, GitHub access pitfalls
- `references/morpho-protocol-architecture.md` — Morpho bounty ($2.5M): Midnight/VaultV2/Bundler3 architecture, static scan results (47→0 TP), build timeout workaround, audit strategy for tier-1 saturated protocols
- `references/exhaustive-vector-checklist.md` — 38-vector exhaustive attack checklist for mature protocols (developed on Morpho: 38 vectors → 0 exploitable). Use when pattern matching returns 0 on heavily-audited code.
- `templates/medusa-config.json` — known-good Medusa config
- `templates/echidna-config.yaml` — known-good Echidna config
- `templates/scribble-annotated.sol` — Scribble annotation examples (function, contract, ghost, assert)
- `templates/run-all-tools.md` — 30-item matrix automation script (runs items 1-21 in one command)
- `templates/setup-vps.md` — VPS provisioning script (installs all audit tools on fresh Ubuntu/Debian)