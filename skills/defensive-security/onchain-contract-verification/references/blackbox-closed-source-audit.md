# Black-Box Audit of Closed-Source Protocols

When GitHub repos are private and Etherscan needs API keys, audit via on-chain probing + bytecode reverse engineering.

## Workflow: Map → Extract → Probe → Trace → Storage → Oracle → SPOF

### Step 1: Map contract system
```bash
RPC=https://ethereum-rpc.publicnode.com
# Proxy detection (EIP-1967)
cast storage $TOKEN 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc --rpc-url $RPC  # impl
cast storage $TOKEN 0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103 --rpc-url $RPC  # admin
# Admin type check
cast code $ADMIN --rpc-url $RPC | wc -c  # >2 = contract (Gnosis Safe)
cast call $ADMIN "getThreshold()(uint256)" --rpc-url $RPC
cast call $ADMIN "getOwners()(address[])" --rpc-url $RPC
```

### Step 2: Extract + identify selectors
```bash
cast code $IMPL --rpc-url $RPC > /tmp/bc.txt
python3 -c "
with open('/tmp/bc.txt') as f: bc=f.read().strip()[2:]
sels=set(); i=0
while i<len(bc)-9:
    if bc[i:i+2]=='63': sels.add('0x'+bc[i+2:i+10]); i+=10
    else: i+=2
for s in sorted(sels): print(s)
"
# Lookup via 4byte.directory
for sel in $SELECTORS; do
  curl -s "https://www.4byte.directory/api/v1/signatures/?hex_signature=$sel" | \
    python3 -c "import json,sys; d=json.load(sys.stdin); r=d.get('results',[]); print(r[0]['text_signature'] if r else 'UNKNOWN')"
done
```

### Step 3: Probe functions on-chain
```bash
# Identified functions
cast call $C "totalSupply()(uint256)" --rpc-url $RPC
cast call $C "paused()(bool)" --rpc-url $RPC
# Unknown selectors (no args = view)
for sel in 0xUNK1 0xUNK2; do
  R=$(cast call $C "$sel" --rpc-url $RPC 2>&1)
  [[ "$R" != *"Error"* ]] && echo "$sel → $R"
done
```

### Step 4: Trace function bodies
```bash
cast disassemble $(cat /tmp/bc.txt) > /tmp/disasm.txt
# Find selector entry → EQ → PUSH2 → JUMPI → destination
grep -n "PUSH4 0xSELECTOR" /tmp/disasm.txt
# At destination: look for SSTORE (writes), SLOAD (reads), STATICCALL (external)
# Find all writes to a slot:
grep -n "PUSH1 0xSLOT" /tmp/disasm.txt  # then check context for SSTORE
```

### Step 5: Map storage layout
```bash
for i in $(seq 0x90 0xa0); do
  echo "Slot $i: $(cast storage $C $i --rpc-url $RPC)"
done
# Correlate: if function X returns V and slot N = V → function reads slot N
```

### Step 6: Discover oracle/rate source
```bash
# From bytecode: find STATICCALL targets
# Trace what contract is called, what selector
# Probe that contract for rate/price functions
# Verify rate linearity:
cast call $POOL "getAmount(address,uint256)(uint256)" $ASSET 1e18 --rpc-url $RPC
cast call $POOL "getAmount(address,uint256)(uint256)" $ASSET 2e18 --rpc-url $RPC
# 2x input → 2x output = linear (no volume manipulation)
```

### Step 7: Identify single points of failure
- Same admin for token + pool + oracle + config? → 1 compromise = total loss
- Rate externally SET (stored slot) vs computed on-chain? → centralization risk
- Timelock on upgrades? Rate bounds check? Period caps?
- Admin = EOA (dangerous) vs multisig (safer)?

## Kelp DAO Case Study (2026-07-30)

```
Architecture (reconstructed from bytecode):
  rsETH = mintable ERC20 (NOT share-based, NOT ERC4626)
  → Inflation attack class: NOT APPLICABLE
  → Security depends entirely on: mint access control + oracle accuracy

  Rate = externally SET by oracle (slot 0x98 of oracle contract)
  → NOT computed from Chainlink (Kelp oracle: stETH=1.0, Chainlink: stETH=0.9998)
  → Rate jumped 16.5% in one update (0.924 → 1.077) — discrete, not gradual
  → No visible on-chain bounds check

  Period cap: 5000 ETH/24h (slot 0x97=cap, 0x98=minted this period, 0x99=periodStart)
  → Resets on first mint after 24h gap (not fixed UTC)

  Single Gnosis Safe admin (0xb61e...dc78) for ALL contracts:
    rsETH token, deposit pool, oracle, LRTConfig
  → 1 multisig compromise = total system compromise

  7 node delegators (max 20) for EigenLayer restaking
  Deposit pool holds: 5104 stETH + 50 ETHx + 220 ETH (~$18M buffer)
```

### Exploit paths (all require prior compromise):
1. **Rate setter compromise** → set rate=0.001 → mint 1000x rsETH → dump ($1.5B)
2. **Admin upgrade** → malicious impl → unlimited mint or drain pool
3. **Deposit reentrancy** → unverifiable without source (11K lines disassembly)
4. **Node delegator compromise** → steal staked ETH → undercollateralization

### Critical pitfall: Slot misidentification
⚠️ Slot 0x98 was initially misidentified as "rate" because getter 0x4a9d4c47 returned 1.170254.
Actually: slot 0x98 = "minted this period" (1.17 ETH). The "rate" (1.0769) was on the ORACLE contract (slot 2).
Lesson: ALWAYS cross-validate by checking if mint/period logic also writes to the same slot.
