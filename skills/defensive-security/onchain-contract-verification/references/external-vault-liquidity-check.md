# External Vault Liquidity Verification (ERC4626 / yield vaults)

When a protocol deposits user collateral into an EXTERNAL yield vault (ERC4626, Aave aToken, Morpho, Spark Savings, etc.), the protocol's own accounting often assumes full liquidity — but the external vault may have withdrawal caps, queues, or rate limits. This is invisible from reading the protocol's source alone. Verify the external vault's ACTUAL withdrawable amount on-chain.

## The core check

For each strategy that holds vault shares:

```bash
RPC=https://ethereum-rpc.publicnode.com
STRAT=0x...      # the strategy contract that holds vault shares
VAULT=0x...      # the external ERC4626 vault (strategy's positionToken)

# 1. Strategy's share balance in the vault
SHARES=$(cast call $VAULT "balanceOf(address)(uint256)" $STRAT --rpc-url $RPC)

# 2. Full position value (shares converted to underlying)
FULL=$(cast call $VAULT "convertToAssets(uint256)(uint256)" $SHARES --rpc-url $RPC)

# 3. ACTUAL withdrawable amount (the cap)
MAXW=$(cast call $VAULT "maxWithdraw(address)(uint256)" $STRAT --rpc-url $RPC)
MAXR=$(cast call $VAULT "maxRedeem(address)(uint256)" $STRAT --rpc-url $RPC)

echo "full position: $FULL"
echo "maxWithdraw:   $MAXW"
echo "locked:        $((FULL - MAXW))  ($(( (FULL - MAXW) * 10000 / FULL )) bps)"
```

**If `maxWithdraw < convertToAssets(shares)` → a portion of the position is NOT withdrawable on demand.** This is the bug class.

## Why the cap exists (root-cause probing)

```bash
# For Spark Savings / MakerDAO-style vaults: cap == vault's liquid underlying balance
LIQUID=$(cast call $UNDERLYING "balanceOf(address)(uint256)" $VAULT --rpc-url $RPC)
TOTAL=$(cast call $VAULT "totalAssets()(uint256)" --rpc-url $RPC)
echo "liquid: $LIQUID  totalAssets: $TOTAL  deployed-elsewhere: $((TOTAL - LIQUID))"
# If maxWithdraw == liquid → vault deployed the rest to DSR/another protocol
```

- **Spark Savings (spUSDC/spETH):** deploys to MakerDAO DSR; `maxWithdraw` == liquid underlying balance. Only the liquid fraction is withdrawable; the rest is in DSR with no guaranteed timeline.
- **Aave aToken:** usually fully liquid (`maxWithdraw` == full position) UNLESS the underlying pool has insufficient reserves.
- **ERC7540 async vaults:** have withdrawal queues — `maxWithdraw` may be 0 until a request is processed.

## Bank-run / aggregate check

The per-strategy cap matters at the PROTOCOL level. Compare total collateral backing user positions vs total withdrawable:

```bash
# Protocol's record of total collateral deposited (e.g. PutManager.collateralSupply)
COLLATERAL=$(cast call $PROTOCOL "collateralSupply(address)(uint256)" $TOKEN --rpc-url $RPC)
# Wrapper's report of what's actually withdrawable
AVAILABLE=$(cast call $WRAPPER "availableToWithdraw()(uint256)" --rpc-url $RPC)
echo "collateral: $COLLATERAL  available: $AVAILABLE"
# If collateral > available → not all users can exit simultaneously (bank-run shortfall)
```

Also check the protocol's own view function agrees:
```bash
cast call $WRAPPER "canWithdraw(uint256)(bool)" $COLLATERAL --rpc-url $RPC
# false → the protocol KNOWS it can't cover full collateral → users get unexpected reverts
```

## Strategy-type verification (docs vs on-chain)

Protocols sometimes SWAP strategies without updating docs. Verify the deployed strategy matches documentation:

```bash
# What strategy does the wrapper actually use?
ACTUAL=$(cast call $WRAPPER "strategies(uint256)(address)" 0 --rpc-url $RPC)
echo "actual strategy: $ACTUAL"   # compare against docs-listed address

# Identify the strategy type by probing function signatures
cast call $ACTUAL "aToken()(address)" --rpc-url $RPC 2>/dev/null && echo "AaveStrategy"
cast call $ACTUAL "positionToken()(address)" --rpc-url $RPC 2>/dev/null && echo "ERC4626/other"
cast call $ACTUAL "pool()(address)" --rpc-url $RPC 2>/dev/null && echo "has Aave pool"
```

**Confirmed case (Flying Tulip #248):** docs listed AaveStrategy addresses, but on-chain strategies were Spark Savings ERC4626 vaults. Aave = fully liquid; Spark = 35-48% locked in DSR. The swap was undisclosed. This was the MEDIUM-HIGH finding — invisible from reading the protocol's own source code.

## Fork-test pattern (Foundry)

```solidity
function test_external_vault_cap() public view {
    uint256 shares = IERC20(VAULT).balanceOf(STRAT);
    uint256 full   = IERC4626(VAULT).convertToAssets(shares);
    uint256 maxW   = IERC4626(VAULT).maxWithdraw(STRAT);
    assertLt(maxW, full, "vault caps withdrawal below full position");

    uint256 collateral = IPM(PM).collateralSupply(TOKEN);
    uint256 available  = IWrapper(WRAPPER).availableToWithdraw();
    assertGt(collateral, available, "bank-run shortfall: not all users can exit");
}
```

## Pitfalls

- **Don't trust the protocol's `availableToWithdraw()` alone** — cross-check it against the external vault's `maxWithdraw`. They SHOULD match; if the protocol's view is higher than the vault's actual cap, the protocol over-reports liquidity (worse bug).
- **`maxWithdraw` can be 0** for async/queue vaults even when the position is large — that's a complete exit block, not a partial cap.
- **The cap may be temporary** (DSR releases funds over time) but there's usually **no on-chain guarantee on timeline** — treat "withdrawable eventually" as a real impact for a "exit at par anytime" promise.
- **Per-strategy caps compound:** if a wrapper drains strategies in order and the first strategy is capped, the wrapper's try/catch may skip it and leave `remaining != 0` → revert.
