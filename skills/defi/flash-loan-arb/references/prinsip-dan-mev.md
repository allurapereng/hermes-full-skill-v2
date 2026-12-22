# Prinsip & struktur MEV bot

_Digabung dari `mlops/crypto-defi-arbitrage` pada 2026-11-30._

# Crypto/DeFi Arbitrage Operations

## When to Use

Use this skill for ANY on-chain DeFi operation:
- Flash loan arbitrage across DEXs
- Token swaps via aggregators or direct DEX calls
- MEV sandwich/frontrun bot construction
- Cross-DEX price spread exploitation
- Any interaction with Uniswap V3, V2 forks, or custom AMMs

## Core Principles

### 1. ALWAYS Test Tiny First
Before any meaningful value transaction:
```
TEST AMOUNT = min(0.0001 ETH, balance * 0.01)
NEVER send real value on a first attempt.
```

Rationale: A failed function encoding costs gas. A failed encoding with 0.1 ETH costs $180+. With 0.0001 ETH it costs $0.18.

### 2. Verify Receipts, Not Status
NEVER trust `status: 1 (success)` alone. Always check:
```
gasUsed < 50000  → swap did NOT execute (only function dispatch)
logs == 0        → no event emitted → nothing happened
```

Real Uniswap V3 swap gas: ~80,000-150,000
Real WETH deposit gas: ~40,000-50,000
Real token approval gas: ~35,000-45,000
No-op/missed call gas: ~21,000-35,000

### 3. Respect Decimals
```
USDC  = 6 decimals  (raw = 1_000_000 = $1)
WETH  = 18 decimals (raw = 10^18 = 1 ETH)
```

### 4. Base Chain: NATIVE ETH must wrap to WETH first
On Base:
- `0x4200000000000000000000000000000000000006` = BOTH native ETH and WETH
- NATIVE ETH must be wrapped first: `WETH.deposit()` with `msg.value`
- Swapping NATIVE ETH directly to SwapRouter/Permit2 won't work
- Flow: Wrap ETH → Approve Router → Swap WETH via exactInputSingle

---

## MEV Bot Structure

```
1. Poll mempool: eth_getBlockByNumber("pending", True)
2. Decode pending txs — check if they hit Uniswap V3 routers
3. Detect large swaps (selector 0x414bf389 or 0x04e75463)
4. Calculate sandwich profit estimate
5. Execute via Flashbots relay or public mempool race
```

### Sandwich Profit Estimate
```python
price_impact_pct = victim_usd_value / pool_liquidity_usd * 100
profit_estimate = victim_amount * price_impact_pct * 0.5
```

---

## Price Discovery

### DexScreener API (No Key Needed)
```
GET https://api.dexscreener.com/token-pairs/v1/base/{token_address}
GET https://api.dexscreener.com/latest/dex/search?q={symbol}
```

### On-Chain Price (Uniswap V3)
```bash
cast call $POOL "slot0()(uint160)" --rpc-url $RPC
# Price = (sqrtPriceX96 / 2^96)^2 * 10^12 (for WETH/USDC on Base)
```

### DEX Aggregators (Free for Quotes, Key for Execution)
- **ParaSwap** ✅ Best for Base. Price API free (no key). Transaction API needs approve TokenTransferProxy.
- 1inch: api.1inch.dev (key required)
- Socket (relay.link): api.socket.tech (key required)
- Odos: Requires API key

---

## Key Addresses (Base Chain)

| Contract | Address |
|----------|---------|
| Aave V3 Pool | `0xA238Dd80C259a72e81d7e4664a9801593F98d1c5` |
| WETH | `0x4200000000000000000000000000000000000006` |
| USDC | `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913` |
| AERO | `0x940181a94A35A4569E4529A3CDfB74e38FD98631` |
| cbETH | `0x2Ae3F1Ec7F1F5012CFEab0185bfc7aa3cf0DEc22` |
| Uniswap V3 SwapRouter | `0xE592427A0AEce92De3Edee1F18E0157C05861564` ❌ DEAD END (not deployed on Base) |
| Uniswap UniversalRouter | `0xfdf682f51fe81aa4898f0ae2163d8a55c127fbc7` ✅ Verified working |
| Uniswap UniversalRouter (alt) | `0x3fC91A3afd70395Cd496C647d5a6CC9D4B2b7FAD` |
| ParaSwap TokenTransferProxy | `0x93aAAe79a53759cD164340E4C8766E4Db5331cD7` |
| Uniswap V3 Factory | `0x33128a8fC17869897dcE68Ed026d694621f6FDfD` |
| WETH/USDC 0.30% pool | `0x6c561B446416E1A00E8E93E221854d6eA4171372` |

---

## Verification Checklist

Before executing any on-chain operation:
- [ ] Test with tiny amount (gas-only risk)
- [ ] Check receipt: gasUsed > 50000 for swaps
- [ ] Check receipt: logs > 0 for swap events
- [ ] Check real balance change after tx
- [ ] Verify function selector matches documentation
- [ ] Use web3.py Contract for ABI-safe encoding
- [ ] Cross-check RPC with second provider

## Detail references
- `references/paraswap-integration-best-aggregator-for-bas.md` — ParaSwap Integration (Best Aggregator for Base)
- `references/dex-integration-patterns.md` — DEX Integration Patterns

## Detail references
- `references/abi-encoding-patterns.md` — berkas pendukung skill ini
- `references/base-chain-reference.md` — berkas pendukung skill ini
- `scripts/auto_bot.py` — berkas pendukung skill ini
- `scripts/test_weth_swap.py` — berkas pendukung skill ini
