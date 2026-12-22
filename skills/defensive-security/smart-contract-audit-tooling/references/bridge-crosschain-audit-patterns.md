# Bridge / Cross-Chain Protocol Audit Patterns

Extracted from Agglayer Vault Bridge audit (Cantina $250K, Aug 2026). 5,400+ lines read, 30+ tools, 50+ vectors, 0 findings.

## 1:1 Peg ERC4626 — Inflation Attack Impossible

When `convertToShares(x) = x` and `convertToAssets(x) = x` (hardcoded identity), the ERC4626 inflation attack is **mathematically impossible**. Share price cannot be manipulated because it's always 1:1.

- Slither's `erc4626-inflation-attack` detector is **always FP** on these contracts.
- Z3 proof: `s.add(first_shares != 1)` → UNSAT (shares always equal assets).
- Donation increases `totalAssets` but NOT share price. Donation becomes collectible yield.

## claimMessage Without nonReentrant — BY DESIGN

AgglayerBridge.claimMessage has NO `nonReentrant` (intentional, documented). Safety comes from:
1. **Nullifier set BEFORE external call** — `_verifyLeafAndSetNullifier()` runs before `onMessageReceived()`
2. Each claim requires a valid Merkle proof (can't fabricate)
3. Recursive claimMessage calls are gas-limited and each needs unique proof
4. claimAsset HAS nonReentrant → blocks re-entry to bridge functions

**Triage rule:** Missing nonReentrant on bridge claim functions is SAFE if nullifier-before-call pattern is used. Do NOT report as reentrancy.

## _reinitialize Pattern (InitializationCounterUpgradeable)

Complex multi-step upgrade mechanism:
- `reinitialize()` is EXTERNAL with no access control
- BUT: checks `globalInitializationCounter` against whitelist of selectors
- Only PENDING reinitializers can be called, in ORDER
- Once all called → `AlreadyReinitialized` forever
- `_unlocked = true` during delegatecall enables `locked` functions
- `nonReentrant` on reinitialize() prevents re-entry

**Attack surface analysis:**
- Can attacker call with crafted data? → No, selector whitelist enforced
- Can _unlocked flag be abused? → No, delegatecall to self, nonReentrant guard
- Can initialization be repeated? → No, counter monotonically increases

## Nullifier Bitmap (Double-Claim Prevention)

```solidity
claimedBitMap[wordPos] ^= mask;  // XOR flip
if (flipped & mask == 0) revert AlreadyClaimed();
```
- Uses XOR to atomically check-and-set
- globalIndex encoding: `| 191 bits 0 | 1 bit mainnetFlag | 32 bits rollupIndex | 32 bits localRootIndex |`
- Reconstruction check: unused bits must be 0 (prevents index manipulation)

## Migration Cross-Chain Flow

NativeConverter.migrateBackingToPrimaryChain:
1. Sends `bridgeAsset` (tokens) + `bridgeMessage` (instruction) in SAME tx
2. Primary chain: asset must be claimed BEFORE message (enforced by token availability)
3. MigrationManager.onMessageReceived → vbToken.completeMigration
4. Discrepancy (transfer fees) covered by `migrationFeesFund`

**Key invariants (Certora-verified):**
- `converterSolvency`: underlyingToken.balance >= backingOnSecondaryChain
- `backingMoreThanSupply`: backing >= customToken.totalSupply - totalBridged
- `nonMigratableBackingAlwaysPresent`: backing * 1e18 >= totalSupply * pct

## CustomTokenWethExtension — WETH-like on L2

- `deposit()` wraps ETH → mints CustomToken 1:1
- `withdraw()` burns CustomToken → sends ETH (CEI correct: state before call)
- `gasBackingOnSecondaryChain` tracks ETH reserves separately
- `moveGasBackingToNativeConverter` — onlyNativeConverter, for migration

## ERC20PermitUser — Silent Permit Failure

```solidity
(bool ok,) = token.call(permitData);
ok; // intentionally unused
```
- Does NOT revert on permit failure (prevents frontrunning DoS)
- If permit fails → allowance not set → subsequent transferFrom reverts
- Validates owner == msg.sender, spender == address(this) BEFORE calling
- Supports ERC-2612 and DAI permit selectors

## Foundry Symlink Crash Fix

**Symptom:** `forge build` panics: `path should be a child of root: StripPrefixError(())`
**Cause:** Symlinks pointing OUTSIDE project root (e.g., `ln -sf /tmp/lz-v2/... dependencies/...`)
**Fix:** Create standalone project, copy only in-scope files, install deps via `forge install` (clones INTO lib/), remappings point to lib/ paths. Remove files importing out-of-scope deps.

## Slither FP Patterns on Bridge Protocols

| Finding | Why FP |
|---|---|
| `incorrect-return` (×10) | delegatedToPart2 pattern — assembly delegatecall, return handled in assembly |
| `reentrancy-balance` (×7) | ReentrancyGuardTransient (EIP-1153) not recognized by Slither |
| `shadowing-state` (×2) | ERC-7201 storage slot redeclared in Part2/Initializer — same value, by design |
| `erc4626-inflation-attack` | 1:1 hardcoded peg — mathematically impossible |
| `controlled-delegatecall` | Version-checked initializer, one-time init |
| `arbitrary-send-erc20` | `from` is always msg.sender in all call paths |
