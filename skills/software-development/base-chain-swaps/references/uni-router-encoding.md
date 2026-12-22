# Universal Router Encoding Reference — Base Chain

## Reference Transactions

### Tx 1: ETH → USDC (native ETH swap)
**Hash**: `0x5fe36d72c3768f28e3bf727990a8763f71e41f626a8b4c8509c5b41525da6743`
**Router**: `0xfdf682f51fe81aa4898f0ae2163d8a55c127fbc7`
**Gas**: 164,934 | **Logs**: 5
**Commands**: `0x0b, 0x10, 0x0c` (V3_SWAP_ETH → SWEEP → UNWRAP)
**Input 0** (0x0b): 64 bytes — `(uint256, uint256) = (2, 64)` — flag + offset
**Input 1** (0x10): 1024 bytes — SWEEP params
**Input 2** (0x0c): 64 bytes — `(address recipient, uint256 minOut)`
**Value**: 0.00005457 ETH (amount to swap)

### Tx 2: WETH → USDC (ERC20 swap)
**Hash**: `0xbc13f5c6788cdea7f6676eae26a069833c2b3843fcd0912fd54edd0936c02ef4`
**Router**: `0xfdf682f51fe81aa4898f0ae2163d8a55c127fbc7`
**Gas**: 171,328 | **Logs**: 4
**Commands**: `0x0a, 0x00` (PERMIT2_TRANSFER → V3_SWAP_EXACT_IN)
**Input 0** (0x0a): 352 bytes — complex Permit2 batch transfer struct
**Input 1** (0x00): 320 bytes — V3_SWAP_EXACT_IN
  - recipient: wallet
  - amountIn: 0.00008729 WETH
  - amountOutMin: 0.1595 USDC
  - path: WETH → fee 100 (0.01%) → USDC
  - payerIsUser: True
**Value**: 0 ETH

### Pool Used in Tx 2
`0xb4cb800910b228ed3d0834cf79d697127bbb00e5` — WETH/USDC 0.01% pool

### Tx 3: USDC → WETH (ERC20 swap, reverse direction)
**Hash**: `0x451e50cd286e0b9ab0873497c47d858584f1b54088c6181330a79e74bf7c8509`
**Router**: `0xfdf682f51fe81aa4898f0ae2163d8a55c127fbc7`
**Gas**: 184,832 | **Logs**: 4
**Commands**: `0x0a, 0x00` (same pattern as Tx 2)
**Input 0** (0x0a): 352 bytes — Permit2 for **USDC** token
  - token: USDC (first word)
  - amount: max uint160 (second word)
  - expiration: timestamp (third word)
  - nonce: 0 (fourth word)
  - spender: router address
  - deadline: tx deadline
  - signature: 65 bytes
**Input 1** (0x00): 320 bytes — V3_SWAP_EXACT_IN
  - amountIn: 0.1637 USDC
  - amountOutMin: 0.000085 WETH
  - path: USDC → fee 300 (0.03%) → WETH
  - payerIsUser: True

## Permit2 Encoding (command 0x0a)

The 352-byte Permit2 input encodes a structured batch transfer from:

```
PerBitchTransferFrom format:
  (address token, uint160 amount, uint48 expiration, uint48 nonce,
   address spender, uint256 sigDeadline, bytes signature)
```

**Key insight**: The 65-byte signature can be zeros if the ERC20 approve(Permit2) was already submitted separately. But the 0x0a command itself is NON-OPTIONAL — without it the router's execute() call fails with ~30k gas (no-op) instead of ~170k gas (real swap). The 0x0a command triggers the Permit2 transferFrom as part of the batch.

**Pitfall**: Skipping command 0x0a (using just 0x00 alone with payerIsUser=True) does NOT work even when Permit2 is pre-approved. The router needs the explicit 0x0a command to pull tokens.

## Encoding Summary

### V3_SWAP_EXACT_IN (command 0x00)
```solidity
// Solidity struct
struct V3SwapExactInput {
    address recipient;
    uint256 amountIn;
    uint256 amountOutMin;
    bytes path;          // token0(20) + fee(3) + token1(20)
    bool payerIsUser;    // True = use Permit2, False = tokens in contract
}
```

### Native ETH Swap (command 0x0b)
Differs from 0x00 — router wraps ETH sent as msg.value. Input format may use `(uint256 flag, uint256 offset)` with data referenced by offset.

### SWEEP (command 0x10)
```solidity
// Likely format
struct Sweep {
    address token;
    address recipient;
    uint256 amountMin;
}
```

### UNWRAP_WETH (command 0x0c)
```solidity
struct UnwrapWETH {
    address recipient;
    uint256 amountMin;
}
```
