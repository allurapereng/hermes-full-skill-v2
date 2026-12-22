# web3.py / ethers.js Security Forensics Toolkits

## web3.py / ethers.js Security Forensics Toolkits

For programmatic on-chain analysis (beyond `cast` CLI), see `references/web3-ethers-onchain-analysis.md` — a comprehensive 14-section reference built through 20+ progressive drills covering:

1. **Provider setup** with fallback RPC chain (Ankr now requires API key!)
2. **Core API** — both web3.py and ethers.js side by side
3. **Storage analysis** — mapping slots, nested mappings, packed storage decode, collision detection
4. **Proxy detection** — all 5 types (EIP-1967, ERC-1167, Beacon, Legacy, Custom)
5. **State override attack simulation** — test access control via `eth_call` + `stateDiff`
6. **EVM bytecode analysis** — proper disassembly (skip PUSH data!), selector extraction, CEI analysis, opcode counts
7. **Flash loan impact simulation** — constant product price impact calculator
8. **MEV/sandwich detection** — same-sender swap pattern, bot nonce analysis, Flashbots bribe detection
9. **EIP-7702/4844 detection** — delegated EOAs, blob txs
10. **Multicall3 batch reads** — `.staticCall()` pattern
11. **Wallet & signing** — HD derivation, EIP-191/712, signature malleability, raw tx construction
12. **Uniswap V3 TWAP** — slot0 tick → price, observe() for TWAP
13. **Advanced forensics** — eth_getProof, balance tracking, token flow graphs, circular flow detection, mempool analysis
14. **15 critical pitfalls** — all learned through actual failures

**Key lesson**: Raw byte scanning for opcodes (e.g., counting `0xff` for SELFDESTRUCT) gives FALSE POSITIVES because PUSH32 data can contain any byte value. Always use proper disassembly that skips PUSH data bytes.

