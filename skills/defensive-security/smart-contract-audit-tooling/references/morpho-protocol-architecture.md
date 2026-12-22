# Morpho Protocol Architecture & Audit Notes

## Bounty Info (Cantina, live since Mar 2024)
- Max reward: $2,500,000 (Critical), $50K (High), $10K (Medium), $3K (Low)
- 1,559 findings submitted as of Aug 2026
- KYC required for payment
- Cantina-triaged

## Protocol Stack (4 layers)
```
Morpho Midnight    — fixed-rate lending (NEW, pragma 0.8.34, Osaka EVM)
Morpho Blue        — variable-rate lending (mature, heavily audited)
Morpho Vault V2    — ERC4626 vaults allocating to any protocol via adapters
Morpho Vaults V1   — MetaMorpho, allocates to Blue markets only
```

## Repos in Scope
```
vault-v2/              — VaultV2.sol (938L), adapters, gates, registries
midnight/              — Midnight.sol (1018L), ratifiers, periphery, libraries
bundler3/              — Bundler3.sol, GeneralAdapter1, ParaswapAdapter, migration adapters
morpho-blue/           — Morpho Blue core (mature)
morpho-blue-oracles/   — Chainlink Oracle V2 Factory
morpho-blue-irm/       — Adaptive Curve IRM
pre-liquidation/       — PreLiquidation + Factory (464L)
metamorpho/            — MetaMorpho Factory
metamorpho-v1.1/       — MetaMorpho v1.1
public-allocator/      — Public Allocator
morpho-blue-bundlers/  — Legacy bundlers (EthereumBundler, migration bundlers)
bundles/               — Midnight Bundle
vault-v2-adapter-registries/ — Morpho Registry
```

## Midnight Key Architecture (1018 lines, pragma 0.8.34)
- **Fixed-rate lending** via tick-based pricing (TickLib, MAX_TICK=6744)
- **Multi-collateral** (up to 128 per market, 16 per borrower, bitmap tracking)
- **Settlement fee**: piecewise linear on TTM (7 breakpoints: 0d,1d,7d,30d,90d,180d,360d), stored in cbp (centi-basis-points, 1e-6 WAD)
- **Continuous fee**: tracked per lender via pendingFee, accrues linearly to maturity
- **Liquidation**: two modes (normal=RCF-limited, post-maturity=LIF grows linearly over 60min)
- **Bad debt**: socialized via multiplicative lossFactor, lenders slashed at next interaction
- **Transient storage**: liquidation lock during take() callbacks (tload/tstore)
- **SSTORE2**: market data stored in contract code at CREATE2 address (IdLib)
- **Osaka EVM**: uses clz opcode (count leading zeros) in UtilsLib.msb()
- **Flash loan**: zero-fee, permissionless (like Morpho Blue)
- **Groups**: shared consumed counter across offers ("one cancels the other")

## Vault V2 Key Architecture (938 lines, pragma 0.8.28)
- **ERC4626** compliant + ERC2612 permit
- **Adapters**: pluggable allocation to any protocol (MorphoMarketV1AdapterV2, MorphoVaultV1Adapter)
- **Caps**: absolute + relative (relative = soft, not checked on exit)
- **Timelocks**: curator functions timelocked, owner functions immediate
- **Gates**: 4 gates (receiveShares, sendShares, receiveAssets, sendAssets)
- **Fees**: performance (max 50%) + management (max 5% APR), both timelocked
- **Transient storage**: firstTotalAssets (prevents flash loan cap bypass)
- **forceDeallocate**: permissionless but requires allowance, max 2% penalty
- **maxRate**: caps interest accrual per transaction (prevents donation spikes)

## Bundler3 Architecture
- **Controlled reentrancy**: transient storage hash = keccak(to ++ calldataHash)
- **reenter()**: only last callee with exact calldata can reenter
- **Adapters**: GeneralAdapter1 (ERC4626 + Morpho + Permit2 + WNative), ParaswapAdapter, migration adapters
- **onlyBundler3**: all adapter functions restricted to Bundler3 multicall context

## Static Scan Results (Aug 2026)
- Semgrep (9 rules, 94 files): 0 findings
- Custom regex scanner (92 files, 7565 lines): 47 raw → 0 true positives
  - 9 REENTRANCY_RISK: all SafeTransferLib/CEI or by-design (Bundler3)
  - 2 UNPROTECTED_INIT: interface declarations
  - 10 NO_INPUT_VALIDATION: all in interfaces
  - 7 UNCHECKED_MATH: bounded bit manipulation (countBits, TickLib)
  - 5 DELEGATECALL: all multicall to address(this)
  - 8 FLASH_LOAN: by design
  - 5 ORACLE_DEP: by design

## Build Issues
- `forge build` times out (>3 min) due to via_ir=true + evm_version=osaka + solc 0.8.34
- Slither fails without forge (crytic-compile needs it)
- Workaround: Semgrep + custom scanner + manual line-by-line

## Audit Strategy for Morpho
1. Focus on **Midnight** (newest, least audited)
2. Cross-contract: Midnight ↔ Blue ↔ Vault V2 adapter interactions
3. Economic: settlement fee manipulation, continuous fee gaming, LIF/RCF edge cases
4. TickLib math: wExp() Taylor approximation precision, tickToPrice monotonicity
5. Loss factor socialization: can attacker force bad debt to dilute lenders?
6. BlueBuyCallback: authorized accounts can steal Blue positions (documented, by design)
