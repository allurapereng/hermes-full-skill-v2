# Scribble Annotation Syntax (CRITICAL — most errors come from here)

## Scribble Annotation Syntax (CRITICAL — most errors come from here)

### Function postconditions
```solidity
/// #if_succeeds result == old(x) + amount;
function deposit(uint256 amount) external returns (uint256 result) { ... }
```
- **MUST use named returns** (`returns (uint256 result)`). `__ret`, `RET`, `_ret` all fail.
- Use `old(expr)` for pre-call values. NOT `{:old expr}`.
- Implication: `old(x) == 0 ==> result == 0;`

### Contract invariants
```solidity
/// #invariant feeBps <= 1000;
/// #invariant totalAssets >= totalShares || totalShares == 0;
contract MyContract { ... }
```
- **MUST be in `///` docstring directly BEFORE `contract` keyword.**
- NOT inside the contract body. NOT in `/* */` comments.
- Checked before and after EVERY transaction.

### Ghost variables (cumulative tracking across txs)
```solidity
/// #ghost uint256 cumDeposited;
/// #ghost uint256 cumWithdrawn;
contract MyContract {
    function deposit(uint256 amt) external {
        // ... logic ...
        /// #ghost cumDeposited += amt;
    }
}
```
- Declared at file level with `/// #ghost type name;`
- Updated inside functions with `/// #ghost expr;`

### Assert annotations (mid-function checks)
```solidity
function withdraw(uint256 amt) external {
    uint256 out = compute(amt);
    /// #assert out <= totalAssets;
}
```

### Define (reusable annotation expressions)
```solidity
/// #define wad_mul(uint a, uint b) uint = (a * b) / 1e18;
```
- **Only usable in annotations, NOT in Solidity code.**

### Common mistakes (all learned the hard way)
| Mistake | Fix |
|---------|-----|
| `__ret` / `RET` / `_ret` | Use named returns: `returns (uint256 result)` |
| `{:old expr}` | Use `old(expr)` |
| `#invariant` inside contract body | Put in `///` docstring BEFORE `contract` |
| `#if_updated` on public var | Use `#if_succeeds` on setter function |
| `#define` in Solidity code | Only works in annotations |
| Missing `git init` | Scribble needs project root for metadata |
| Missing `--path-remapping` | Can't find imports |
| Missing `--instrumentation-metadata-file` | Can't detect project root |

