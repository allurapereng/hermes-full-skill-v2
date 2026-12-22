# Penemuan pool & debugging

_Digabung dari `software-development/defi-arbitrage` pada 2026-11-30._

# DeFi Arbitrage and On-Chain Operations

## When to Use
On-chain swaps, flash loans, MEV on Base via ParaSwap API.


**Scope:** EVM-compatible L2s (Base, Arbitrum, Optimism) with focus on Base chain.

## Key Insight: SwapRouter Stub on Base

The canonical Uniswap V3 SwapRouter at `0xE592427A0AEce92De3Edee1F18E0157C05861564` on Base chain is a **stub** — function calls succeed (status=1) but gas is always <35k and no swap executes. Always check `receipt.gasUsed`: a real swap costs **80k–160k+ gas**; anything <50k means the swap did NOT execute, regardless of status code.

**Root cause:** Base chain uses non-standard DEX implementations. The Uniswap V3 SwapRouter (`0xE592427A...`) on Base is a no-op — it accepts calls and returns without executing. The correct Uniswap router on Base is the **Universal Router** (`0xfdf682f51fe81aa4898f0ae2163d8a55c127fbc7`) with function `execute(bytes,bytes[],uint256)` (selector `0x3593564c`), not `exactInputSingle`.

## Flash Loans (Aave V3)

Aave V3 flash loan mechanism verified working on Base. Use `flashLoan()` (multi-asset), NOT `flashLoanSimple()`:

```solidity
IAavePool(AAVE).flashLoan(
    address(this),
    assets, addresses[]
    amounts, uint256[]
    modes, uint256[] -- 0 for flash loan
    address(this),
    params, bytes
    0
);
```

Premium is `FLASHLOAN_PREMIUM_TOTAL = 5` (0.05%).

## RPC Selection

| RPC | Best For | Notes |
|-----|----------|-------|
| `https://1rpc.io/base` | curl queries | Reliable, rate-limits at ~50 req/min |
| `https://base.gateway.tenderly.co` | **cast send (best)** | ✅ Handles auto-nonce, supports --data. ❌ No eth_call. |
| `https://base.drpc.org` | web3.py | Rate-limits after ~20 req/min then 429 |
| `https://mainnet.base.org` | General | Official, slower but reliable |
| `https://base-rpc.publicnode.com` | ❌ Avoid | 403 errors with web3.py |
| `https://base.meowrpc.com` | ❌ Avoid | eth_call not supported |

## Cross-DEX Pool Interface Discovery (2026-07-28)

**Surprise finding:** QuickSwap and PancakeSwap on Base use their own routers but their POOL contracts implement the standard Uniswap V3 `swap()` interface (selector `0x128acb08`). Verifiable by checking `cast code $POOL` for `0x128acb08`.

**Procedure to discover a cross-DEX arb route:**
1. Get all pairs for a token from DexScreener: `GET https://api.dexscreener.com/token-pairs/v1/base/{token_addr}`
2. Filter by DEX (quickSwap, pancakeswap, aerodrome, etc.)
3. For each pair, verify V3 compatibility: `cast code $ADDR | grep -q "128acb08"` (swap selector)
4. Check `token0()` / `token1()` to confirm pair direction
5. Compute spread: cheapest sell vs most expensive buy on same pair
6. For cbETH/WETH (2026-07-28): QuickSwap $2,118.10 vs PancakeSwap $2,205.74 = **4.14% spread** — largest found on Base

**V3 callback handling for multi-pool arb:** The `uniswapV3SwapCallback` must dispatch by `msg.sender` to determine which token to transfer. Pools with different token0/token1 require different transfer tokens in the callback.

Verified pools implementing standard V3 swap():
| DEX | Pair | Address | token0 | token1 |
|-----|------|---------|--------|--------|
| QuickSwap | cbETH/WETH | `0x74A4bF2cad1b172cDc82a5Da7130C7A59EB5460b` | cbETH | WETH |
| PancakeSwap | cbETH/WETH | `0x257FCbAE4Ac6B26A02E4FC5e1a11e4174B5ce395` | cbETH | WETH |
| PancakeSwap | cbETH/WETH (alt) | `0xc0efC182479319ff258EcA420e2647cD82D3790c` | cbETH | WETH |

