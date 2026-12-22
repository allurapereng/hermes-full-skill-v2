# 6. Pitfalls

## 6. Pitfalls
- Verify contract address from API/protocol docs, not memory
- Not all proxies use EIP-1967 — check for PUSH20 + DELEGATECALL
- Use `--gas-limit` if gas estimation fails
- Use `cast send` for auto-nonce on simple tx
- A docs-listed "contract" may be EOA (no bytecode) — always `cast code` before trusting it
- Clone same version as deployed; verify bytecode hash
- Not all protocols have oracles: auto-compounders inherit underlying pool pricing; bonding-curve protocols set price from supply/reserve. No oracle → no oracle-manipulation target.
- Governance attacks are largely dead since the $182M Beanstalk hack (2022). All DAOs now enforce timelock >24h, quorum >10%, and flash loan protection.
- First-week advantage: most bounty discoveries happen in a protocol's first week. Scan newly deployed contracts rather than re-auditing mature ones.
- **Severity calibration:** Don't overclaim. If a bug needs conditions (new deployment, totalSupply=0, specific state), it's HIGH not CRITICAL. Triagers downgrade overclaims and it damages researcher credibility. CRITICAL = exploitable NOW on live contracts with direct fund loss and no special conditions.
- **On-chain verification before submitting:** Always verify the deployed bytecode matches the source you audited. Check constructor args (VAS, offsets, thresholds) via storage reads. A bug in source that's mitigated by deployment parameters is NOT a valid finding.
- **Economic validation BEFORE claiming a bug (Kiln V1 lesson):** A mechanically valid state change is NOT a bug if the attacker loses more than the victim. ALWAYS trace the ETH/token flow end-to-end: (1) Where does `msg.value` go? If to the victim, it's a forced donation. (2) Calculate `attacker_cost` vs `victim_damage`. If cost > damage, NOT exploitable. (3) Check flash loan viability: does the capital return to the attacker after the exploit, or does it flow to the victim? (4) Write a Foundry PoC that asserts BOTH the mechanical state change AND the economic outcome. A PoC that proves "state changed" but shows "attacker lost 31 ETH, victim gained 27.8 ETH" DISPROVES the bug. See Pattern 31 in `audit-finding-patterns` skill.
- **Mature bounty pivot discipline:** When a bounty has 400+ findings and has been live 10+ months, the probability of finding a NEW MEDIUM+ is <5%. After running ALL tools (Slither, Semgrep, Aderyn, Mythril, Echidna, Z3, manual line-by-line) with 0 valid findings, PIVOT to a fresher target rather than forcing a false positive. The Kiln V1 audit (1942 lines, 20+ attack vectors, 8 tools) correctly concluded 0 MEDIUM+ — this is a valid outcome, not a failure.

