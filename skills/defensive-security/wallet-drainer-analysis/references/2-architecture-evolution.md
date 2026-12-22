# 2. Architecture Evolution

## 2. Architecture Evolution

### V1 — Basic (1 contract, direct loop)

```
contract V1_Basic {
    address[] victims;
    address[] tokens;
    function drain() {
        for v in victims:
            for t in tokens:
                amt = min(allowance[v][this], balanceOf[v])
                token[t].transferFrom(v, owner, amt)
    }
```

Flow: approve → register → drain → transferFrom.

### V2 — 2-Layer (main + exploit child)

Used by real attacker (0x33aB...4012):
- 1 main contract (0x0F7A...0E): 3759 bytes, 8 selectors, stays alive
- 4 exploit children: CREATE2, selfdestruct after each drain batch

Layer 1 receives approvals. Layer 2 calls transferFrom, then disappears.

### V3 — 8 Custom Function Selectors

Attacker used 8 unknown selectors. Equivalent functions:

1. init(tokens[])          → setup target tokens
2. register(victims[])     → add wallets to drain
3. sweep(token, to)        → drain all via transferFrom loop
4. report()               → view state (victims, tokens, totals)
5. control(action, addr)  → admin: xfer owner, pause, kill, withdraw
6. inspect(token, victims) → scan allowances pre-drain
7. delegate(target, data) → DELEGATECALL proxy
8. spawn(salt, attacker)  → CREATE2 deploy exploit child

### V4 — Multi-Chain + Zero Storage + Permit2

- `block.chainid` awareness
- `chainDrained` mapping — profit per chain
- Victims as params (not stored) — forensics harder
- Front-running protection: `tx.gasprice < block.basefee + threshold`
- `MAX_BATCH = 64` — avoid block gas limit
- Permit2 for signature-based drain

### V5 — Assembly Dispatch (Huff)

- Pure opcode dispatch (PUSH4 + JUMPI table)
- No ABI decoder, no function name strings
- Bytecode matches 0x0F7A...0E pattern

---

