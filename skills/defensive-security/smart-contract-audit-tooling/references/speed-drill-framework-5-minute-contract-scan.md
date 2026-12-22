## Speed Drill Framework (5-Minute Contract Scan)

For rapid triage of contracts in multi-contract audits. Target: 140+ lines/min.

```
MINUTE 1: Surface scan
  - Contract name, inheritance chain, external functions (attack surface)
  - Modifiers (access control), events (state changes)

MINUTE 2: Money flow
  - Where does money come IN? Where does it go OUT?
  - Who controls the flow? What's the accounting?

MINUTE 3: Trust assumptions
  - Who is trusted? What can they do? Can trust be violated?

MINUTE 4: Edge cases
  - Zero amounts, max amounts, empty arrays, first/last user, reentrancy paths

MINUTE 5: Economic attacks (10 questions)
  1. Flash loan $1B — what can I exploit?
  2. Manipulate oracle 50% — profit?
  3. I'm malicious admin — max damage?
  4. I'm first user — can I rug others?
  5. Front-run every tx — profit per tx?
  6. Donate 1 wei — what breaks?
  7. Call public sync/update — effect?
  8. Governance attack — cost vs profit?
  9. Sandwich user — max extractable?
  10. I'm protocol B — can I exploit A?
```

### Red Flags (instant deep dive, <30s detection):
```
🔴 balanceOf() in accounting         🔴 No slippage protection
🔴 Public sync()/update()/skim()     🔴 Oracle without staleness check
🔴 Admin drain without limit         🔴 Governance without snapshot
🔴 Reward without time lock          🔴 delegatecall to non-immutable
🔴 Inconsistent state tracking       🔴 tx.origin auth
```

