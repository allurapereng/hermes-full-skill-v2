## 10. Gas Economics

**Only the attacker pays gas for draining.** Victims pay gas only for the phishing approve tx (which they think is a mint/claim).

| Step | Who pays | Gas (approx) | Cost (Base) | Cost (ETH mainnet) |
|------|----------|-------------|-------------|-------------------|
| Deploy drainer | Attacker | 500k-1M | $0.01-0.05 | $5-50 |
| Victim approve (phishing) | Victim | ~46k/token | $0.002 | $2-5 |
| drainBatch (N victims) | Attacker | ~50k/victim | $0.002/victim | $2-10/victim |
| Selfdestruct | Attacker | ~26k | $0.001 | $1-3 |

**All transferFrom calls execute inside 1 transaction.** Attacker calls `drainBatch()` once, the contract loops internally. NOT N separate transactions.

**Multi-chain:** attacker must hold gas token on EACH chain independently (ETH on Base/Arb, POL on Polygon, BNB on BSC). Most drainers focus on L2s where gas is <$1 total for hundreds of victims.

**Permit2 zero-gas attack:** victim signs an off-chain message (looks like "Sign message" in MetaMask, NOT an approve popup). Attacker submits permit + drain in 1 tx. Victim never sees an "approve" confirmation — most dangerous vector.

**ROI example (112 wallets, Base):**
```
Attacker cost: deploy $0.05 + drain $0.50 = $0.55
Revenue: 112 × $1.5 = $168
ROI: ~300x
```

---

