# Firm-Level Audit Methods (Sigma Prime / ToB / Halborn)

## Firm-Level Audit Methods (Sigma Prime / ToB / Halborn)

**User demands ALL of these before accepting "no bugs."** Question "udah pake seluruh tool?" = literally every tool.

### Flash Loan Simulation (8 standard vectors — write fork test for EACH)
1. Vault share price inflation (deposit → inflate → exploit → withdraw)
2. Vault deflation + circuit breaker manipulation
3. Sandwich divest/withdraw transactions
4. Invest-divest rounding exploit (roundtrip profit)
5. Cross-protocol composability (e.g., Spark + Aave interaction)
6. Bridge/OFT message spoofing (LayerZero DVN bypass)
7. Permit2 approval exploitation
8. Governance/role rotation race condition

### Invariant Accounting Checks (8 standard — fork test each)
1. `sum(strategy.balanceOf(wrapper)) == wrapper.totalSupply()`
2. `wrapper.valueOfCapital() >= wrapper.totalSupply()` (solvency)
3. `PM.ftAllocated == sum(active PUT ft)` (or equivalent)
4. `strategy.valueOfCapital() >= strategy.totalSupply()`
5. `wrapper.deployed() == sum(deployedToStrategy)`
6. `PM.collateralSupply(token) == wrapper.totalSupply()`
7. No idle tokens in wrappers
8. Marketplace ETH balance == sum(failedTransfers)

**Invariant 1 mismatch** = yield auto-deployed without minting shares. Check if orphaned amount exploitable (usually not — onlyWrapper guards).

### Aggregate Liquidity (Bank Run)
```
For each collateral token:
  if PM.collateralSupply(token) > wrapper.availableToWithdraw() → SHORTFALL
```
Layer 3-4 finding invisible from code review alone.

### Z3 Monotonicity Counterexample = NOT a Bug
Z3 reports `ft1=2, ft2=3, strike=1, ftPerUSD=1500001` → both round to 1. This is integer division truncation (weak monotonicity >=), NOT strict monotonicity violation. Already covered by PM-01 known issue pattern.

### Exhaustive Tool Checklist — 30-Item Matrix (MANDATORY)

**User correction: "kenapa cuma 7 tool aja? tool yang ku kasih kan lebih dari itu." — the matrix is 30 items, not 7. ALL must run. No shortcuts.**

```
STATIC (parallel):           DYNAMIC (after build):
  1. Slither default           7. Foundry build
  2. Slither custom            8. Foundry fuzz (10K+)
  3. Semgrep (custom+auto)     9. Foundry invariant
  4. Aderyn (88 detectors)    10. Foundry fork test
  5. Mythril (per-contract)   11. Echidna (50K+)
  6. Custom Python scanner    12. Medusa (50K+)

FORMAL (parallel):           ON-CHAIN (parallel):
 13. Halmos yices             18. Bytecode disassembly
 14. Halmos z3                19. On-chain storage
 15. Halmos bitwuzla          20. Event analysis
 16. Z3 SMT proofs            21. Deployed vs repo
 17. Certora (if API key)

MANUAL:                      SKILLS:
 22. Line-by-line (100%)      26. IRONCLAW_AUDIT_FRAMEWORK
 23. Economic (38 vectors)    27. EXPLOIT_PATTERNS_MASTER
 24. Cross-protocol map       28. AUDIT_CHECKLIST_MASTER
 25. Docs-vs-onchain          29. ECONOMIC_ATTACK_MASTER
                              30. 14 detection rules
```

**RETRY RULE (user: "jika ada yang timeout atau gagal, kau harus mengulangi nya, jangan malah ditinggal"):**
- Timeout → retry with different config/solver/standalone project
- Build fail → fix deps, extract to standalone project
- NEVER abandon a failed tool. NEVER present partial results as "done."
- Audit COMPLETE = "tidak ada yang bisa digali lagi" — every vector exhausted

**Automation:** `templates/run-all-tools.sh` runs items 1-21 in one command. `templates/setup-vps.sh` provisions a fresh VPS with all tools.

