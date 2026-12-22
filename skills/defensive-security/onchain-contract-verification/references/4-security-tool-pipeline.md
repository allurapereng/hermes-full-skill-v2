## 4. Security Tool Pipeline

### Install
```bash
pip install slither-analyzer mythril halmos
# Echidna binary:
curl -sL https://github.com/crytic/echidna/releases/download/v2.2.6/echidna-2.2.6-x86_64-Linux.tar.gz | tar xz
mv echidna /usr/local/bin/
```

### Pipeline order (fast → deep)
```bash
slither src/ --json slither.json --filter-paths "test|mock|lib"     # seconds
halmos --contract MyTest --solver z3                                # seconds-min
echidna src/ --contract Fuzz --test-mode property --test-limit 100000  # min-hours
python3 -m mythril analyze src/Critical.sol --execution-timeout 300    # minutes
forge test --fuzz-runs 10000                                        # regression
```

### Halmos patterns
```solidity
// check_ prefix for properties
function check_bounded(uint256 x, uint256 y) public {
    vm.assume(y != 0);
    assert(x / y <= x);  // PROVEN for all inputs
}
// Access control (no expectRevert — use assert(false))
function check_only_owner(address caller) public {
    vm.assume(caller != owner);
    vm.prank(caller);
    contract.adminFn();
    assert(false);  // "all paths reverted" = PROVEN SAFE
}
```

### Halmos limitations
- ❌ `vm.expectRevert()`, `vm.expectEmit()`, `vm.mockCall()` NOT supported
- ✅ `vm.prank()`, `vm.assume()`, `vm.deal()`, `vm.warp()` work

---

