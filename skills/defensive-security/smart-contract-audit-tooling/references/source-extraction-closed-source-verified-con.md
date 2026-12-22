# Source Extraction (closed-source / verified contracts)

## Source Extraction (closed-source / verified contracts)

When auditing deployed contracts without a public repo, pull verified source from a block explorer. Try sources in this order:

### Fallback chain (2026-07 status):
```
1. GitHub org repos          — best: full source + tests + configs
2. Blockscout API (per-chain) — free, no key. BUT: some chains' APIs are unreliable
3. Sourcify V2 metadata      — confirms verification exists but NO /files endpoint
4. Sourcify V1 /files        — ⚠️ BROWNOUT until 2027-01-08 (returns 503)
5. Etherscan V2              — requires API key (free tier available)
6. Web Archive (docs sites)  — contract addresses + names, rarely source
7. Bytecode analysis         — last resort: pyevmasm disassembly + 4byte.directory
```

### Blockscout (free, no key — but chain-dependent reliability):
```bash
# Ethereum mainnet: reliable
curl -s "https://eth.blockscout.com/api/v2/smart-contracts/$IMPL_ADDR"
# Sonic (chainId 146): UNRELIABLE — returned "default backend - 404" for all API calls (Jul 2026)
# Always test with a known contract first before relying on it
```

### Sourcify V2 (metadata only — NO source files):
```bash
# Returns: matchId, match type, verifiedAt — but NOT source code
curl -s "https://sourcify.dev/server/v2/contract/$CHAIN_ID/$ADDR"
# V1 /files endpoint: BROWNOUT until 2027-01-08
# GitHub repo (ethereum/sourcify): does NOT store contract sources
```

### EIP-1967 proxy detection via RPC (works everywhere):
```bash
# Read implementation slot directly — no explorer needed
curl -sL -X POST "$RPC" -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"eth_getStorageAt","params":["'$PROXY'","0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc","latest"],"id":1}'
# Non-zero result = proxy. Extract last 40 hex chars as impl address.
```

### Function identification from bytecode (when source unavailable):
```bash
# 1. Get bytecode via RPC eth_getCode
# 2. Extract PUSH4 selectors with pyevmasm
# 3. Look up selectors on 4byte.directory:
curl -s "https://www.4byte.directory/api/v1/signatures/?hex_signature=0x4f5e8085"
# Returns: "putManager()" — reveals contract interface
```

### Web Archive for contract address discovery:
```bash
# When docs site is behind Cloudflare/Vercel checkpoint:
curl -sL "https://web.archive.org/web/2026/https://docs.protocol.com/contract-addresses/" \
  | python3 -c "import sys,re; [print(a) for a in dict.fromkeys(re.findall(r'0x[a-fA-F0-9]{40}', sys.stdin.read()))]"
```

**Pitfall:** Blockscout extraction lacks build config/remappings, so Aderyn/Slither may fail on missing OZ deps. Run `forge install OpenZeppelin/openzeppelin-contracts` + set up `remappings.txt` before running static analysis.

**Pitfall:** When source is completely inaccessible for core contracts, audit what IS available (token, escrow, peripheral contracts) and make an honest skip/pivot recommendation. Don't waste hours trying 10 explorer variants — set a time budget (15 min) for source retrieval, then decide.

