# Contest Discovery (Code4rena / Sherlock / Cantina)

## Contest Discovery (Code4rena / Sherlock / Cantina)

Find live contests via GitHub API — contest repos are public:

```bash
# List recent contest repos (newest first)
curl -s "https://api.github.com/orgs/code-423n4/repos?sort=created&direction=desc&per_page=10"
curl -s "https://api.github.com/orgs/sherlock-audit/repos?sort=created&direction=desc&per_page=10"

# Check if a contest is still open (archived = CLOSED)
curl -s "https://api.github.com/repos/sherlock-audit/2026-07-tare" | python3 -c "
import json,sys; d=json.load(sys.stdin)
print(f\"Archived: {d.get('archived')}  Issues: {d.get('open_issues_count')}\")"
```

**Sherlock also has a JSON API (works when GitHub is rate-limited):**
```bash
curl -s "https://audits.sherlock.xyz/api/contests?per_page=20" | python3 -c "
import json,sys,time
d=json.load(sys.stdin)
now = time.time()
for c in d.get('items',[]):
    starts, ends = c.get('starts_at',0), c.get('ends_at',0)
    status = 'LIVE' if starts < now < ends else ('UPCOMING' if now < starts else 'ENDED')
    print(f\"{status} | {c.get('title')} | \${c.get('rewards',0):,} | ends {time.strftime('%Y-%m-%d', time.gmtime(ends))}\")"
```

**For JS-rendered sites (Code4rena, Cantina), use Playwright:**
```python
from playwright.async_api import async_playwright
async with async_playwright() as p:
    browser = await p.chromium.launch(headless=True)
    page = await browser.new_page()
    await page.goto("https://code4rena.com/audits", timeout=20000)
    await page.wait_for_timeout(5000)
    text = await page.inner_text("body")
    # Parse for "Submissions closed" / "COMPLETED" / live indicators
```

**Code4rena status indicators (from page text):**
- "Submissions closed" + "REPORT IN PROGRESS" = contest ended, judging
- "COMPLETED" = fully done
- No such label + future dates = LIVE (submit now!)

**ALWAYS check `archived` field before investing time.** A contest created 12 days ago may already be closed (typical contest period: 1-2 weeks). `archived: true` = submissions closed. `open_issues_count: 0` on a non-archived repo = no one has submitted yet (ideal target).

**Also check `has_issues` field:** Some C4 repos have `has_issues: false` = can't submit via GitHub issues even if not archived. Contest may use a different submission path or be effectively closed.

**Contest URLs:**
- Code4rena: `https://code4rena.com/audits/<repo-name>` / submit via GitHub issues on the repo
- Sherlock contests: `https://audits.sherlock.xyz/contests/<repo-name>` / submit via GitHub issues
- Sherlock bug bounties: `https://audits.sherlock.xyz/bug-bounties/<id>` / ongoing, no deadline, submit via "My Submission" tab
- Cantina: `https://cantina.xyz/competitions`

**CRITICAL: Sherlock CONTEST ≠ Sherlock BUG BOUNTY.** Contests have start/end dates and get archived when they end. Bug bounties are ONGOING with no deadline — they stay live indefinitely. The Sherlock API endpoint `/api/contests` only lists contests, NOT bug bounties. A contest ending does NOT mean the associated bug bounty ended. Always check `https://audits.sherlock.xyz/bug-bounties/<id>?tab=scope` directly for live status. Confirmed case: Usual Labs contest ended March 2025, but bug bounty #56 ($16M max payout) is still live as of July 2026.

**Sherlock bug bounty scope page** shows: contract addresses, chain, reward tiers (Critical/High/Medium), severity definitions, and out-of-scope items. Read ALL of it before auditing. Note: Sherlock bug bounties require a **coded PoC** — source-code-only reports are rejected.

