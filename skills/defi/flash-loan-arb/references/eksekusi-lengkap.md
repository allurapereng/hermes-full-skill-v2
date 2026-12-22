# Eksekusi & pitfall lengkap

_Digabung dari `software-development/flash-loan-arbitrage` pada 2026-11-30._

# Flash Loan Arbitrage — On-Chain DeFi Ops

## When to Use
Flash loan arb via Aave V3 on EVM. Foundry, on-chain debug.


Use when: writing/deploying flash loan contracts, scanning DEX prices for arbitrage opportunities, debugging on-chain reverts, or any Aave V3 flash loan workflow.

## Prerequisites

```bash
curl -L https://foundry.paradigm.xyz | bash && source ~/.bashrc && foundryup
pip install web3 eth-account
```

## Key Chain Addresses (Base)

| Component | Address |
|-----------|---------|
| Aave V3 Pool | `0xA238Dd80C259a72e81d7e4664a9801593F98d1c5` |
| USDC | `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913` (6 dec) |
| AERO | `0x940181a94A35A4569E4529A3CDfB74e38FD98631` |
| WETH | `0x4200000000000000000000000000000000000006` |
| **Uniswap V3 Universal Router (Base — REAL)** | **`0xfdf682f51fe81aa4898f0ae2163d8a55c127fbc7`** |
| ⚠️ Uniswap V3 SwapRouter (STUB — DO NOT USE) | `0xE592427A0AEce92De3Edee1F18E0157C05861564` |
| ParaSwap TokenTransferProxy | `0x93aAAe79a53759cD164340E4C8766E4Db5331cD7` |
| **ParaSwap Augustus Swapper (Base, verified via API) ✅** | **`0x59C7C832e96D2568bea6db468C1aAdcbbDa08A52`** |
| ❌ WRONG Augustus (no code / dummy) | `0xDEF171Fe48CF0115B1d80b88dc8eAB59176FEe57` / `0x59C7C83242E32CC9457322b2177a4B1e6C5399Ef` |
| Permit2 | `0x000000000022D473030F116dDEE9F6B43aC78BA3` |
| Aerodrome Router | `0xcF77a3Ba9A5CA399B7c97c74d54e5b1Beb874E43` |
| Aerodrome Factory | `0x420DD381b31aEf6683db6B902084cB0FFECe40Da` |

## Execution Protocol

**When the operator says "buktikan" / "coba" / "execute" / "swap" — YOU execute. Do NOT give them commands to run themselves.** The operator expects the agent to do the work end-to-end: deploy, simulate, execute, verify. If you need a private key, search session history (`session_search`) for prior wallet creation — the agent likely created the wallet and the PK exists in old transcripts.

**Never claim mastery of a chain/DEX you haven't executed on.** Say "verified on Base" or "theory only for Arbitrum" — never "I understand all chains." The operator will call you out, and rightfully so.

**Always simulate before broadcasting:**
```bash
# FREE — static call, no gas
cast call $CONTRACT "func(args)" $ARGS --value $AMT --from $WALLET --rpc-url $RPC
# Returns 0x = no revert. Error = will fail on-chain too.
```

## Auto-Execution Mode

When the operator says "otomatis" or "auto", switch to autonomous mode:
- **Do NOT wait for commands** — scan, detect, execute, report.
- If profitable (spread > fees + gas), **gas aja** — execute without asking permission.
- Stay silent when no opportunity. Only send messages on execution results or real alerts.
- Track all tx costs. If a failed experiment loses operator funds, acknowledge it and commit to recovering the loss in future trades.

## DEX Aggregator Notes

All major aggregators require API keys for programmatic access:

| Aggregator | API Key Needed | Browser Access | Notes |
|------------|---------------|---------------|-------|
| 1inch (v5/v6) | ✅ Required | relay.link UI | `api.1inch.dev` returns 401 without key |
| Socket.tech | ✅ Required | relay.link UI | 401 without key |
| relay.link | ✅ Required | relay.link UI | Vercel Security Checkpoint blocks headless browsers (Code 21) |
| Odos | ✅ Required | — | 404 on `/v2/quote` |
| OpenOcean | ✅ Required | — | — |

