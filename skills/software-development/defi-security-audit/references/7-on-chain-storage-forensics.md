# 7. On-Chain Storage Forensics

## 7. On-Chain Storage Forensics

When source code has configurable parameters (VAS, offsets, thresholds), verify deployed values:

### Finding dynamic arrays in storage
```bash
# Dynamic array at slot N: length stored at N, data at keccak256(N)
# Compute data slot:
HASH=$(cast keccak $(cast abi-encode "f(uint256)" $SLOT))
# Read length:
cast storage $CONTRACT $SLOT --rpc-url $RPC
# Read first element:
cast storage $CONTRACT $HASH --rpc-url $RPC
# Read second element:
NEXT=$(python3 -c "print(hex(int('$HASH',16)+1))")
cast storage $CONTRACT $NEXT --rpc-url $RPC
```

### Verifying virtual shares / VAS parameter
```bash
# Get on-chain values
SUPPLY=$(cast call $TRANCHE "totalSupply()(uint256)" --rpc-url $RPC)
ASSETS=$(cast call $TRANCHE "totalAssets()(uint256)" --rpc-url $RPC)
RESULT=$(cast call $TRANCHE "convertToShares(uint256)(uint256)" 1000000 --rpc-url $RPC)

# Test VAS=0: expected = 1000000 * SUPPLY / ASSETS
# Test VAS=1e18: expected = 1000000 * (SUPPLY + 1e18) / (ASSETS + 1e18)
# Compare against on-chain RESULT to determine actual VAS value
```

### EIP-1167 minimal proxy detection
```bash
# Bytecode = 363d3d373d3d3d363d73<20-byte-impl-addr>5af43d82803e903d91602b57fd5bf3
# Implementation address is bytes 10-29 of the bytecode
cast code $PROXY --rpc-url $RPC  # 45 bytes = EIP-1167
# Read implementation from storage slot 0:
cast storage $PROXY 0 --rpc-url $RPC
```

### Gnosis Safe detection
```bash
# Selector 6a761202 = execTransaction (Gnosis Safe)
cast code $ADDR --rpc-url $RPC | grep -c "6a761202"
# Verify:
cast call $ADDR "getThreshold()(uint256)" --rpc-url $RPC
cast call $ADDR "getOwners()(address[])" --rpc-url $RPC
cast call $ADDR "nonce()(uint256)" --rpc-url $RPC
```

