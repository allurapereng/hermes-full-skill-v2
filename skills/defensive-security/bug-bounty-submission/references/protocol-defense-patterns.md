# Protocol Defense Patterns — 11 Protocol Audit Comparison

Distilled from full audits of: Arcadia, Basin, Morpho, Aave V3, EtherFi, Lido, Kelp DAO, EigenLayer, Pendle, Tare, Consensys Diligence (Lido V3 report).

## Inflation / Donation Attack Defense

| Protocol | Mechanism | Safe? |
|----------|-----------|-------|
| Morpho Blue | Stored accounting + virtual shares 1e6 | ✅ IMMUNE |
| Aave V3 | virtualUnderlyingBalance + rate-based Stata | ✅ IMMUNE |
| EtherFi | Snapshot+verify, nonDecreasingRate, rebase cap 25bps | ✅ IMMUNE |
| Lido | Share-based rebasing, internalShares stone | ✅ IMMUNE |
| EigenLayer | StrategyBase balanceOf + 1e3 virtual offset | ✅ MITIGATED (1000x cost) |
| Pendle | skim() sends excess to treasury, stored totalPt/totalSy | ✅ IMMUNE |
| Tare | DEAD_SHARES = 1e18 minted to 0xdead at construction | ✅ IMMUNE (1e18 cost) |
| Arcadia V2 | balanceOf-based, VAS=0 | ❌ VULNERABLE |
| Basin | sync() reads balanceOf | ❌ VULNERABLE |

**Key insight:** Protocols using `balanceOf()` for accounting are vulnerable UNLESS they have virtual shares/offset. Stored internal accounting = immune.

**skim() vs sync():** skim() sends excess to treasury (accounting unchanged, SAFE). sync() reads balanceOf and updates reserves (VULNERABLE to donation).

**DEAD_SHARES comparison:**
| Protocol | Virtual shares | Attack cost |
|----------|---------------|-------------|
| Morpho | 1e6 | 1e6 tokens |
| EigenLayer | 1e3 | 1e3 tokens |
| Tare | 1e18 | 1e18 tokens (strongest) |
| OZ ERC4626 | 1 (first deposit) | 1 token (weakest) |

## NAV Vault Defense (Tare pattern)

| Defense | Present? | Notes |
|---------|----------|-------|
| DEAD_SHARES inflation protection | ✅ | 1e18 shares to 0xdead |
| idleLiquidity() bounds redemption | ✅ | Can't drain more than idle USDC |
| _requireFreshNav() checks | ✅ | Nonce, config version, maxNavAge |
| _invalidateNav() on mutations | ✅ | fundLoans, addLoans, collectCashflows |
| portfolioFactor cap | ⚠️ | maxPortfolioFactor = 2e18 (200%!) |
| NAV staleness window | ⚠️ | maxNavAge config-dependent |
| Collected cash accounting | ⚠️ | Double-count risk with portfolioFactor |

## What's NOT Submittable (confirmed across 11 audits)

- Centralization risks (2/4 multisig, no timelock on rate) → "by design"
- Trusted role manipulation (servicer, oracle updater, calculating agent) → "trust assumption"
- Edge cases requiring extreme conditions (~30x slashing, 1 wei deposits) → "informational"
- Protocol maturity: TVL > $5B + 3+ audits + 2+ years = ~0% bug probability
- portfolioFactor within documented cap → "by design, realistically ≤ 1"
- Contest README declares role as "trusted" → OUT OF SCOPE

## What IS Submittable

- Permissionless exploit paths (call X → profit Y, no role needed)
- Cross-user/cross-loan impact from trusted roles (if contest README allows)
- NAV staleness affecting untrusted investors (if window is config-dependent)
- Rounding exploits with measurable profit (not just 1 wei)
- Logic bugs in novel mechanisms (not textbook patterns)
- State machine errors: lifecycle transitions that miss state updates (CD's #1 source)
- Report replay / quarantine bypass (CD found 2 Critical in Lido V3)

## Black-Box Audit Workflow (Closed-Source)

```bash
# Find implementation (EIP-1967)
cast storage $PROXY 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc --rpc-url $RPC
# Disassemble + identify selectors via 4byte.directory
# Map storage slots 0-20
# Trace admin chain: proxy → admin → owner (multisig? timelock?)
# Check Gnosis Safe: getThreshold(), getOwners()
# Check timelock: getMinDelay()
```

Limitation: findings are "centralization risk" not "exploitable bug" — usually NOT submittable.

## Consensys Diligence Finding Patterns (from Lido V3)

Top 5 categories by severity:
1. **State Machine Errors** → Critical/Major (lifecycle transitions miss state)
2. **Oracle/Report Replay** → Critical (submit same report twice, bypass delay)
3. **Fee/Accounting Drift** → Medium (fees deferred, rounding accumulates)
4. **Proxy Constructor Tricks** → Critical (hide malicious impl)
5. **Access Control Gaps** → Minor/Medium (renounceRole, transfer bypasses)
