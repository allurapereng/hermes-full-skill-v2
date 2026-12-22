## Z3 Counterexample Validity (CRITICAL pitfall)

**Z3's `Int` division truncates toward zero. Solidity's `mulDivDown` floors. These differ for negative intermediate values.** When Z3 reports a counterexample involving division:

1. **ALWAYS re-check with the actual Solidity rounding mode.** Example: Z3 said "liquidation bonus can exceed maxBonus" — but re-checking with `mulDivDown` (floor) proved it CANNOT exceed. The Int division artifact created a false positive.
2. **ALWAYS check reachability.** Z3 found "inflation attack possible" with `totalShares=1, totalAssets=1e24` — but reaching that state requires `Hub.add()` to mint 0 shares, which has `require(shares > 0)` → unreachable.
3. **Pattern:** After any Z3 `sat` result, add constraints modeling the state transitions that would be needed to reach the counterexample state. If the extended solver returns `unsat`, the counterexample is an artifact.

```python
# Step 1: Find counterexample
s.add(property_violated)
if s.check() == sat:
    # Step 2: Check reachability
    s2 = Solver()
    s2.add(property_violated)
    s2.add(state_transition_constraints)  # model how state gets here
    if s2.check() == unsat:
        print("Z3 artifact — state unreachable")
    else:
        print("REAL BUG — reachable counterexample")
```

