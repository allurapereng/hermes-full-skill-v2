# Scanning spread via DexScreener

_Digabung dari `research/defi-arb-scanning` pada 2026-11-30._

# DeFi Arbitrage Scanning & Flash Loan Assessment

## When to Use

- User asks about price differences across DEXs
- User asks if arbitrage is possible ("beda harga di dex?", "arb", "flash loan")
- Hunter mode scanning for on-chain opportunities
- Need to compare token prices across multiple DEXs on same chain or cross-chain
- User wants to "ambil flash loan" or execute arb operations
- Checking wallet balances on-chain via public RPCs

## Workflow

### 1. Scan DEX Prices (DexScreener API)

DexScreener's free API requires no API key:

```python
# Per-token-pair scan on a specific chain
url = f"https://api.dexscreener.com/token-pairs/v1/{chain}/{token_address}"
# Returns all DEX pairs listing that token on that chain

# Generic search
url = "https://api.dexscreener.com/latest/dex/search?q={query}"
# Searches across all chains
```

**Filtering rules:**
- Only consider pairs with `liquidity.usd > $50k` (avoid illiquid/fake pairs)
- Group by `dexId` + `quoteToken.symbol`
- For each group, take the highest-liquidity entry
- Compare min vs max price across groups

```python
from collections import defaultdict
by_dex = defaultdict(list)
for p in data:
    quote = p['quoteToken']['symbol']
    liq = float(p['liquidity']['usd'] or 0)
    if liq > 50000:
        by_dex[f"{p['dexId']}/{quote}"].append({
            'price': float(p['priceUsd'] or 0),
            'liq': liq
        })
```

### 2. Cross-Chain Price Comparison

Compare the same token (e.g. WETH) across chains using their respective wrapped token addresses:

| Chain | WETH Address |
|-------|-------------|
| Ethereum | `0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2` |
| Arbitrum | `0x82aF49447D8a07e3bd95BD0d56f35241523fBab1` |
| Base | `0x4200000000000000000000000000000000000006` |
| Optimism | `0x4200000000000000000000000000000000000042` |
| Polygon | `0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619` |

```python
for chain, addr in chains.items():
    url = f"https://api.dexscreener.com/token-pairs/v1/{chain}/{addr}"
    # ... parse and compare best prices across chains
```

### 3. Gas Price Check

Use Etherscan API v2 (rate-limited, works without key):
```bash
curl "https://api.etherscan.io/v2/api?chainid=1&module=gastracker&action=gasoracle"
```

For L2s, use public RPC:
```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"eth_gasPrice","params":[],"id":1}' \
  <rpc_url>
```

Gas under 10 gwei = "low" trigger (Hunter/Cruise mode).

### 4. Market Data Snapshot

Use CoinGecko free API:
```bash
curl "https://api.coingecko.com/api/v3/simple/price?ids=ethereum,solana,bitcoin&vs_currencies=usd&include_24hr_change=true"
```

Report: BTC/ETH/SOL price + 24h change. Market dip (3%+) = potential entry.

### 5. Spread Analysis & Profitability

```python
prices = [entry['price'] for entry in dex_groups.values()]
lo, hi = min(prices), max(prices)
spread_pct = (hi - lo) / lo * 100

# Flash loan economics (Aave V3: 0.05% fee)
flash_loan_fee = 0.0005  # 0.05%
flash_loan_fee_usd = principal * flash_loan_fee
gas_est = 5  # ~$5 for L2, ~$50 for L1
gross_profit = principal * spread_pct / 100
net_profit = gross_profit - flash_loan_fee_usd - gas_est
```

**Profitability thresholds:**
- Same-chain DEX arb: needs spread > 0.1% to cover flash loan fee + gas
- Cross-chain arb: needs spread > 0.5% to cover bridge fees + gas
- Small token / low-liq arb: can have 1-5%+ spreads but limited capital

### 6. Check Wallet Balance via Public RPC

Use public RPC endpoints for balance checks:

```bash
# Public RPC endpoints for Base
https://base-rpc.publicnode.com
https://1rpc.io/base
https://base.drpc.org

# JSON-RPC call
curl -X POST -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"eth_getBalance","params":["0x...","latest"],"id":1}' \
  <rpc_url>
```

### 7. Flash Loan Smart Contract Execution

When user wants actual execution, assess:

**REQUIRED:**
- Wallet with ~0.008-0.01 ETH on target chain for gas
- Deploy FlashLoanArb.sol (Solidity, inherits Aave's IFlashLoanSimpleReceiver)
- Compile + deploy via Foundry or web3.py
- Execute: flash loan → swap on cheap DEX → swap on expensive DEX → repay + profit

**Flash Loan Flow:**
```
1. Call pool.flashLoanSimple(receiver, asset, amount, params)
2. Aave sends $100k USDC → receiver contract
3. executeOperation() callback:
   a. Approve DEX router to spend USDC
   b. Swap USDC → token on DEX A (cheap)
   c. Swap token → USDC on DEX B (expensive)
   d. Repay principal + 0.05% fee to Aave
   e. Transfer profit to msg.sender (user wallet)
4. If any step fails → entire tx reverts (atomic, no loss)
```

**Gas needed:**
- Deploy contract: ~0.002-0.005 ETH
- Execute flash loan: ~0.001-0.003 ETH
- Total: ~0.005-0.01 ETH (~$10-20)

### 8. Wallet Creation (EVM)

When user requests a new wallet:
```python
from eth_account import Account
Account.enable_unaudited_hdwallet_features()
acct, phrase = Account.create_with_mnemonic(num_words=24)
# Output: address, private key hex, mnemonic phrase
```

## Common Token Addresses (Base Chain)

| Token | Address |
|-------|---------|
| USDC | `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913` |
| WETH | `0x4200000000000000000000000000000000000006` |
| AERO | `0x940181a94A35A4569E4529A3CDfB74e38FD98631` |
| cbETH | `0x2Ae3F1Ec7F1F5012CFEab0185bfc7aa3cf0DEc22` |
| DEGEN | `0x4ed4E862860beD51a9570b96d89aF5E1B0Efefed` |

## DEXs on Base Chain

| DEX | Type |
|-----|------|
| **Aerodrome** | AMM (most liquid on Base) |
| **Uniswap V3** | Concentrated liquidity |
| **PancakeSwap** | AMM |
| **QuickSwap** | AMM |
| **Alien Base** | AMM |

## Pitfalls

- ❌ False positive spreads: USDC can appear at $0.015 on some DEX (different wrapper/version) — check token addresses, not just symbols
- ❌ Assuming liquidity can absorb $100k: always check the sell-side liquidity first. If liq < trade size, the spread will widen to zero profit
- ❌ urllib to DexScreener gets 403 — always set `User-Agent` header or use curl
- ❌ Public RPCs (base.org) may 403 — use publicnode, drpc, 1rpc as fallbacks
- ❌ Flash loans are NOT multi-step manual trades — they require a single atomic contract tx
- ❌ Don't promise execution before checking wallet balance — 0.001 ETH is not enough for deploy + tx
- ❌ CoinGecko `usd_24h_change` can be stale for small tokens — verify against DexScreener
- ❌ Never use `urllib` in execute_code — use `curl` in terminal instead (less error-prone with HTTP headers)
