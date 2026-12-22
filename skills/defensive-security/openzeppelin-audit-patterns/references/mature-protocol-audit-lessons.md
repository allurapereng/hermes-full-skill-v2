# Mature Protocol Audit — Lessons from Ampleforth

## Context
Audited 3 Ampleforth repos (~5000 lines): WAMPL, PerpetualTranche, RolloverVault, FeePolicy, BillBroker, Token Geyser. Result: **zero HIGH/CRITICAL findings**.

## Why mature protocols resist bug hunting

1. **Multiple versions** — code went through v1→v2→v3, each fixing prior issues
2. **Multiple audits** — Trail of Bits, CertiK, etc. already found the obvious stuff
3. **Conservative rounding** — all math favors the protocol (Down for incoming, Up for outgoing)
4. **ReentrancyGuard everywhere** — every external write function
5. **Access control layered** — owner/keeper/vault separation
6. **Oracle validation** — revert on invalid price, not silent failure
7. **MINIMUM_LIQUIDITY lock** — BillBroker first deposit (Uniswap V2 pattern)
8. **Reserved liquidity** — RolloverVault prevents share manipulation

## Contrast with vulnerable targets

| Factor | Vulnerable (Arcadia V2) | Resistant (Ampleforth) |
|--------|------------------------|----------------------|
| Age | Recently upgraded V1→V2 | 3+ years, multiple versions |
| Change | Removed V1 protection | No recent breaking changes |
| Audits | Possibly 1 audit | Multiple audits |
| Pattern | Regression (removed check) | No regression |
| Rounding | VAS=0 deployed | Conservative everywhere |

## Audit triage heuristic

Before deep-diving a protocol, spend 5 minutes on:
1. `git log --oneline -20` — recent changes? upgrades?
2. Check for removed protections (diff V1 vs V2)
3. Check deployment age on-chain (`cast code` + first tx block)
4. Check if public audit reports exist
5. Check bounty program submission count

If: mature + no recent changes + multiple audits + 50+ submissions → **skip, find fresher target**.

## WAMPL-specific note

WAMPL wraps rebasing AMPL into fixed-balance wAMPL:
- Conversion: `wamples = amples * MAX_SUPPLY / totalAMPLSupply`
- NOT ERC4626 — no share price manipulation possible
- Rebasing keeps contract solvent (ratio-based)
- Minor: no `_disableInitializers()` in constructor (info-level)
- OZ docs warn: "ERC4626 must NOT be combined with rebasing tokens" — WAMPL avoids this by NOT being ERC4626
