# Base Chain — Verified Addresses

## Core Contracts
- Aave V3 Pool: `0xA238Dd80C259a72e81d7e4664a9801593F98d1c5`
- Aave PoolAddressesProvider: `0xe20fCBdBfFC4Dd138cE8b2E6FBb6D5B2855fE94f`
- Uniswap V3 SwapRouter: `0xE592427A0AEce92De3Edee1F18E0157C05861564`
- Uniswap V3 Factory: `0x33128a8fC17869897dcE68Ed026d694621f6FDfD`
- Uniswap V3 Quoter: `0x3d4e44Eb1374240CE5F1B871ab261CD16335B76a`

## Tokens
- USDC (native): `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`
- WETH: `0x4200000000000000000000000000000000000006`
- AERO: `0x940181a94A35A4569E4529A3CDfB74e38FD98631`
- cbETH: `0x2Ae3F1Ec7F1F5012CFEab0185bfc7aa3cf0DEc22`
- DEGEN: `0x4ed4E862860beD51a9570b96d89aF5E1B0Efefed`
- BRETT: `0x532f27101965dd16442E59d40670FaF5eBB142E4`

## DEX Pairs (WETH/USDC)
| Fee Tier | Pool Address | Liquidity |
|----------|-------------|-----------|
| 0.05% (500) | `0xd0b53D9277642d899DF5C87A3966A349A798F224` | $111M |
| 0.30% (3000) | `0x6c561B446416E1A00E8E93E221854d6eA4171372` | $58M |
| 1.00% (10000) | `0x0b1C2DCbBfA744ebD3fC17fF1A96A1E1Eb4B2d69` | $3M |

## WETH/USDC Fee Tier Prices (28 Jul 2026)
- 0.05%: ~$1,877.47
- 0.30%: ~$1,881.92
- 1.00%: ~$1,895.11

Max spread 0.94% — less than combined pool fees (1.05%) + flash loan fee (0.05%).

## DEXs on Base — Interface Matrix
| DEX | Has Code? | V2 Swap? | V3 Swap? | getAmountsOut? | Notes |
|-----|-----------|----------|----------|---------------|-------|
| Uniswap V3 Router | ✅ | N/A | ✅ | ✅ | Only reliable router |
| Aerodrome Router | ✅ | ❌ | ❌ | ❌ | Custom Solidly fork |
| PancakeSwap Router | ✅ | ❌ | ❌ | ❌ | Universal Router |
| QuickSwap Pool | ✅ | ❌ | Custom | ❌ | Fee=750 (0.075%) |
| Aerodrome Factory | ✅ | ❌ | ❌ | ❌ | 0x5e7BB104d84c7CB9B682AaC2F3d509f5F406809A |

## RPC Endpoints
- `https://base-rpc.publicnode.com` — reliable, needs User-Agent header
- `https://1rpc.io/base` — UNRELIABLE (false success signals, rate limits)
- `https://base.drpc.org` — works but rate-limited
