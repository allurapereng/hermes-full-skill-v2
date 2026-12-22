# 27 Tools

## 27 Tools

### Scanners
1. **Contract Scanner** (CLI): `python3 contract_scanner.py <address> [rpc]`
2. **Full Scanner** (web3.py): bytecode + proxy + storage + metadata + access control + risk score
3. **Full Scanner** (ethers.js): same in JS

### Analyzers
4. **Bytecode Analyzer**: proper disassembly (skip PUSH data), selector extraction, opcode counts
5. **Storage Analyzer**: mapping slot calc, keccak slots, collision check
6. **CFG Reconstruction**: basic blocks, edges, loops, unreachable code
7. **Proxy Detector**: EIP-1967, ERC-1167, Beacon, Legacy, Custom

### Security
8. **State Override Sim**: attack simulation via eth_call + stateDiff
9. **Access Control Mapper**: test all functions for auth
10. **Reentrancy Detector**: CALL-before-SSTORE pattern (DAO hack)
11. **Donation Detector**: balanceOf(address(this)) / SELFBALANCE pattern
12. **Unprotected Init**: Parity-style init() check — `owner()==0` BARU menjadi kandidat bila `initialize()` benar-benar
    dapat dipanggil; kontrak yang sudah `renounceOwnership()` membalas revert untuk `initialize()`/selector acak, jadi
    kepemilikan kosong + init revert = terkunci, BUKAN takeover. Tambahkan juga penjaga **fallback catch-all**
    (kontrak yang membalas data untuk selector ACAK membuat `owner()`/`confirmAt()` palsu) sebelum menyebut kandidat.

### Forensics
13. **Token Flow Tracker**: transfer graph, circular detection
14. **MEV Sandwich Detector**: same-sender buy+sell around victims
15. **Whale Tracker**: large ETH/token movements
16. **Flash Loan Detector**: Aave, Balancer, UniV2 flash swaps
17. **Event Correlation**: multi-contract tx analysis
18. **Balance Change Tracker**: before/after per tx

### Monitoring
19. **Real-time Alerts**: whale, creation, upgrade, gas
20. **Mempool Analyzer**: pending tx patterns, bot detection
21. **Allowance Scanner**: unlimited approval detection

### Formal
22. **Storage Collision Proof**: all slots unique
23. **Proxy Slot Proof**: no collision with EIP-1967
24. **Flash Loan Impact Sim**: constant product price impact

### Cross-Chain
25. **Multi-chain Provider**: Ethereum + Base simultaneous
26. **Bridge Analyzer**: 8 bridges scanned
27. **Token Comparison**: same token across chains

