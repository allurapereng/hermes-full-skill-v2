# Governance — Governor + TimelockController

## Governance — Governor + TimelockController

### Governor Architecture (825 lines core + 16 extensions)
- ProposalCore: proposer, voteStart(uint48), voteDuration(uint32), executed, canceled, etaSeconds
- `onlyGovernance` uses DoubleEndedQueue for call tracking (prevents timelock proposers from bypassing governance)
- EIP-712 ballot signing with per-voter nonces (ERC-1271 compatible for contract wallets)
- ProposalId = keccak256(targets, values, calldatas, descriptionHash) — NO chainId, NO governor address
- `execute()` sets `executed = true` BEFORE external calls (CEI)

### Governor Attack Vectors (audit these)
- [ ] **Flash Loan Governance**: votingDelay = 0 → propose + vote same block. Check votingDelay >= 1.
- [ ] **Proposal Frontrunning**: no `#proposer=0x...` suffix → attacker frontruns with same proposal. Check `_isValidDescriptionForProposer()`.
- [ ] **Timelock Bypass**: no timelock → execute() is immediate. Check GovernorTimelockControl is inherited.
- [ ] **Quorum Manipulation**: GovernorVotesQuorumFraction uses % of supply → burn tokens to lower quorum. Check uses `getPastTotalSupply()` (checkpoint, not current).
- [ ] **Parameter Manipulation**: GovernorSettings setters must be `onlyGovernance`. Check votingDelay/votingPeriod/proposalThreshold can't be changed without proposal.
- [ ] **Reentrancy in Execution**: proposal targets malicious contract that re-enters governor. Mitigated by `executed = true` before calls + `_governanceCall` queue.
- [ ] **SuperQuorum + Override conflict**: GovernorSuperQuorum closes voting early, preventing GovernorCountingOverridable token holders from overriding delegate votes.

### TimelockController Audit Checks
- Roles: PROPOSER, EXECUTOR, CANCELLER (separated since v4.9 — earlier had PROPOSER only)
- [ ] `EXECUTOR_ROLE` granted to `address(0)`? → ANYONE can execute (open role pattern via `onlyRoleOrOpenRole`)
- [ ] `minDelay` > 0? Check on-chain: `cast call $TIMELOCK "getMinDelay()(uint256)" --rpc-url $RPC`
- [ ] `updateDelay()` only callable by timelock itself (self-administered) — cannot be called directly
- [ ] `DEFAULT_ADMIN_ROLE` — who holds it? Should be renounced after initial setup (self-admin via timelock)
- [ ] Batch execution is atomic — if one call fails, entire batch reverts
- [ ] `execute()` has NO explicit reentrancy guard — relies on `_afterCall()` checking Ready state (safe by design but verify in context)

### Governor Extension Quick Reference
| Extension | What it does | Key audit point |
|-----------|-------------|-----------------|
| GovernorCountingSimple | For/Against/Abstain | Abstain counts toward quorum, NOT success |
| GovernorCountingFractional | Split votes (ERC-6947) | Check weight accounting across options |
| GovernorCountingOverridable | Token holders override delegate | Override only after delegate votes |
| GovernorVotes | Token-based (ERC-5805) | Snapshot at proposal creation, not vote time |
| GovernorVotesQuorumFraction | Quorum = % of past supply | Uses checkpoints (safe) |
| GovernorSettings | Configurable delay/period/threshold | Setters must be onlyGovernance |
| GovernorTimelockControl | OZ TimelockController | _executor() = timelock address |
| GovernorPreventLateQuorum | Extend deadline on late quorum | Check max extension bound |
| GovernorSuperQuorum | Early pass if super quorum | Conflicts with Overridable |
| GovernorProposalGuardian | Cancel any proposal | Centralization risk |
| GovernorStorage | On-chain proposal enumeration | Extra gas, useful for UIs |
| GovernorTimelockAccess | AccessManager integration | Per-function delays |
| GovernorCrosschain | Execute on remote chains | Replay protection, gateway trust |

### Votes System (delegation + checkpoints)
- Uses `Checkpoints.Trace208` — voting power capped at 2^208-1
- MUST delegate to self to vote directly (common UX mistake)
- `getPastVotes()` uses binary search through checkpoints
- Clock modes: blockNumber (default) or timestamp (override `clock()` + `CLOCK_MODE()`)
- `_transferVotingUnits()` must be called in token's `_update()` for correct tracking

### Dangerous Governor Configuration (instant red flag)
```solidity
// If you see this → flash loan governance attack is trivial:
function votingDelay() returns (uint256) { return 0; }
function votingPeriod() returns (uint256) { return 1; }
function quorum(uint256) returns (uint256) { return 0; }
// + no timelock, no proposalThreshold
```

