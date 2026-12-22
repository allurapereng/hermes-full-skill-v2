# Protocol Audit Methodology & Comparison Framework

## Systematic Protocol Audit Workflow (7 steps)

1. **Clone + map** — `git clone --depth 1`, find all .sol files, sort by size, identify core contracts
2. **Read core contracts** — Focus on: deposit/withdraw, mint/burn, rate computation, access control, oracle integration
3. **Identify attack surface** — balanceOf() accounting? External rate setter? Rounding asymmetry? Time dependency?
4. **Write PoC tests** — Replicate math in standalone Foundry test, verify edge cases (near-zero, near-expiry, extreme values)
5. **Fork-mainnet verification** — `vm.createSelectFork()`, read on-chain storage, verify rate computation, simulate attack impact
6. **Build comparison table** — Track: TVL accounting, inflation protection, bad debt, admin structure, rate source
7. **Verdict** — Exploitable bug? Centralization risk? Clean?

## Protocol Comparison Table (9 protocols audited)

| Protocol | TVL Accounting | Inflation Protection | Rate Source | Admin | Bug Found |
|----------|---------------|---------------------|-------------|-------|-----------|
| Arcadia V2 | balanceOf() ❌ | VAS=0 ❌ | N/A | EOA | ✅ MEDIUM (duplicate) |
| Basin | balanceOf() ❌ | None ❌ | N/A | EOA | ✅ (pending) |
| Morpho | Stored ✅ | 1e6 virtual shares ✅ | N/A | N/A | ❌ |
| Aave V3 | Virtual balance ✅ | N/A | N/A | Multisig | ❌ |
| EtherFi | Stored ✅ | N/A | Oracle (computed) | Multisig | ❌ |
| Lido | Stored ✅ | N/A | Oracle (computed) | Oracle committee | ❌ |
| Kelp DAO | External SET ⚠️ | N/A | 2/4 multisig SET | Timelock (upgrades only) | ❌ (centralization risk) |
| EigenLayer | Stored ✅ | 1e3 offset (StrategyBase) | N/A | Multisig | ❌ (edge case confirmed) |
| Pendle | Stored ✅ | skim() to treasury ✅ | AMM (computed) | Factory | ❌ |

## Key Patterns That Make Protocols IMMUNE to Common Attacks

### Inflation/Donation Attack Immunity
- **Morpho**: No donate function, stored accounting, 1e6 virtual shares
- **Pendle**: skim() sends excess to treasury (doesn't update accounting)
- **Aave V3**: Virtual balance tracking, no permissionless donate
- **EigenLayer**: skim() + MINIMUM_LIQUIDITY + stored accounting

### Rate Manipulation Immunity
- **Lido/EtherFi**: Rate = TVL/shares (computed on-chain, no external setter)
- **Pendle**: Rate = AMM exchange rate (computed from pool state)
- **Kelp**: Rate = externally SET by 2/4 multisig (centralization risk, not a bug)

### Slashing Math (EigenLayer)
- Magnitude-based: each slash reduces remaining magnitude proportionally
- DepositScalingFactor: "forgives" prior slashing for new deposits
- Withdrawal delay: shares remain slashable during MIN_WITHDRAWAL_DELAY_BLOCKS
- Edge case: slashingFactor rounds to 0 when magnitude < 1e9 AND beaconSF < 1e9
  - Requires ~30x 50% slashes (extreme, unlikely in production)
  - Confirmed via PoC: 7/7 tests PASS

### Pendle Math Edge Cases
- rateScalar explodes near expiry (3.15e25 at 1 second)
- 96% proportion cap prevents extreme manipulation
- Fee asymmetry (buy vs sell) is by design
- Rounding consistently favors protocol (rawDivUp entry, divDown exit)
- MINIMUM_LIQUIDITY = 1000 + skim() = inflation attack blocked
- Post-expiry: PT + YT = SY (exact 1:1, no rounding exploit)

## NAV-Based Vault Audit Patterns (ERC-7540)

For loan/portfolio vaults (Tare, Maple, Centrifuge):

1. **portfolioFactor / adjustment multiplier** — Can NAV be inflated by admin? Check max cap (e.g., 2x = 200%)
2. **NAV staleness window** — maxNavAge config. Large window = stale share price for approvals
3. **Direct token donation** — Does balanceOf() feed into NAV? (Usually not profitable — benefits all shareholders)
4. **Paginated NAV** — Multi-block computation = inconsistent timestamps between batches
5. **approveDeposit mutates lastNav** — Share price changes between approvals in same block
6. **idleLiquidity check** — Can redemption exceed available cash?
7. **Loan valuation buckets** — DPD-based discount factors. Can servicer manipulate nextDueDate?
8. **DEAD_SHARES** — First depositor protection (e.g., 1e18 shares minted to 0xdead)

## Competitive Audit Target Selection

### Finding contests (GitHub API)
```bash
# Code4rena recent contests
curl -s "https://api.github.com/orgs/code-423n4/repos?sort=created&direction=desc&per_page=15"

# Sherlock recent contests
curl -s "https://api.github.com/orgs/sherlock-audit/repos?sort=created&direction=desc&per_page=15"
```

### Target criteria (best ROI)
- Contest created < 2 weeks ago
- 0 open issues (no submissions yet)
- Complex math (AMM, lending, vault, oracle)
- > 2000 lines of core Solidity
- Protocol with real TVL or backing (not a toy project)

### Confirmed targets (July 2026)
- **Sherlock 2026-07-tare**: Loan portfolio vault, 8190 lines, 0 issues, created July 18
  - PortfolioVault (1147 lines) + Loans (988 lines) + NavCalculator (177 lines)
  - ERC-7540 async deposit/redeem, NAV computation, double-entry ledger
  - Initial findings: portfolioFactor 2x cap, NAV staleness window, paginated NAV inconsistency
