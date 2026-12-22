## 1. Storage Layout Discovery (No ABI Needed)

### Read raw storage slots
```bash
RPC=https://mainnet.base.org
CONTRACT=0x...

# Scan first N slots for non-zero values
for i in $(seq 0 30); do
  VAL=$(cast storage $CONTRACT $i --rpc-url $RPC 2>&1)
  if [ "$VAL" != "0x0000000000000000000000000000000000000000000000000000000000000000" ]; then
    echo "slot $i: $VAL"
  fi
done
```

### Find dynamic arrays (tranches[], owners[], etc.)
Dynamic arrays: length stored at slot N, elements at `keccak256(abi.encode(N))`.
```bash
for SLOT in 17 18 19 20 21 22; do
  HASH=$(cast keccak $(cast abi-encode "f(uint256)" $SLOT) 2>&1)
  LEN=$(cast storage $CONTRACT $SLOT --rpc-url $RPC 2>&1)
  ELEM=$(cast storage $CONTRACT $HASH --rpc-url $RPC 2>&1)
  if [ "$ELEM" != "0x0000000000000000000000000000000000000000000000000000000000000000" ]; then
    echo "slot $SLOT (len=$LEN) → data@$HASH: $ELEM"
    NEXT=$(python3 -c "print(hex(int('$HASH',16)+1))")
    ELEM2=$(cast storage $CONTRACT $NEXT --rpc-url $RPC 2>&1)
    echo "  +1: $ELEM2"
  fi
done
```

### Packed storage decoding
Many contracts pack multiple values in one slot:
```
slot 15: 0x00000de0b6b3a764000000009ebca9299006b37373e1e3a98914e927c50989a5
         ├─ upper 12 bytes: 0x00000de0b6b3a7640000 = 1e18 (minimumMargin)
         └─ lower 20 bytes: 0x9ebca929...89a5 (address)
```

---