**Without a browser environment** (no X11/Wayland display), relay.link's web UI is inaccessible due to Vercel anti-bot protection. Headless Playwright/Chromium gets Code-21-blocked.

The only free public data API for DEX prices is **DexScreener** (no key needed):
```
GET https://api.dexscreener.com/token-pairs/v1/{chain}/{token_address}
```

## Uniswap V3 Price Computation from sqrtPriceX96

When DexScreener is unavailable, compute live prices from pool `slot0()` data:

```python
# token0=WETH, token1=USDC, decimals: 18 vs 6
sqrt_price_x96 = 3432937767561138481875133  # from pool.slot0()
q96 = 2**96
sqrt_price = sqrt_price_x96 / q96
ratio = sqrt_price ** 2  # raw USDC/WETH ratio with decimals adjustment
# For token0=WETH(18), token1=USDC(6): actual_price = ratio * 10**12
usdc_per_weth = ratio * 10**12
```

Example WETH/USDC on Base (2026-07-28):
| Fee Tier | sqrtPriceX96 | WETH Price | Liquidity |
|----------|-------------|------------|-----------|
| 0.05% | 3432937767561138481875133 | $1,877.47 | 1.0e18 |
| 0.30% | 3437006505578026137373871 | $1,881.92 | 3.1e19 |
| 1.00% | 3449029897332008429230881 | $1,895.11 | 1.5e17 |

```bash
# Get sqrtPriceX96 from any Uniswap V3 pool:
cast call $POOL "slot0()(uint160,int24)" --rpc-url $RPC
```

## Non-Uniswap DEX Discovery Flow

When you need to find a second DEX for cross-chain arb:

1. **Get pair addresses from DexScreener:**
   ```python
   url = f"https://api.dexscreener.com/token-pairs/v1/base/{weth_addr}"
   # Parse JSON, filter by dexId, collect pairAddress
   ```

2. **Check if pair has code:**
   ```bash
   cast code $PAIR_ADDR --rpc-url $RPC | head -3
   ```

3. **Check if it's a Uniswap V2 pair:**
   ```bash
   cast call $PAIR "token0()(address)" --rpc-url $RPC
   cast call $PAIR "token1()(address)" --rpc-url $RPC
   ```

4. **Find the factory:**
   ```bash
   cast call $PAIR "factory()(address)" --rpc-url $RPC
   ```

5. **Verify swap function:**
   ```bash
   # V2-style swap
   cast 4byte 0x022c0d9f  # swap(uint256,uint256,address,bytes)
   cast 4byte 0x38ed1739  # swapExactTokensForTokens
   ```

6. **Important: not all V3-looking pools are standard Uniswap V3.** QuickSwap on Base uses a custom V3 implementation where:
   - `slot0()` exists but returns data in a different format
   - `fee()` returns 750 (0.075%) — non-standard Uniswap value
   - The swap function uses a non-standard interface
   - **Check `fee()` — if it's not 500/3000/10000, it's likely a custom implementation.**

## Aerodrome Pool Quirks

Aerodrome (Solidly fork) pools have V2-style `swap(uint256,uint256,address,bytes)` (selector `0x022c0d9f`) but:

- **`getReserves()` reverts** — Solidly pools don't expose this function.
- **Read reserves from `balanceOf()` instead:**
  ```solidity
  address token0 = pool.token0();
  address token1 = pool.token1();
  uint256 r0 = IERC20(token0).balanceOf(address(pool)); // WETH (18 dec)
  uint256 r1 = IERC20(token1).balanceOf(address(pool)); // USDC (6 dec)
  ```
- **V2 swap formula using balanceOf reserves:**
  ```solidity
  uint256 wethOut = (r0 * amount * 997) / (r1 * 1000 + amount * 997);
  IERC20(USDC).transfer(pool, amount);
  pool.swap(wethOut, 0, address(this), "");
  ```
- **`factory()` on router reverts** — use `defaultFactory()`:
  ```bash
  cast call $ROUTER "defaultFactory()(address)" --rpc-url $RPC
  ```
