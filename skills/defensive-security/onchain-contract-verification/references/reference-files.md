## Reference Files

- `references/arcadia-v2-findings.md` — Arcadia V2 on-chain verification findings
- `references/security-tool-pipeline-advanced.md` — Echidna stateful harness pattern, Slither custom detector code, Mythril offline bytecode workflow, Halmos access control proofs, tool coverage matrix
- `references/protocol-audit-methodology.md` — 9-protocol comparison table, systematic audit workflow, NAV vault patterns (ERC-7540), competitive audit target selection, Pendle/EigenLayer math edge cases
- `references/external-vault-liquidity-check.md` — verifying external ERC4626/yield vault withdrawal caps on-chain (maxWithdraw vs full position), bank-run aggregate check, strategy-type verification (docs vs on-chain swap detection). Confirmed MEDIUM-HIGH finding via this technique (Flying Tulip Spark vault caps).
- `references/unsellable-token-forensics.md` — why a token cannot be sold: holder `eth_call` transfer simulation, live-sell census with distinct callers, `isWhitelisted` caller-gate probe, EIP-7702 wallet check, calldata alignment + signed-intent signature detection, Uniswap V4 pool enumeration / fee & hook tax, user-facing answer contract
- `references/web3-ethers-onchain-analysis.md` — **EXPANDED**: 14-section web3.py + ethers.js security forensics toolkit (state override, bytecode disassembly, MEV detection, flash loan sim, storage collision, EIP-7702/4844, multicall, TWAP, 15 pitfalls)

