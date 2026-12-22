# Why Fuzzers Miss Reentrancy & Flash Loans

Verified through 3 failed attempts to make Medusa/Echidna catch a deliberate reentrancy bug. This is a fundamental limitation, not a config error.

## The Experiment

Wrote `VulnerableVault` with a textbook reentrancy bug:
```solidity
function withdraw(uint256 amount) external {
    require(balances[msg.sender] >= amount, "insufficient");
    (bool ok,) = msg.sender.call{value: amount}("");  // external call FIRST
    require(ok, "failed");
    balances[msg.sender] -= amount;  // state update AFTER = reentrancy!
    totalDeposits -= amount;
}
```

Ran Medusa (50K calls, 4 workers) with solvency invariants. **Result: 14/14 PASS. Bug NOT caught.** Tried 3 variations. All passed.

## Why It Fails

### 1. Senders are EOAs
Medusa sends txs from `0x10000`, `0x20000`, `0x30000` — these are EOAs (externally owned accounts, no code). EOAs have no `receive()`/`fallback()`, so when the vault sends them ETH, there's no code to re-enter. Reentrancy requires a CONTRACT attacker with a `receive()` that calls back into `withdraw()`.

### 2. No initial state
The vault starts with 0 ETH. Senders have no ETH to deposit. So `withdraw()` always reverts "insufficient" — the fuzzer never reaches the vulnerable code path.

### 3. No attack planning
Fuzzers make random function calls. Reentrancy needs a specific sequence: `deposit → withdraw → receive() re-enters withdraw`. The fuzzer can't "plan" multi-step attacks — call sequences are random, not strategic.

### 4. Multi-contract wiring
Even deploying an attacker contract as a target doesn't work automatically:
- Attacker needs to know the vault address (`setVault()`)
- Medusa deploys contracts independently, doesn't wire them
- Attacker needs to be funded with ETH
- The fuzzer guesses `setVault(address)` randomly — almost never hits the right address

## What This Means

**A clean fuzz run is NOT evidence of safety.** Fuzzers prove the absence of arithmetic/invariant bugs, not the absence of reentrancy/flash-loan/oracle bugs.

These bug classes MUST be found by:
- Manual review (checks-effects-interactions pattern inspection)
- Slither's reentrancy detectors (better than fuzzing for this)
- Targeted Foundry PoC with a real attacker contract + `vm.deal` funding

## What Fuzzers ARE Good At

Verified: Medusa/Echidna caught 5 real bugs in a perp DEX practice contract, all in <1000 calls:
- AMM k-invariant not updated after trades (3 instances)
- Missing initial LP shares (first LP drains pool)
- Missing margin upper bound (pool drain via huge trade)

Pattern: fuzzers excel at **invariant violations** and **boundary conditions**, fail at **sequenced adversarial behavior**.

## Reproduction Recipe

To actually catch reentrancy with a fuzzer, you'd need:
1. Attacker contract as a fuzzing target
2. Pre-fund attacker via `targetContractsBalances` (Medusa)
3. Constructor-injected victim address (not runtime `setVault`)
4. `receive()` that re-enters
5. Invariant: `address(vault).balance >= vault.totalDeposits()`

Even then, coverage-guided fuzzing may not find the sequence reliably. Manual review + Slither is more dependable for reentrancy.
