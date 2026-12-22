# CD Finding Taxonomy (from 6 reports, 120+ findings)

Reports: Lido V3, cETH, Denaria 2, USDi, Intuition TRUST, Monetrix (practice)

## Category 1: State Machine / Lifecycle Errors (35% of Critical/Major)
- State not cleared on disconnect/reconnect (Lido V3: 3 findings)
- Quarantine/delay bypass via report reuse (Lido V3: Critical)
- Exposure remains open after position close (Denaria: Major)
- Blacklist doesn't block transfers (USDi: Major)

**Detection**: Map every lifecycle transition. For EACH: list ALL state variables that should change, verify each one DOES change. Check interrupted/repeated/reordered transitions.

## Category 2: Economic / Accounting Errors (25%)
- Infinite bad debt from position close (Denaria: Critical)
- PnL avoidance through zero exposure (Denaria: Critical)
- LP/trader liquidity mix corrupts open interest (Denaria: Major)
- Incorrect fee handling during withdrawals (USDi: Major)
- Vault fees indefinitely deferred (Lido V3: Medium)

**Detection**: Model full economic lifecycle. Where does value ENTER/EXIT? Can any path create/destroy value without accounting? Are fees enforced at EVERY exit point?

## Category 3: Oracle / External Data (15%)
- Liquidation with infinitely bad price (Denaria: Critical)
- Oracle inverted price validity (Denaria: Major)
- PnL manipulated via AMM price (Denaria: Major)
- Report reuse bypasses quarantine (Lido V3: Critical)

**Detection**: For every external input: replay protection? freshness check? bounds check? manipulation cost? stale fallback?

## Category 4: Access Control / Trust (15%)
- Protocol value drainage via liquidation manipulation (Denaria: Critical)
- LP debt transfer allows debt avoidance (Denaria: Major)
- Unrestricted withdrawal by admin (USDi: Medium)
- reclaimFromRedeemEscrow unbounded (Monetrix: Major)

**Detection**: Enumerate ALL external functions. Who can call? Worst-case action? Bound on action? Can roles collude?

## Category 5: Fix Review Regressions (10%)
- Fix introduces NEW vulnerability (Denaria 6.1: Critical!)
- Re-introduction of removed library (USDi 6.1: Major)
- Blacklist blocks burns (USDi 6.3: Major)

**Detection**: After ANY fix: re-audit changed function AND callers. Does fix break invariant elsewhere? Create new edge case? Applied consistently?

## Severity Definitions
- **Critical**: Direct fund loss, protocol insolvency, unauthorized minting
- **Major**: Significant logic error, security mechanism bypass
- **Medium**: Conditional exploit, fee bypass, missing validation
- **Minor**: Code quality, best practice, gas optimization

## Key Meta-Lessons
1. Fix review is CRITICAL — Denaria found NEW Critical during fix phase
2. Complexity = bugs — Lido V3: "new vulnerabilities still being identified" after 10 weeks
3. AMM/perp protocols are HARDEST — Denaria: 4 Critical + 5 Major
4. Trust model defines security — same code safe/unsafe depending on key management
