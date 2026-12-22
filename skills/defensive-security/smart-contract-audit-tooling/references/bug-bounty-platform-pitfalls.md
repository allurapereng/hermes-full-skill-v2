## Bug Bounty Platform Pitfalls

### Scope Check FIRST (before any audit work)
**Always verify the bounty targets SMART CONTRACTS, not node/infrastructure code.** Cantina/Immunefi bounties for L1/L2 chains (e.g., Monad "Consensus & Execution Bug Bounty") target Rust/Go/C++ node binaries, NOT Solidity. These require completely different tooling (fuzzing node binaries, P2P protocol analysis, consensus fault injection). Starting a Solidity audit workflow on a node bounty wastes hours.

**Quick check:** Read the "Smart Contracts in Scope" table. If it lists contract addresses + Solidity source → smart contract bounty. If it says "node binary", "consensus layer", "execution client" → infrastructure bounty (skip or use different approach).

### Sherlock: contests ≠ bug bounties
Sherlock has TWO separate systems with different endpoints:
- **Contests**: `https://audits.sherlock.xyz/api/contests` — time-limited competitive audits
- **Bug bounties**: `https://audits.sherlock.xyz/bug-bounties/<id>` — ongoing programs (no deadline)

Querying `/api/contests` and seeing "ended" does NOT mean the bug bounty is closed. Always check the bug bounty URL directly. A $16M Usual Labs bounty was wrongly declared "ended" by checking only the contests endpoint.

### Cantina (Spearbit's platform)
- 54+ live bounties, $66M+ total payouts
- Top bounties: Uniswap $15.5M, Reserve $10M, Euler $7.5M
- Most require $20 deposit + Cantina-triaged
- URL: `https://cantina.xyz/opportunities`

