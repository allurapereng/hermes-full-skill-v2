# Huff Language — Audit Reference

Huff is a low-level EVM assembly language (macros over raw opcodes, manual stack).
Used by Sudoswap, Pentagon, MEV bots. Auditing Huff requires different skills than
Solidity — bugs are SILENT (no type checker, no overflow guard, no compiler warnings).

## Why Huff is harder to audit than Solidity

1. **No type safety** — address/uint256/bytes32 are all 256-bit stack words
2. **No overflow protection** — ADD/SUB wrap mod 2^256 silently
3. **Manual stack management** — every DUP/SWAP/POP must be hand-verified
4. **No bounds checking** — calldataload beyond end returns 0, not revert
5. **Unsafe memory** — no allocator; scratch space 0x00-0x3f used by keccak256
6. **Fall-through execution** — missing stop/return/revert = unintended code runs

## Huff Syntax Quick Reference

```huff
// Function signature (defines selector)
#define function transfer(address,uint256) nonpayable returns (bool)

// Storage slots (auto-increment)
#define constant BALANCE_SLOT = FREE_STORAGE_POINTER()

// Macro = bytecode block
#define macro TRANSFER() = takes (0) returns (0) {
    0x04 calldataload       // [to] — 1st arg at offset 4
    caller                  // [from, to] — msg.sender
    0x24 calldataload       // [value, from, to] — 2nd arg at offset 36
    // ... logic ...
    0x01 0x00 mstore        // store return value
    0x20 0x00 return        // return 32 bytes
}

// Dispatcher (MAIN)
#define macro MAIN() = takes (0) returns (0) {
    pc calldataload 0xE0 shr    // extract 4-byte selector
    dup1 __FUNC_SIG(transfer) eq transfer_jump jumpi
    0x00 dup1 revert            // no match → revert
    transfer_jump:
        TRANSFER()
}
```

## Calldata Offsets

```
selector:  bytes 0-3   (4 bytes)
arg1:      offset 0x04 (bytes 4-35)
arg2:      offset 0x24 (bytes 36-67)
arg3:      offset 0x44 (bytes 68-99)
argN:      offset 0x04 + (N-1)*0x20
```

## Huffmate Library (OZ/Solmate equivalent)

```
tokens/    ERC20, ERC721, ERC1155, ERC4626
auth/      Owned, Auth, NonPayable, RolesAuthority
math/      Math, SafeMath, FixedPointMath, Trigonometry
utils/     ReentrancyGuard, SafeTransferLib, ECDSA, MerkleProofLib, Pausable
proxies/   ERC1967Proxy, ERC1967Upgrade, Clones
data-structures/  Hashmap (1D/2D/3D), Arrays, Bytes
```

## 8-Step Huff Audit Process

1. **Map the dispatcher** — what functions exist? what selectors route where?
   any unreachable code? missing dup1 before eq?

2. **Trace stack for EVERY macro** — write stack state `[a, b, c]` at each line.
   Verify `takes(N)/returns(M)` matches reality. Off-by-one = wrong variable.

3. **Verify storage layout** — list all `FREE_STORAGE_POINTER()` slots.
   Check for collisions. Verify immutable offsets don't overlap runtime code.

4. **Check arithmetic** — every SUB: underflow checked? every ADD: overflow?
   every DIV: division-by-zero? Huff has NO SafeMath by default.

5. **Check external calls** — return value checked? reentrancy guarded (LOCK/UNLOCK)?
   gas forwarded? target could be malicious contract?

6. **Check calldata handling** — calldatasize validated? offsets correct?
   short calldata → reads zeros → unexpected behavior?

7. **Check memory safety** — scratch space 0x00-0x3f avoided for storage?
   memory writes overlap? layout documented?

8. **Compare with Solidity equivalent** — what would OZ/Solmate do?
   what's MISSING in the Huff version? what's DIFFERENT?

## Common Huff Bugs

| Bug | Cause | Detection |
|-----|-------|-----------|
| Stack imbalance | Macro leaves items, next reads wrong | Trace stack manually |
| Storage collision | Two FREE_STORAGE_POINTER overlap | List all slots |
| Missing calldata check | No calldatasize validation | Fuzz short input |
| Memory corruption | Using 0x00-0x3f for data | Check keccak usage |
| Fall-through | Missing stop/return/revert | Trace all paths |
| Silent overflow | ADD/SUB without check | Fuzz boundary values |
| Wrong selector routing | Forgot dup1 before eq | Test each function |

## Gas Comparison (Huff vs Solidity)

```
ERC20 transfer:    Solidity ~51K → Huff ~34K (33% savings)
ERC20 approve:     Solidity ~46K → Huff ~29K (37% savings)
Function dispatch: Solidity ~200 → Huff ~100 (50% savings)
Reentrancy guard:  Solidity ~4200 → Huff ~2100 (50% savings)
```

## Compiler

```bash
# Install (Rust)
cargo install --git https://github.com/huff-language/huff-rs --locked huff_cli

# Compile
huffc contract.huff --bin-runtime    # runtime bytecode
huffc contract.huff --bin            # creation + runtime

# NOTE: huff-rs is legacy; huff2 is the renewed compiler
# npm 'huffc' package is the OLD TypeScript version (avoid)
```
