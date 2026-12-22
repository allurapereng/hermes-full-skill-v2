# Solodit Usage Guide + Attack Pattern Database

## Solodit (solodit.xyz) — 52,697 findings from ALL audit firms

### Pre-Audit Workflow
1. Search Solodit for protocol TYPE (lending, DEX, bridge, vault, etc.)
2. Filter by HIGH severity
3. Read top 20 findings for that category
4. Build checklist of "known bugs for this protocol type"
5. Check each one against target code

### Mid-Audit Workflow
1. Found something suspicious? Search Solodit for similar pattern
2. Check if reported before (duplicate risk assessment)
3. Read how it was fixed in other protocols

### Top Vulnerability Categories (from 52K findings)

**1. ACCESS CONTROL (most common HIGH)**
- Missing onlyOwner/onlyRole
- Permissionless functions with admin effects
- Role escalation via state manipulation

**2. ACCOUNTING ERRORS (most common MEDIUM)**
- Share/token conversion with interest accrual confusion
- Rounding direction inconsistency
- Fee calculation errors
- Double-counting (balance + internal accounting)

**3. STATE MACHINE ERRORS**
- State not cleared on lifecycle transitions
- Stale data after reconnect/upgrade
- Race conditions in multi-step operations

**4. ORACLE MANIPULATION**
- Spot price without TWAP
- Stale price checks missing
- Flash loan price manipulation

**5. REENTRANCY**
- State change after external call
- Cross-function reentrancy
- ERC721/ERC777 callback reentrancy

**6. ECONOMIC EXPLOITS**
- Inflation attack (ERC4626 first depositor)
- Donation attack (balanceOf accounting)
- Governance attack (flash loan voting)
- Liquidation manipulation

### Recent Notable Findings (July 2026)

**Jupiter Lend (Code4rena):**
- M-01: Broken safety cap in liquidate.rs → permanent DoS during crashes
- M-02: Interest-bearing suppliers over-credited → reserve deficit
- M-03: get_supply_ratio() compares raw shares to normal tokens → insolvency
- Pattern: interest-bearing vs non-interest-bearing share confusion

**Shieldify Security:**
- M-01: Permissionless poke() zeros out veNFT bribes/fees
- M-02: Invalidating locked report → uncapped emission release
- M-03: Gauge-cap enforcement bypassed via permissionless updateFor
- L-03: governanceCapActive disables emergencyCouncil circuit breaker
- Pattern: permissionless functions with unintended state side effects
- Pattern: circuit breaker bypass via state interaction

### Audit Checklist by Protocol Type

**Lending protocols:**
□ Share/token conversion interest-aware?
□ Liquidation safety cap bounded?
□ Interest-bearing vs non-interest-bearing share confusion?
□ Oracle TWAP + staleness check?
□ Flash loan deposit+borrow in same tx?

**DEX/AMM protocols:**
□ k-invariant updated after EVERY reserve change?
□ MINIMUM_LIQUIDITY minted in constructor?
□ Trade size bounded by pool reserves?
□ Fee-on-transfer token handling?
□ Spot vs TWAP oracle?

**Vault/ERC4626 protocols:**
□ Virtual offset for inflation attack?
□ balanceOf vs stored accounting?
□ Async deposit/redeem NAV staleness?
□ First/last depositor edge cases?
□ Fee rounding direction?

**Bridge protocols:**
□ Message replay protection (nonce)?
□ Validator set decentralization?
□ Rate limiting on mint/withdraw?
□ Chain ID in signed messages?
□ Proof-of-reserve (mint ≤ deposit)?
