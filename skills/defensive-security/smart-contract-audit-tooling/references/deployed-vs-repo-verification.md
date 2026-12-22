# Deployed-vs-Repo Verification & Targeted Invariants

## CRITICAL: Deployed bytecode ≠ GitHub repo

Confirmed on Coinbase SpendPermissionManager (Base):
- GitHub repo: 365 lines, 10 functions, solc 0.8.29
- Deployed: 776 lines, 22 functions, solc 0.8.28
- 12 NEW functions not in repo: spendWithWithdraw, approveBatchWithSignature, approveWithRevoke, revokeAsSpender, isRevoked, isValid, getLastUpdatedPeriod, getBatchHash, MAGIC_SPEND, PUBLIC_ERC6492_VALIDATOR, PERMISSION_DETAILS_TYPEHASH, SPEND_PERMISSION_BATCH_TYPEHASH

### Verification workflow:
```bash
# 1. Get deployed selectors
CODE=$(cast code $ADDR --rpc-url $RPC)
echo "$CODE" | grep -oP '(?<=8063)[0-9a-f]{8}(?=14)' | sort -u > deployed_selectors.txt

# 2. Get local build selectors
forge inspect ContractName methodIdentifiers | grep -oP '[0-9a-f]{8}' | sort -u > local_selectors.txt

# 3. Diff
diff deployed_selectors.txt local_selectors.txt
# Extra in deployed → deployed is NEWER (audit deployed source from Blockscout)
# Missing in deployed → deployed is OLDER (repo updated after deploy)

# 4. Get verified source from Blockscout
curl -s "https://base.blockscout.com/api/v2/smart-contracts/$ADDR" | python3 -c "
import json, sys
d = json.load(sys.stdin)
print(f'Verified: {d.get(\"is_verified\")}')
print(f'Compiler: {d.get(\"compiler_version\")}')
with open('deployed_source.sol', 'w') as f:
    f.write(d.get('source_code', ''))
# Also save additional_sources (dependencies)
for a in d.get('additional_sources', []):
    print(f'  {a[\"file_path\"]} ({len(a.get(\"source_code\",\"\"))} chars)')
"
```

### Campaign hook identification (Flywheel pattern):
```bash
# Hooks can be COMBINED (multiple features in one deployment)
# Identify by unique selectors:
#   CashbackRewards: rewards(address,bytes32), maxRewardBasisPoints(address)
#   AdConversion: conversionConfigs(address,uint16), BUILDER_CODES()
#   BridgeReferralFees: builderCodes(), maxFeeBasisPoints()
# If a hook has selectors from MULTIPLE types → combined hook
```

## Echidna Targeted Invariant Pattern

For bugs that require specific operation sequences (not random fuzzing):

```solidity
// Model the EXACT bug pattern with state tracking
contract TargetedInvariant {
    uint120 public allocated;
    uint120 public distributed;
    uint120 public constant CAP = 50_000;

    // Model: allocate (correct validation)
    function doAllocate(uint120 amount) external {
        if (amount == 0) return;
        uint120 prev = distributed + allocated; // CORRECT for ALLOCATE
        if (prev + amount > CAP) return;
        allocated += amount;
    }

    // Model: send (BUGGY validation — ignores allocated)
    function doSendBuggy(uint120 amount) external {
        if (amount == 0) return;
        uint120 prev = distributed; // BUG: ignores allocated!
        if (prev + amount > CAP) return;
        distributed += amount;
    }

    // INVARIANT: total should never exceed cap
    function echidna_cap_invariant() external view returns (bool) {
        return uint256(allocated) + uint256(distributed) <= CAP;
    }
}
// Echidna finds: doAllocate(4568) + doSendBuggy(433) = 5001 > 5000
```

### Key insight: Echidna invariant must match the ACTUAL bug
- Wrong invariant: "solvency" (totalBorrows <= totalDeposits) → PASSES because liquidity check exists
- Right invariant: "no uncollateralized borrow" (borrowCount == 0) → FAILS immediately
- The invariant must encode what SHOULD be impossible, not just what's conserved

### Echidna harness pitfalls:
- `bound()` is Foundry-only — use manual if-bounds in Echidna harnesses
- `vm.prank()` not available — use `sender` array in config for multi-actor
- Constructor deploys fine (unlike Medusa) — can deploy sub-contracts
- Config: `testMode: property`, `testLimit: 100000`, `shrinkLimit: 10000`

## On-chain Event Decode (ERC-4337 full chain)

```bash
# Get recent events
cast logs --from-block $((LATEST - 5000)) --to-block $LATEST \
  --address $CONTRACT --rpc-url $RPC

# Decode event topics
# topics[0] = event signature hash
# topics[1:] = indexed params (addresses, uint256)
# data = non-indexed params (ABI-encoded)

# Decode a full ERC-4337 UserOp:
# 1. TX to EntryPoint (0x5FF137D4...) with selector 0x1fad948c = handleOps
# 2. Inside: UserOp.sender = SmartWallet address
# 3. UserOp.callData selector = executeBatch (0x34fcd5be)
# 4. Inside batch: target = protocol, selector = protocol function
# 5. Protocol emits event with business data

# Real example (Flywheel cashback):
# Bundler → EntryPoint.handleOps → SmartWallet.executeBatch → Flywheel.send(campaign, USDC, hookData)
# Event: Payout(campaign, token=USDC, recipient, amount=200000, extraData="cb_wallet")
```
