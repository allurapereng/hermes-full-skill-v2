# Troubleshooting — Flash Loan Arb on Base

## Transaction Reverts

### "Failed to estimate gas: execution reverted"
Most common error. Causes:
1. **Wrong function selector** — e.g., called `exactInputSingle` with flat params (selector 0x41060ae0) instead of struct (0x414bf389). Fix: use struct format.
2. **Insufficient output** — swap output < amountOutMinimum. Fix: set minimum to 1 for testing.
3. **No liquidity** — pool doesn't exist for the path. Fix: verify pool exists via factory.getPool().
4. **Flash loan callback failed** — contract's executeOperation reverted. Check each revert in callback logic.
5. **Aave pool validation** — wrong pool address or unsupported asset. Fix: verify Aave pool at correct address.

### "gasUsed 153987, status 0, no events"
Contract ran but reverted inside executeOperation. Flash loan flew but swap logic failed. Common when:
- Aerodrome/PancakeSwap router has different interface
- Pool path doesn't exist
- Math overflow in output calculation

### "status 1 (success)" but output is wrong
**RPC SIGNAL IS UNRELIABLE.** On `1rpc.io`, status=1 doesn't mean tx mined. Fix:
- Switch to `base-rpc.publicnode.com`
- Verify via `cast receipt $TX` after broadcast
- Check nonce increased

## ETH Stuck in Router Contract

If you called `exactInputSingle` with flat params (selector 0x41060ae0) and sent `--value`:
- ETH was transferred to the Uniswap V3 SwapRouter
- The router doesn't have a withdraw function for stuck ETH
- **ETH is unrecoverable**
- Prevention: always test with 0.0001 ETH first

## Flash Loan Reverts

### Borrow-only test gives "!enough"
Expected! Flash loan sends you `amount`, expects `amount + premium` back. Without trading, you can't repay. Reproduce with:
1. Deploy FlashLoanTest (just borrow + approve repay)
2. If it passes, your swap logic is the issue
3. If it fails, Aave integration is broken

### Premium too high
FLASHLOAN_PREMIUM_TOTAL = 5 (0.05%). Very low. If your spread < 0.1%, flash loan arb isn't profitable.

## Uniswap V3 Issues

### Cant simulate swap via eth_call
V3 pool swap() requires actual token transfers. Use broadcast with tiny amount for testing.

### fee tier arb not profitable
Reason: spread between 0.05% and 1.00% pools (0.94%) < combined pool fees (1.05%) + flash loan fee (0.05%).

## Contract Deployment

### Compilation warnings (OK to ignore)
- "unused function parameter" — the initiator param in executeOperation
- "ERC20 transfer unchecked" — USDC always returns true

### forge build succeeds but forge create fails
- Check RPC: try different endpoint
- Check balance: enough for gas?
- Check private key: correct format (no 0x prefix)
