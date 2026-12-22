# Unsellable-Token Forensics (EVM, including Uniswap V4 pads)

Recipe for the recurring request: *"I bought token X and cannot sell it" / "price impact too high" / "is it a honeypot?"*.

## Output contract (do this first)

Answer three things, in this order, in Bahasa Indonesia for this operator:

1. **Can it be sold at all, and through which path** — the user's own wallet, or only a relayer/operator of the venue?
2. **What is the realistic exit** versus what the app shows. A displayed USD balance / market cap is a *paper* number whenever the executable route is a gated or tax-hooked pool. Say so explicitly instead of repeating the app's number.
3. **Concrete next actions**, labelled honestly. Offered (not yet validated end-to-end) steps: raise the app's max price-impact / slippage setting and retry; sell a small chunk first and read the actual payout; do not add funds; go through the venue's support when the market is relayer-gated. Never present an untested sequence as a verified fix — if the sale was not executed end-to-end, say the exit value is an estimate.

Keep it to findings + actions. A bytecode tour is not an answer.

## Step 1 — Is the TOKEN contract the blocker?

Simulate a transfer **from real holders** with `eth_call`; no signature and no gas needed:

```python
{"to": TOKEN, "from": HOLDER, "data": "0xa9059cbb" + pad(recipient) + pad(amount), "gas": "0x2dc6c0"}
```

Test the largest holders and a sell-sized amount, toward the pool/market. If they all pass, the ERC20 has no blacklist/pause sell-block: **the gate is the venue**, not the token. Verify by grep-ing the bytecode for `blacklist|paused|onlyWhitelist` strings before concluding.

## Step 2 — Census the live sells (who really sells, and how)

```python
# topic0 = Transfer, topic2 = market address padded to 32 bytes
eth_getLogs {"address": TOKEN, "fromBlock": hex(h-8000), "toBlock": hex(h), "topics": [TX0, None, PAD(market)]}
```

Then `eth_getTransactionByHash` for each hash and count distinct `from` values:

- **Few callers, many sells** = a relayer/operator fleet (the venue executes on behalf of users).
- **Hundreds of distinct callers in minutes** = a whitelist/relayer pool that grows, still not the end user's own wallet if the wallet is not in it.

Verify with Step 3 whether the user's wallet is inside that set.

**Revert decoding** (`Error(string)`): selector `0x08c379a0`, length at byte 68, string after. Literal revert text like `Caller is not an operator` is the single most valuable finding — it proves a whitelist gate, so quote it.

## Step 3 — Probe the caller gate and the wallet itself

```python
eth_call {"to": MARKET, "data": "0x3af32abf" + pad(address)}   # isWhitelisted(address)
```

Query: the user's wallet, the app's router, the app's vault, a known relayer, the DEX router. `true` for relayers + `false` for the user = relayer-only venue.

Wallet forensics:

```python
eth_getCode(address)    # 0 bytes = EOA; 23 bytes starting 0xef0100 = EIP-7702 smart account
                        # (0xef0100 + 20-byte delegate address)
eth_getBalance(address) # 0 = cannot even pay gas -> cannot self-submit anything
```

A 7702 smart account whose key is held by the app plus zero gas means every action must go through the app's relayer: state that plainly.

## Step 4 — Decode the swap calldata (alignment is mandatory)

**Strip the 4-byte selector before slicing words:**

```python
body = tx["input"][10:]                      # '0x' + 8 hex chars of selector
words = [body[i*64:(i+1)*64] for i in range(len(body)//64)]
```

Slicing from index 0 shifts **every** word by 4 bytes and all interpretations become garbage — this silently produces nonsense pool keys, so always re-dump with correct alignment before believing a decode.

What a signed-intent venue looks like in the calldata:

- the user's own address appears as an argument (the signer),
- the router/fork and market addresses appear as arguments,
- a nested call blob carries the real DEX selectors (e.g. `0x18cbafe5` swapExactTokensForTokens-style, or the market's own `0x6acc062a` / `0x6acc06a2` pair),
- **65-byte ECDSA signature at the tail**: length word `0x41`, then `r`, `s`, `v` = `0x1b`/`0x1c`.

A tail signature means the swap is *user-signed, relayer-submitted*: the user cannot call the market directly even with gas.

Extract the pool key / route from a REAL successful swap tx instead of brute-forcing `keccak(poolKey)` — the pad/relayer calldata embeds the exact `(currency0, currency1, fee, tickSpacing, hooks)` and the router calls.

## Step 5 — Uniswap V4 depth and tax

The V4 **PoolManager is a singleton**: its token and native balances cover *every pool on the chain*. Never derive a token's price, depth or market cap from those aggregate balances — that error yields a fabricated price. Measure per pool instead.

Enumerate a token's pools (Initialize carries the fee/tickSpacing/hooks):

```python
eth_getLogs {"address": POOL_MANAGER, "topics": [None, None, PAD(token)]}
eth_getLogs {"address": POOL_MANAGER, "topics": [None, None, None, PAD(token)]}
# data words = (fee, tickSpacing, hooks, sqrtPriceX96, tick)
# fee is uint24, capped at 1e6 = 100%
```

Read and quote per poolId:

```python
# StateView
sel = "0x" + keccak(text="getLiquidity(bytes32)").hex()[:8]
sel = "0x" + keccak(text="getSlot0(bytes32)").hex()[:8]
# V4Quoter
"0x" + keccak(text="quoteExactInputSingle((address,address,uint24,int24,address),bool,uint128,bytes)").hex()[:8]
```

Interpretation:

- fee in the tens of percent (e.g. 20%, 70%, 88%), or a **non-zero `hooks` address**, means the pool applies a hook-based tax. The UI's "price impact" then reports *tax + shallow depth*, which is exactly why a sell is blocked at ~95%: the displayed price is not realizable.
- PoolManager aggregate balance check is only useful to bound the whole chain's liquidity, never one token's.

## Cross-check the numbers you will quote

Given displayed market cap `MC` and total supply `S`, the implied price is `MC / S`. If a $60 bag of a `MC = $278K` token is blocked at 95% impact, the route being used holds only ~1/20 of the trade size — say "the app's own route sees ~5% of the displayed value", do not quote a price you derived from a shared contract balance.

## Chain/RPC notes (small L2/alt chains)

- `eth_getLogs` frequently works only on the chain's official RPC; public mirrors answer 429/timeout. Retry the official endpoint with backoff instead of concluding the data is unavailable.
- Explorer API 403 (Cloudflare) is expected from a server: fall back to `eth_getCode` and string-grep the bytecode for launcher/factory addresses, selectors (`0x33...` after `63` push4) and revert strings.
- Small gas prices on these chains (sub-0.1 gwei) are normal and not evidence of a rug.

## Pitfalls recap

1. A clean ERC20 contract does **not** imply the token is sellable — the gate is the venue (whitelist, signed intents, hook tax).
2. Never price or size a token from the V4 PoolManager's aggregate balance.
3. Strip the 4-byte selector before word-slicing calldata.
4. Brute-forcing PoolKeys is a dead end when the calldata already contains the real key.
5. Don't stop at "sells are happening, so you can sell" — confirm the seller set includes the user's wallet (Step 3).