## Critical Debugging Rules

1. Check gasUsed, not just status. Status=1 with gas <50k means no-op.
2. Test tiny amounts first. 0.0001 ETH is enough.
3. No Uniswap V2 compatible DEXs found on Base.
4. ParaSwap API is the only reliable aggregator found.
5. WETH.deposit() works on Base for wrapping ETH.
6. For protocol audit methodology (ParaSwap, YO Protocol, Swiss Post E-Voting), see `references/swiss-post-evoting-audit.md`.

## Sending Raw Calldata with cast

When the function signature is too complex for `cast send <to> "func(args)"` syntax, use `--data`:

```bash
# Standard syntax (works for simple functions)
cast send $TOKEN "approve(address,uint256)" $SPENDER $AMOUNT --rpc-url $RPC --private-key $PK

# Complex calldata (use --data)
cast send --rpc-url $RPC --private-key $PK --legacy --data $CALLDATA $TARGET
```

The `--data` flag sends the raw hex bytes directly as transaction input, bypassing ABI parsing. This is essential for:
- Universal Router `execute()` calls with custom command IDs
- Direct pool `swap()` calls with complex struct parameters
- ParaSwap Augustus swap data from API

## RPC Selection

| RPC | Best For | Notes |
|-----|----------|-------|
| `https://1rpc.io/base` | curl queries | Reliable, rate-limits at ~50 req/min |
| `https://base.gateway.tenderly.co` | **cast send (best)** | ✅ Handles auto-nonce, supports --data. ❌ No eth_call. |
| `https://base.drpc.org` | web3.py | Rate-limits after ~20 req/min then 429 |
| `https://mainnet.base.org` | General | Official, slower but reliable |
| `https://base-rpc.publicnode.com` | ❌ Avoid | 403 errors with web3.py |
| `https://base.meowrpc.com` | ❌ Avoid | eth_call not supported |

## Nonce Fix: Use `cast send`, Not web3.py

`web3.eth.get_transaction_count(wallet)` often returns **stale nonces** due to RPC caching → "Nonce too low" errors.  
**Fix:** Use `cast send` (handles nonce auto-increment) or in web3.py use pending flag: `w3.eth.get_transaction_count(W, 'pending')`.
## Pitfalls

- Cast struct syntax unreliable for complex ABI encoding. Use web3.py.
- RPC "success" lies. Some public RPCs return status=1 for unmined txs.
- ERC20 balance checks need proper ABI padding.
- Never test multi-step ops on mainnet without tiny-amount verification first.
- **ParaSwap API 500 errors (frequent, discovered 2026-07-28):** The `/transactions/{chain}` endpoint returns 500 Internal Server Error ~30% of the time. Always retry with a fresh quote after 3s delay. If the second attempt also fails, the API may be genuinely down — fall back to direct pool swaps (ManualFlashArb pattern) instead of retrying indefinitely.
- **ParaSwap API balance check is a hard block for flash loan flows:** The API checks live balance of `userAddress` at quote time. Contracts receiving flash loans mid-execution (balance = 0 at quote time) WILL fail with 400 \"Not enough balance\". Workaround: pre-fund the contract with 1 wei of the token. Do NOT try to use whale addresses as `userAddress` to bypass — allowance verification will still fail or API returns 500.

## Detail references
- `references/nonce-fix-use-cast-send-not-web3-py.md` — Nonce Fix: Use `cast send`, Not web3.py
- `references/paraswap-dual-swap-flash-loan-pattern.md` — ParaSwap Dual-Swap Flash Loan Pattern
- `references/protocol-auditing-workflow.md` — Protocol Auditing Workflow
- `references/working-approach-paraswap-api-free-no-key.md` — Working Approach: ParaSwap API (Free, No Key)

## Detail references
- `references/basin-donation-attack.md` — berkas pendukung skill ini
- `references/paraswap-base-arb.md` — berkas pendukung skill ini
- `references/session-2026-07-28.md` — berkas pendukung skill ini
- `scripts/ManualFlashArb.sol` — berkas pendukung skill ini
