# Economic Attack Patterns — 10 Post-Mortems + Audit Checklist

## 10 Attack Categories (from real exploits 2022-2025)

| # | Pattern | Example | Root Cause | Detection Question |
|---|---------|---------|------------|-------------------|
| 1 | Flash loan + governance | Beanstalk ($182M) | No voting snapshot | "Can voting power change in 1 tx?" |
| 2 | Donation/inflation | Euler ($197M), Basin | balanceOf-based pricing | "Can balance change without mint/burn?" |
| 3 | Oracle manipulation | Mango ($114M), BonqDAO ($120M) | Spot price, thin liquidity | "Cost to move price 10% vs profit?" |
| 4 | Compiler bug | Curve Vyper ($70M) | Reentrancy lock codegen | "Compiler version has known CVEs?" |
| 5 | Key compromise | Multichain ($126M), Orbit ($82M) | Single key controls all | "Can 1 key drain everything?" |
| 6 | Flash loan + reward claim | Penpie ($27M) | No time lock on rewards | "Can I claim without staking time?" |
| 7 | Leverage + oracle | Level Finance ($1M) | Manipulable oracle + leverage | "Leverage × oracle error > deposit?" |
| 8 | Cross-function reentrancy | Various | Per-function guard | "Guard covers ALL state-changing fns?" |
| 9 | Rounding exploitation | Various | Div before mul | "Who absorbs truncation loss?" |
| 10 | Cross-chain replay | Various | No chainId in EIP-712 | "Domain separator includes chainId?" |

## Economic Audit Checklist (10 mandatory questions per contract)

```
1. "Flash loan $1B — what can I exploit?"
2. "Manipulate oracle 50% — profit?"
3. "I'm malicious admin — max damage?"
4. "I'm first user — can I rug others?"
5. "Front-run every tx — profit per tx?"
6. "Donate 1 wei — what breaks?"
7. "Call public sync/update — effect?"
8. "Governance attack — cost vs profit?"
9. "Sandwich user — max extractable?"
10. "I'm protocol B — can I exploit A?"
```

## Solady ReentrancyGuardTransient — L2 Assembly Analysis

On L2 chains (chainid ≠ 1), the guard uses SSTORE/SLOAD with a non-obvious unlock:

```
Slot: 0x8000000000ab143c06 (72 bits, high bit set)
LOCK:   sstore(slot, address())     → value = contract address
UNLOCK: sstore(slot, slot)          → value = slot NUMBER
CHECK:  eq(sload(slot), address())  → locked if value == contract address
```

**Why safe:** Slot number (72-bit with bit 71 set) can never equal a 160-bit contract address in practice. Deploying a contract at that address requires a keccak256 preimage (computationally infeasible).

**Z3 proof:** `slot == contract_addr` is SAT theoretically but requires keccak256 preimage → INFO severity only.

## Z3 BitVec Proof Template (bit-exact for uint120)

```python
from z3 import *
BV = 128  # uint120 fits in 128 bits
payment = BitVec('payment', BV)
bps = BitVec('bps', BV)
cap = UDiv(payment * bps, BitVecVal(10000, BV))
# ALL comparisons must be UNSIGNED: ULT, ULE, UGT, UGE, UDiv
s.add(ULT(payment, BitVecVal(2**120, BV)))
```

**Key:** Use `UDiv` not `/`, `ULT` not `<`. Signed ops give wrong results for large values.

## Echidna Targeted Invariant (prove a specific bug)

Write a model contract replicating the buggy logic, fuzz for machine-verified counterexample:
- Include both buggy and correct variants
- Invariant should FAIL on buggy path, PASS on correct path
- Echidna finds counterexample in <1000 calls for simple logic bugs
- Include the counterexample sequence in the bug report

## Cantina Bounty Submission Notes

- Target asset: use the protocol name from the scope table (e.g., "Flywheel")
- If not in dropdown: select "Other" and specify in description
- Severity: use their Impact × Likelihood matrix
- Tier 1 MEDIUM = max $5,000
- Form may not have file upload — paste PoC code inline in description
- Title: no parentheses, concise (e.g., "CashbackRewards maxRewardBps cap bypass via allocate and send inconsistency")
