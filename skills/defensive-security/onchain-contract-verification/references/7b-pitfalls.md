## 7b. Pitfalls

1. **web3.py v7.16 works well** for programmatic analysis (storage reads, state override, event queries, bytecode analysis). Use `cast` CLI for quick one-off reads; use web3.py/ethers.js for scripted multi-step forensics. See `references/web3-ethers-onchain-analysis.md` for the full toolkit.
2. **Basescan API V2 needs key**. Use `cast` + storage reads instead.
3. **Cloudflare blocks** bug bounty platforms from CLI. User checks scope manually.
4. **GitHub private repos**: try alternative names (`lending-v2`, `contracts`).
5. **EIP-1167 proxies**: standard calls revert on proxy. Read slot 0 for implementation.
6. **VAS verification at scale**: large supply/assets makes VAS=0 and VAS=small look identical. Test `convertToShares(1)` for differentiation.
7. **Dynamic array slots**: `cast keccak $(cast abi-encode "f(uint256)" $SLOT)` to compute data location.
8. **Mythril RPC flags**: `--rpc` expects `HOST:PORT` not a URL. Easier: download bytecode with `cast code` first, then `python3 -m mythril analyze -f bytecode.txt --bin-runtime`.
9. **Echidna input bounding**: Echidna generates max uint256 values. Always bound: `amt = (amt % MAX) + 1`. Skip invalid states with `if (bal == 0) return;` instead of reverting.

