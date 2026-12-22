# Arcadia Finance V2 — Audit Findings (2026-07-29)

## Deployed Contracts (Base)
- WETH Pool: `0x803ea69c7e87D1d6C86adeB40CB636cC0E6B98E2`
- USDC Pool: `0x3ec4a293Fb906DD2Cd440c20dECB250DeF141dF1`
- WETH Tranche (Senior): `0x393893caeb06b5c16728bb1e354b6c36942b1382`
- USDC Tranche (Senior): `0xefe32813dba3a783059d50e5358b9e3661218dad`
- Guardian/Treasury (Gnosis Safe 2/5): `0xedd41f9740b06ecbfe1ce9194ce2715c28263187`
- Source: `github.com/arcadia-finance/lending-v2` (public)

## Finding 1: donateToTranche Inflation Attack (HIGH/CRITICAL)

### Root Cause
V2 removed V1's `require(totalSupply >= 10**decimals)` check from `donateToTranche()`.
V2 relies on Tranche-level VAS (Virtual Assets/Shares) parameter, but deployed with VAS=0.

### On-Chain Proof
```
WETH Tranche: convertToShares(1000000) = 895,898
  VAS=0 formula: 1000000 × 108892525884111683494 / 121545612218438310302 = 895,898 ✅ MATCH
  VAS=1e18 formula: = 896,720 ❌

USDC Tranche: convertToShares(1000000) = 792,290
  VAS=0 formula: 1000000 × 1354721480645 / 1709880381755 = 792,290 ✅ MATCH
```

### Attack Flow
1. Deposit 1 wei → get 1 share (supply=0 → shares=assets)
2. `donateToTranche(0, 100 WETH)` → totalAssets=100 WETH, supply=1
3. Victim deposits 10 WETH → shares = 10e18 × 1 / (100e18+1) = 0 (rounds to ZERO)
4. Attacker redeems 1 share → gets ~110 WETH
5. Profit: ~10 WETH (~$19,000)

### Source References
- V2 LendingPool.sol line 363: `donateToTranche()` — no threshold
- V2 Tranche.sol line 295: `convertToShares` uses `supply + VAS` where VAS=0
- V1 LendingPool.sol: had `require(ERC4626(tranche).totalSupply() >= 10 ** decimals)`

## Finding 2: LiquidatorL2 bid() Callback (MEDIUM)
- Assets transferred to bidder BEFORE payment collected
- `bidCallback()` executes with bidder holding auction assets
- Bidder can use assets as collateral elsewhere during callback
- `nonReentrant` only protects Liquidator, not external protocols

## Finding 3: _calculateTotalShare Division by Zero (MEDIUM)
- `bidAmounts[i].mulDivUp(assetShares[i], assetAmounts[i])` reverts when `assetAmounts[i]==0`
- Account with any 0-balance asset → auction BRICKED
- After cutoffTime → bad debt socialized to junior tranche LPs

## Bug Bounty Program
- Platform: HackenProof (`hackenproof.com/programs/arcadia-finance-company-smart-contracts`)
- Scope: needs manual verification (Cloudflare blocks CLI access)
- Status: pending scope check before submission