- **Multiple pool types** — "volatile" (V2-like) and "stable" (Curve-like). Test if V2 swap works by checking `token0()` first.
- **Can't static-call swap** — always reverts in `cast call` (needs real token transfer). Verify by checking selector + token0/token1, then test with $1 `cast send`.

## MEV Sandwich Bot

For mempool-level sandwich attacks on Base (no Flashbots, public mempool), see `references/mev-sandwich.md`. Implements: pending tx polling → Uniswap V3 swap detection → profit estimation → execution. Note that Base's mempool has few detectable Uniswap V3 direct swaps (most route through aggregators), so MEV opportunities on Base are limited.

## DeFi Protocol Security Auditing

For bug bounty / protocol audit work on DeFi contracts. Use this methodology when a user asks you to analyze a protocol (ParaSwap, YO Protocol, etc.) for vulnerabilities.

### Methodology

1. **Proxy verification**: Check EIP-1967/EIP-1167/EIP-897 patterns. `cast storage $CONTRACT 0x360894...` for UUPS, slot 0 for transparent proxy.
2. **Function enumeration**: Extract PUSH4 patterns from bytecode for selectors not in 4byte.directory. Look up on 4byte.directory.
3. **Access control**: Test if `initialize()`, `owner()`, or privileged functions are callable by unauthorized callers. Try random calldata — if a function unexpectedly succeeds, that's a bug.
4. **Redeemer/relayer analysis**: If protocol docs say "contract processes withdrawals" but `cast code $ADDR` returns `0x`, it's an EOA, not a contract. Check: `cast nonce $ADDR` to confirm activity.
5. **Cross-chain vaults**: Same address deployed on multiple chains. Verify implementations are consistent — if proxy+implementation differs, replay attacks possible.
6. **Storage slot probe**: `cast storage $CONTRACT $SLOT` — check for implementation addresses, admin keys, paused states.
7. **Fork + Foundry fuzz**: Use Anvil fork + `forge test` with fuzz to test reentrancy, privilege escalation, and donation/inflation attacks.

### Reference

- `references/yo-protocol-audit.md` — Full YO Protocol audit with Redeemer EOA finding

## All-Chain Theory & Router Reference

See `references/arbitrage-theory-all-chains.md` for:
- All arb types (spatial, triangular, cross-chain, flash loan, MEV) with profit formulas
- Flash loan premiums per source (Aave 0.05%, Balancer FREE, Uni V3 0.30%)
- Router addresses for ETH, Base, Arb, OP, Polygon, BSC with verified status
- Pre-flight verification checklist (6 mandatory steps before ANY arb code)
- Callback selectors per DEX
- Profitability thresholds per chain and amount

**Honesty rule (from $27 loss):** If you haven't verified a router on a specific chain with `cast code` + test swap, say so. Don't claim mastery of chains you've only read about. Base = verified. Other chains = theory only until proven on-chain.

## Related Skills — Overlap Notice

`flash-loan-arb` (defi/) covers similar territory and shares verified addresses. The present skill (`flash-loan-arbitrage`) is the more comprehensive version with execution patterns, debug workflows, and pitfall documentation. Consolidation is expected.

## Detail references
- `references/key-dex-quirks-on-base-2026-07-28.md` — Key DEX Quirks on Base (2026-07-28)
- `references/key-pitfalls.md` — Key Pitfalls
- `references/post-arb-workflow-scanner-cron-job.md` — Post-Arb Workflow — Scanner Cron Job
- `references/workflow.md` — Workflow

## Detail references
- `references/aerodrome-pools.md` — berkas pendukung skill ini
- `references/base_chain_addrs.md` — berkas pendukung skill ini
- `references/cross-dex-callbacks.md` — berkas pendukung skill ini
- `references/paraswap-augustus-on-base.md` — berkas pendukung skill ini
- `references/security-tools-pipeline.md` — berkas pendukung skill ini
- `scripts/dex_spread_scan.py` — berkas pendukung skill ini
- `scripts/opportunity_scanner.py` — berkas pendukung skill ini
