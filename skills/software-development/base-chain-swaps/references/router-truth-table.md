# Router Truth Table

## Router Truth Table

| Router | Address | Works? | Method |
|--------|---------|--------|--------|
| Uniswap V3 SwapRouter | `0xE592427A...` | ❌ Non-functional stub (gas <35k) | — |
| Universal Router | `0xfdf682f51fe81aa4898f0ae2163d8a55c127fbc7` | ✅ Direct via execute() | `execute(bytes,bytes[],uint256)` |
| ParaSwap Augustus | `0x59C7C832...` (varies) | ✅ Via ParaSwap API | API → tx.data |
| Aerodrome pools | Various | ⚠️ Custom interface, complex | Pool-specific |
| PancakeSwap/QuickSwap | Various | ⚠️ Custom interface | Interface differs per DEX |

**ParaSwap API** (`api.paraswap.io`) is the most reliable method — free, no API key, no complex encoding needed.

### Critical: SwapRouter Stub at 0xE592427A...

On Base chain, `0xE592427A0AEce92De3Edee1F18E0157C05861564` is a **copy of the Ethereum address but NOT a real Uniswap V3 SwapRouter**. Function selector `0x414bf389` (`exactInputSingle`) does NOT exist in its bytecode. All calls produce gas <35k and 0 logs — the contract accepts ETH and does nothing.

**Do NOT use this address on Base.** It will silently burn gas.

### Correct Uniswap Router

The real Uniswap Universal Router on Base is `0xfdf682f51fe81aa4898f0ae2163d8a55c127fbc7`, function `execute(bytes,bytes[],uint256)` (selector `0x3593564c`).

**Permit2 is required** — approve tokens for Permit2 at `0x000000000022D473030F116dDEE9F6B43aC78BA3`, NOT the router directly. The Universal Router pulls tokens via Permit2 when `payerIsUser=True`.

#### Universal Router Command IDs (Base version)

| Command | ID | Description |
|---------|-----|-------------|
| `V3_SWAP_EXACT_IN` | `0x00` | Standard ERC20-in swap (use with Permit2 transfer before) |
| `V3_SWAP_EXACT_IN` (native) | `0x0b` | ETH-native swap (send value; router wraps + swaps) |
| `SWEEP` | `0x10` | Send output tokens to recipient |
| `UNWRAP_WETH` | `0x0c` | Unwrap WETH back to native ETH |
| `PERMIT2_TRANSFER_FROM` | `0x0a` | Batch Permit2 transfer (complex struct, see tx ref) |

#### V3_SWAP_EXACT_IN Input Encoding

```python
from eth_abi import encode
# (address recipient, uint256 amountIn, uint256 amountOutMin, bytes path, bool payerIsUser)
path = bytes.fromhex(TOKEN_IN[2:]) + fee_tier.to_bytes(3, 'big') + bytes.fromhex(TOKEN_OUT[2:])
swap_input = encode(['address','uint256','uint256','bytes','bool'],
    [recipient, amountIn, amountOutMin, path, True])
```

For fee tiers: `100`=0.01%, `500`=0.05%, `3000`=0.30%, `10000`=1.00%

#### Full Execute Example (WETH→USDC)

```python
# Approve Permit2 first
token_contract.functions.approve(PERMIT2, amount).transact(...)

# Commands: [0x0a, 0x00] = Permit2Transfer + V3_Swap
# Command 0x0a input is complex (Permit2 struct) — use ParaSwap API for Permit2 encoding
# For simple swaps, try just command [0x00] with payerIsUser=True if Permit2 approved

commands = bytes([0x00])  # Commit 0x0a if Permit2 isn't pre-approved
inputs = [swap_input]
all_encoded = encode(['bytes','bytes[]','uint256'], [commands, inputs, deadline])
calldata = '0x3593564c' + all_encoded.hex()
```

⚠️ **The Permit2 command (0x0a) input encoding is complex** — it encodes Permit2's `PermitBatchTransferFrom` typed struct with signature area (~352 bytes). If you already approved Permit2 separately (via `cast send approve`), you can skip command `0x0a` and use just `0x00` alone. If that fails (gas ~30k), the `0x0a` command is mandatory.

### Recommended: ParaSwap API

ParaSwap internally routes through the correct Uniswap router and all other DEXs. No need to manually encode complex `execute()` calls. ParaSwap handles Permit2 encoding automatically.

