# 4. Bug Bounty Submission

## 4. Bug Bounty Submission

### Where to submit
- **Immunefi** (largest DeFi bug bounty)
- **HackenProof**
- **YesWeHack** (European, Swiss Post, etc.)
- **GitHub Security Advisory** (for projects without formal programs)
- **Discord security channels**

### Contest Discovery APIs (find live contests programmatically)

**Sherlock (works without auth):**
```bash
curl -s "https://audits.sherlock.xyz/api/contests?per_page=20" | python3 -c "
import json,sys,time
d=json.load(sys.stdin); now=time.time()
for c in d.get('items',[]):
    s,e=c.get('starts_at',0),c.get('ends_at',0)
    st='🟢LIVE' if s<now<e else '⏳SOON' if now<s else '❌DONE'
    print(f\"{st} | {c.get('title')} | \${c.get('rewards',0):,} | ends {time.strftime('%Y-%m-%d',time.gmtime(e))}\")
"
```

**Code4rena (GitHub API):**
```bash
curl -s "https://api.github.com/orgs/code-423n4/repos?sort=created&direction=desc&per_page=10"
# Check: archived=false + has_issues=true = possibly live
# VERIFY on code4rena.com/audits (JS-rendered, needs Playwright to scrape)
```

**Key lesson:** Always verify contest is LIVE before auditing. GitHub `archived=false` doesn't mean submissions are open. Check the platform website.

**CRITICAL: Sherlock CONTEST ≠ Sherlock BUG BOUNTY.** The `/api/contests` endpoint only lists contests (which have deadlines and get archived). Bug bounties are ONGOING with no deadline. Check `https://audits.sherlock.xyz/bug-bounties/<id>?tab=scope` directly. Confirmed: Usual Labs contest ended March 2025 but bug bounty #56 ($16M max) still live July 2026. Bug bounties require coded PoC.

### Finding Pattern Taxonomy (from 5 CD reports, 100+ findings)
```
35% — State machine / lifecycle errors (state not cleared, bypass, stale data)
25% — Economic / accounting errors (infinite debt, fee bypass, value creation)
15% — Oracle / external data (replay, stale, manipulation, inverted price)
15% — Access control / trust (unbounded operator, role collusion)
10% — Fix review regressions (fix introduces NEW vulnerability)
```
Full taxonomy with per-protocol breakdown: `references/consensys-diligence-methodology.md`

### Prerequisites: Check Protocol TVL
**ALWAYS check if the protocol has active liquidity before submitting.**
If TVL = $0 or protocol is dormant, reward will be minimal (no "Funds at Risk").

```bash
# Check contract has real code (>100 bytes)
cast code $CONTRACT --rpc-url $RPC | wc -c

# Check TVL via DefiLlama
curl -s "https://api.llama.fi/protocol/$SLUG" | jq '.tvl[-1].totalLiquidityUSD'
```

### Immunefi Pay-to-Submit Fee
Immunefi now has a **"Pay to Submit"** feature (feature flag: `PAY_TO_SUBMIT`, `PAY_TO_SUBMIT_LEVEL_GATE`, `PAY_TO_VERIFY`).
- Affects: **Junior / Novice** level researchers.
- Fee: ~**$100 USDC** (or equivalent).
- Fee is **refunded** if report is accepted as valid.
- Fee is **lost** if report is rejected or considered invalid.
- Check domain: legitimate Immunefi submissions happen on **`bugs.immunefi.com`** (subdomain of immunefi.com).
- If a site asks for submission fee and domain is NOT `bugs.immunefi.com` or `immunefi.com` → **SCAM**.
- Alternative: submit via **GitHub Security Advisory** on the project's repo (free, private) or contact via **Discord**.
- **Skip the fee entirely:** Build track record on free platforms (Code4rena, Sherlock, Cantina) first → Immunefi fee drops/disappears at higher researcher levels.

### Report structure
```markdown
