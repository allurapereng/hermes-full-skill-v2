# Permit2 Encoding for Universal Router (Base Chain)

Discovered from live transactions on Base chain (router `0xfdf682f51fe81aa4898f0ae2163d8a55c127fbc7`).

## Permit2 Command (0x0a) Input Format

352 bytes total. Encoding:

```solidity
// The raw ABI encoding for Permit2 transfer-from
encode(
    ['address', 'uint160', 'uint48', 'uint48', 'address', 'uint256', 'bytes'],
    [
        token,          // address: token to transfer
        2**160 - 1,     // uint160: max approval
        expiration,     // uint48: permission expiry timestamp
        0,              // uint48: nonce (0 for simple approve)
        router,         // address: Universal Router address
        sigDeadline,    // uint256: deadline for permit signature
        signature       // bytes: EIP-712 signature (65 bytes)
    ]
)
```

### Reference Transactions

**TX 1** (WETH→USDC): `0xbc13f5c6788cdea7f6676eae26a069833c2b3843fcd0912fd54edd0936c02ef4`
- Permit2: token=WETH, amount=max, expiration=1787831653, nonce=0
- Swap: 0.00008729 WETH → 0.1595 USDC min, path=WETH→0.01%→USDC
- Gas: 171,328 ✅

**TX 2** (USDC→WETH): `0x451e50cd286e0b9ab0873497c47d858584f1b54088c6181330a79e74bf7c8509`
- Permit2: token=USDC, amount=max, expiration=1787832167, nonce=0  
- Swap: 0.1637 USDC → 0.00008517 WETH min, path=USDC→0.03%→WETH
- Gas: 184,832 ✅

**TX 3** (ETH→USDC native): `0x5fe36d72c3768f28e3bf727990a8763f71e41f626a8b4c8509c5b41525da6743`
- Commands: [0x0b, 0x10, 0x0c] = NativeSwap, Sweep, UnwrapWETH
- Value: 0.00005457 ETH
- Gas: 164,934 ✅

### Critical: Signature Requirement

The Permit2 command **requires a valid EIP-712 typed-data signature** from the wallet owner. Without it, the transaction reverts with ~30k-37k gas (not a real swap).

**Tested: Empty signature (65 zero bytes `b'\x00' * 65`) does NOT work** — Universal Router still rejects with ~37k gas. Even with standard ERC20 `approve()` for Permit2 set separately, the command 0x0a encoding requires the full typed signature.

### EIP-712 Signature Generation (Attempted — Still Reverts)

The correct domain and types for Permit2 on Base chain:

```python
from eth_account import Account
from web3 import Web3

PERMIT2 = '0x000000000022D473030F116dDEE9F6B43aC78BA3'
ROUTER = '0xfdf682f51fe81aa4898f0ae2163d8a55c127fbc7'
WETH = '0x4200000000000000000000000000000000000006'

domain = {
    'name': 'Permit2',
    'version': '2',
    'chainId': 8453,
    'verifyingContract': Web3.to_checksum_address(PERMIT2),
}

types = {
    'PermitTransferFrom': [
        {'name': 'permitted', 'type': 'TokenPermissions'},
        {'name': 'spender', 'type': 'address'},
        {'name': 'nonce', 'type': 'uint256'},
        {'name': 'deadline', 'type': 'uint256'},
    ],
    'TokenPermissions': [
        {'name': 'token', 'type': 'address'},
        {'name': 'amount', 'type': 'uint256'},
    ],
}

msg = {
    'permitted': {
        'token': Web3.to_checksum_address(WETH),
        'amount': 2**160 - 1,
    },
    'spender': Web3.to_checksum_address(ROUTER),
    'nonce': 0,
    'deadline': 2000000000,
}

signed = Account.sign_typed_data(PK, domain, types, msg)
sig = signed.signature  # 65 bytes, ready to use in permit input
```

**⚠️ Even with this validly-generated EIP-712 signature, the Universal Router execute() still fails** with error `0x815e1d64` (PermitExpired or sig verification failure). Root cause unclear — possible causes:
- Permit2 nonce (not 0 — needs on-chain query of `nonceBitmap`)
- Domain separator mismatch (Permit2 version might differ from `'2'`)
- Base chain's Permit2 implementation quirk

**Practical conclusion**: Direct Universal Router `execute()` with Permit2 is not reliably usable without deeper Permit2 research. Use ParaSwap API instead.

## Script Structure

```python
from eth_abi import encode

# 1. Approve tokens for Permit2 (separate tx, standard ERC20 approve)
token.approve(PERMIT2, amount)

# 2. Build Universal Router execute() call
commands = bytes([0x0a, 0x00])  # Permit2Transfer + V3_Swap
permit_input = encode([...], [token, max_amount, expiration, 0, router, deadline, sig])
swap_input = encode(['address','uint256','uint256','bytes','bool'],
    [recipient, amount, min_out, path, True])
inputs = [permit_input, swap_input]
calldata = '0x3593564c' + encode(['bytes','bytes[]','uint256'], [commands, inputs, deadline]).hex()

# 3. Send to Universal Router
tx = {'to': router, 'data': calldata, ...}
```

**Note**: Step 2-3 will fail without a valid EIP-712 signature. ParaSwap API is the recommended alternative.
