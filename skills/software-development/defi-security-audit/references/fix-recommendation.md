# Fix Recommendation

## Fix Recommendation
Code diff or pseudocode
```

### HackenProof submission workflow
- Fee: $5-7 per submission (varies by program)
- Category selection for economic/share-price bugs: **"Business Logic Errors"**
  - NOT "Price Manipulation" (usually means oracle manipulation)
  - NOT "DoS" (side effect, not root cause)
  - NOT "Access Control" (function is permissionless by design)
  - NOT "Token Leakage via Referer" (web security, not smart contract)
- Title format: `<function>() <Bug Type>: <Impact>` (e.g., "donateToTranche() Missing Inflation Protection Leads to LP Fund Loss")
- Validation Steps field: exact `cast` commands + `forge test` output
- Supporting files: upload the `.sol` PoC test file directly (strongest evidence)
- Vulnerability Details: include V1 vs V2 code comparison + on-chain verification math

### Platform fee comparison
| Platform | Fee | Refund? | Best for |
|----------|-----|---------|----------|
| Immunefi | $100 USDC (junior researchers) | Yes, if valid | Large bounties ($10k-$1M) |
| HackenProof | $5-7 per submit | No | Medium bounties, practice |
| Code4rena | Free | N/A | Competitive audits, build track record |
| Sherlock | Free | N/A | Competitive + insurance |
| Cantina | Free | N/A | Competitive (Spearbit) |

**Strategy for new researchers:** Build track record on free platforms (Code4rena, Sherlock) first → get valid findings → Immunefi fee drops/disappears at higher researcher levels.

### Reward expectations (Immunefi)
- **Critical:** $50k - $1.1M
- **High:** $5k - $50k
- **Medium:** $1k - $10k
- PoC required for max reward; capped at 30% without PoC.
- Reward is scaled by **Funds at Risk**: dormant protocol = minimal reward even for valid bug.

