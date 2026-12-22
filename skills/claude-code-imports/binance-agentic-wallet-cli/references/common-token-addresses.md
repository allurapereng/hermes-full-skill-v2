# Common Token Addresses

## Common Token Addresses

When the user refers to any of these tokens by name (e.g., "send USDT", "swap BNB to USDT"), use the corresponding address from the following tables. For token names not listed here, use the `query-token-info` skill to look up the contract address. If that skill is not installed, ask the user: "Install `query-token-info` from https://github.com/binance/binance-skills-hub to look up this token?" and install only after a clear "yes" (or another clear affirmative).

If the user refers to a US stock by ticker or company name, resolve it through the RWA token list API's `type` filter — **`type=1` = Ondo (`…on`), `type=2` = xStocks-style (`…x`), `type=3` = bStock (`…B`)**:

```
GET https://www.binance.com/bapi/defi/v1/public/wallet-direct/buw/wallet/market/token/rwa/stock/detail/list/ai?type=<n>
```

The same ticker often exists under more than one provider (e.g. both `DRAMon` and `DRAMB`), so pick the one the user means:

- **Explicit suffix** — a `…B` symbol (e.g. "DRAMb") → `type=3` bStock; a `…on` symbol → `type=1` Ondo. Resolve directly, no need to ask.
- **Bare ticker with no suffix** (e.g. "buy the DRAM stock token") — **do not default to Ondo. Ask the user which provider they mean** before resolving, then proceed.

The `binance-tokenized-securities-info` skill is optional — it wraps the same API and adds live price / market status. Older versions of it only know `type=1` (Ondo), so resolve bStock against the endpoint above rather than assuming that skill can. If the user wants it and it is not installed, ask: "Install `binance-tokenized-securities-info` from https://github.com/binance/binance-skills-hub to look up its info?" and install only after a clear "yes".

### BNB Smart Chain (BSC)

| Token        | Address                                      |
|--------------|----------------------------------------------|
| BNB (Native) | `0xEeeeeEeeeEeEeeEeEeEeeEEEeeeeEeeeeeeeEEeE` |
| USDT         | `0x55d398326f99059fF775485246999027B3197955` |
| USDC         | `0x8AC76a51cc950d9822D68b83fE1Ad97B32Cd580d` |
| U            | `0xcE24439F2D9C6a2289F741120FE202248B666666` |
| USD1         | `0x8d0D000Ee44948FC98c9B98A4FA4921476f08B0d` |

### Solana

| Token        | Address                                        |
|--------------|------------------------------------------------|
| SOL (Native) | `So11111111111111111111111111111111111111111`  |
| USDT         | `Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB` |
| USDC         | `EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v` |

### Ethereum

| Token        | Address                                      |
|--------------|----------------------------------------------|
| ETH (Native) | `0xEeeeeEeeeEeEeeEeEeEeeEEEeeeeEeeeeeeeEEeE` |
| USDT         | `0xdAC17F958D2ee523a2206206994597C13D831ec7` |
| USDC         | `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48` |

### Base

| Token        | Address                                      |
|--------------|----------------------------------------------|
| ETH (Native) | `0xEeeeeEeeeEeEeeEeEeEeeEEEeeeeEeeeeeeeEEeE` |
| USDC         | `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913` |

### Arbitrum

| Token        | Address                                      |
|--------------|----------------------------------------------|
| ETH (Native) | `0xEeeeeEeeeEeEeeEeEeEeeEEEeeeeEeeeeeeeEEeE` |
| USDT         | `0xFd086bC7CD5C481DCC9C85ebE478A1C0b69FCbb9` |
| USDC         | `0xaf88d065e77c8cC2239327C5EDb3A432268e5831` |

### Polygon

| Token        | Address                                      |
|--------------|----------------------------------------------|
| POL (Native) | `0xEeeeeEeeeEeEeeEeEeEeeEEEeeeeEeeeeeeeEEeE` |
| USDT         | `0xc2132d05d31c914a87c6611c10748aeb04b58e8f` |
| USDC         | `0x3c499c542cef5e3811e1192ce70d8cc03d5c3359` |

### Robinhood Chain

| Token        | Address                                      |
|--------------|----------------------------------------------|
| ETH (Native) | `0xEeeeeEeeeEeEeeEeEeEeeEEEeeeeEeeeeeeeEEeE` |
| USDG         | `0x5fc5360D0400a0Fd4f2af552ADD042D716F1d168` |
| USDE         | `0x5d3a1Ff2b6BAb83b63cd9AD0787074081a52ef34` |

