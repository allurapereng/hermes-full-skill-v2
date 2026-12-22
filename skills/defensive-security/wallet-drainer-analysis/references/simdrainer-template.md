# SimDrainer — Full Attack Simulation Template

Complete Foundry test simulating the entire drainer attack flow.
Source: `superagent-v7/tools/drainer-evolusi/SimDrainer.t.sol`

## What it simulates

```
1. Deploy drainer from attacker wallet
2. Create 5 victims with different profiles (whale → degen)
3. Simulate phishing: vm.prank(victim) → approve unlimited
4. Scan: detect who approved, how much drainable
5. DrainOne: single victim, single token
6. DrainBatch: all victims × all tokens in 1 tx
7. DrainStealth: leave behind small amount (victim doesn't notice)
8. PartialAllowance: capped at approved amount
9. NoAllowance: safe user, nothing drained
10. Pause/Unpause mechanism
11. TransferOwnership: old owner locked out
12. FullAttackFlow: scan → batch drain → verify → selfdestruct
13. DrainToDifferentAddress: mule wallet (laundering sim)
```

## Key patterns

### MockERC20 with events
```solidity
contract MockERC20 {
    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);
    // mint(), approve(), transfer(), transferFrom() with allowance tracking
}
```

### Victim profiles (realistic distribution)
```solidity
// Whale: $50k USDC, 10 WETH, 5000 AERO
// Medium: $5k USDC, 2 WETH
// Small: $500 USDC, 0.5 WETH, 100 AERO
// NFT trader: $12k USDC, 3 WETH
// Degen: $200 USDC, 0.1 WETH, 50 AERO
```

### Phishing simulation
```solidity
function _phishingApprove(address victim) internal {
    vm.startPrank(victim);
    usdc.approve(address(drainer), type(uint256).max);
    weth.approve(address(drainer), type(uint256).max);
    aero.approve(address(drainer), type(uint256).max);
    vm.stopPrank();
}
```

### Test address pattern (avoid checksum errors)
```solidity
// ❌ address(0xAAAA0000...0001)  → Error 9429 (invalid checksum)
// ❌ address(0xVICTIM)           → Error 8936 (invalid hex)
// ✅ address(uint160(0x1001))    → always works
```

### Drain count calculation
```
5 victims × 3 tokens = 15 potential drains
BUT victim2 and victim4 have no AERO → 2 skipped
Actual drainCount = 13, not 15
```

### EIP-6780 selfdestruct test
```solidity
// ❌ Post-Cancun: extcodesize check fails (code NOT deleted)
// ✅ Assert ETH transfer instead:
vm.deal(address(drainer), 1 ether);
uint balBefore = attacker.balance;
vm.prank(attacker);
drainer.kill();
assertEq(attacker.balance, balBefore + 1 ether);
```

## Test results: 11/11 PASSED
