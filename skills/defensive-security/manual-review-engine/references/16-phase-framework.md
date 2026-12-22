# 16-PHASE FRAMEWORK

## 16-PHASE FRAMEWORK

### Phase 1: MAP THE MONEY (2 min)
- Where does money ENTER? (deposit, stake, supply, mint, bridge)
- Where does money EXIT? (withdraw, unstake, borrow, claim, liquidate)
- Where does money MOVE? (transfer, swap, invest, harvest)
- Who controls each exit? (permissionless? admin? timelock?)
- Draw diagram: boxes = contracts, arrows = money flow

### Phase 2: FIND THE LIES (5 min)
- Find INVARIANTS: totalX == sum(individual X)
- Check EVERY function that modifies both totalX and individual X
- Look for: `totalX -= (amount - fee)` ≠ `individual -= amount` → DRIFT
- Check: balanceOf-based accounting + donate/receive = inflation attack
- Check: internal balance tracker (strategyBalance) vs actual token movement

### Phase 3: FOLLOW STALE STATE (5 min)
- Find update/settle/accrue functions
- Check: does EVERY state-changing function call the update first?
- #1 bug source: function that SHOULD call update but DOESN'T
- Common: harvestYield() skips _settleEpoch(), unstake() skips _accrueInterest()

### Phase 4: BREAK COMPOSITION (3 min)
- External call BEFORE state update (CEI violation)?
- Hook/callback after state change — can it manipulate oracles?
- Cross-contract: A calls B calls A (reentrancy across contracts)?
- Arbitrary .call() to user-controlled address?

### Phase 5: THINK LIKE ATTACKER (3 min)
- Something for nothing? (mint without deposit)
- Something twice? (double claim, double withdraw)
- Someone else loses so I gain? (dilute stakers, inflate share price)
- Flash loan amplification? (1-block capital → outsized impact)
- Repeatable? (one-time = MEDIUM, repeatable = CRITICAL)
- Profit after gas? (if profit < gas, not exploitable)

### Phase 6: PATTERN SCAN (2 min)
- tx.origin authentication
- delegatecall to non-immutable target
- selfdestruct
- unchecked arithmetic blocks
- Division before multiplication
- Missing zero-address checks

### Phase 7: CROSS-CONTRACT ANALYSIS (v2)
- Build call graph: A→B→A cycles = cross-contract reentrancy
- External state dependency: reads balanceOf/getPrice from other contract
- Can that external state be manipulated within 1 tx?

### Phase 8: MULTI-TX ATTACKS (v2)
- Setup function writes state → exploit function reads it (2 txs)
- Epoch/period boundary: harvest/claim skips settlement
- No timelock between setup and exploit = exploitable

### Phase 9: ORACLE MANIPULATION (v2)
- Spot price without TWAP = flash-loan manipulable
- Missing staleness check (updatedAt)
- Single oracle source (no fallback)
- Oracle value used without bounds check (price > 0, < max)

### Phase 10: GOVERNANCE & TIMELOCK (v2)
- Governance without timelock = instant malicious execution
- Admin functions without timelock = key compromise = instant rug
- Flash-loan voting: balanceOf-based voting power without snapshot/lock
- Pause/unpause without delay

### Phase 11: ERC-4626 CHECKS (v2)
- First depositor inflation attack (no virtual shares/offset)
- totalAssets() uses balanceOf = manipulable via donation
- Missing deposit/mint limits (no circuit breaker)
- Wrong rounding direction (RoundUp in convertToShares = favors user)

### Phase 12: PROXY & UPGRADE (v2)
- Storage collision: no __gap or ERC-7201 namespaced storage
- Unprotected upgrade function (no onlyOwner)
- Re-initialization: initialize() without initializer modifier
- UUPS implementation not locked (_disableInitializers missing)

### Phase 13: CROSS-CHAIN BRIDGE (v2)
- Message replay: no nonce/executed tracking
- Unvalidated source chain (srcChainId without allowlist)
- No rate limiting / daily cap on bridge
- LayerZero compose message ordering
- For a **proof/light-client bridge** (BEEFY, IBC, attestation sets) read
  `references/bridge-light-client.md` before touching code: exact digest parsing, quorum `n-(n-1)/3`
  with strict `>`, Fiat-Shamir seed covering the bitfield hash, monotonic validator-set rotation,
  agent/executor auth, upgrade codehash. Copy the program's prose OOS (origin checks, adaptor EOA
  access, privileged roles) into the ledger first or the round is wasted.

### Phase 14: INTEREST RATE MODEL (v2)
- Unchecked arithmetic in rate calculation (overflow)
- Rate subtraction can underflow → interest stops
- Mixed compound/simple interest = arbitrage

### Phase 15: ROUNDING DIRECTION (v2)
- mulDiv with RoundUp in deposit/withdraw = favors user (should favor protocol)
- Multiple divisions in one expression = precision loss
- ERC-4626 spec: convertToShares/convertToAssets must round DOWN

### Phase 16: SLITHER INTEGRATION (v2)
- Load Slither JSON output (--slither flag)
- Cross-reference: Slither HIGH/MEDIUM findings as ENTRY POINTS
- Filter known FP patterns (arbitrary-send-eth on wallet, weak-prng for time)
- Remaining findings → manual deep-dive surrounding code

