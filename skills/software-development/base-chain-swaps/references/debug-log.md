# Base Chain DEX Debug Log — Session Continuation

## 2026-07-28 (Late Session)

### Cast Output Parsing Trap

**`cast balance` and `cast call` return DECIMAL strings, not hex.** Always use `int(x)` (decimal) not `int(x, 16)`. The latter interprets the decimal string as hex and gives wildly inflated values.

Example: balance 165278633291496 wei
- `int("165278633291496", 16)` → 31+ ETH (WRONG!)
- `int("165278633291496")` → 0.000165 ETH (correct)

See `references/cast-parsing.md` for details.

### Gas Price Minimums

Base gas minimum is ~0.006 gwei. However, transactions at <1 gwei are often stuck for minutes or hours.
- 0.01 gwei → may never confirm (stuck 10+ minutes)
- 2 gwei → confirms within 30-60 seconds
- Cost difference: 300k gas × 2 gwei = 0.0006 ETH (~$1.10)

### RPC Reliability

| RPC | Reliability | Notes |
|-----|-------------|-------|
| `https://1rpc.io/base` | ✅ Best | Works for curl and web3.py. Relatively fast. |
| `https://base-rpc.publicnode.com` | ⚠️ Fair | Works for curl but web3.py gets 403 errors; rate-limits aggressively |
| `https://mainnet.base.org` | ⚠️ Fair | Slower but reliable |
| `https://base.drpc.org` | ⚠️ Fair | Works but can timeout |

### Nonce Management

- Sending tx with wrong nonce causes all subsequent txs to stall (nonce gaps)
- Nonce 50 issues: web3.py vs RPC gave inconsistent nonce values
- If a tx is stuck with low gas, you can ONLY replace it with a higher-gas tx using the **same nonce**
- Sending a higher nonce while an earlier nonce is pending does NOT help — the higher nonce won't execute until all lower nonces are filled
- To fix a stuck nonce: send a self-transfer (21000 gas) with the SAME nonce but higher gas price

### Real Swap Gas Signatures

| Operation | Gas | Pattern |
|-----------|-----|---------|
| ETH→WETH (wrap) | ~27,766 | deposit() call |
| ERC20 approve | ~46,000 | Standard approve |
| WETH→USDC via ParaSwap | ~160,000-180,000 | 7 log events, real swap |
| USDC→WETH via Universal Router | ~171,000-185,000 | 4-5 log events |
| Failed swap (no exec) | ~28,000-37,000 | 0 logs, wrong encoding |
| Flash loan test (borrow only) | ~120,000 | Depends on callback |

### Uniswap V3 Pool TVL (WETH/USDC)

| Fee Tier | WETH Liquidity | TVL (est) |
|----------|----------------|-----------|
| 0.30% | ~35,566 WETH | ~$134M |
| 0.05% | ~4,005 WETH | ~$15M |
| 1.00% | ~153 WETH | ~$574k |
| 0.01% | ~66 WETH | ~$248k |
