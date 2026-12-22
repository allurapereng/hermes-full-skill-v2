# Contest Discovery — Technical Reference
# Updated 2026-07-30 with working endpoints

## Sherlock API (WORKS — no auth needed)
```bash
# List all contests with dates, prizes, status
curl -s "https://audits.sherlock.xyz/api/contests?per_page=20" | python3 -c "
import json,sys,time
d=json.load(sys.stdin)
now = time.time()
for c in d.get('items',[]):
    starts, ends = c.get('starts_at',0), c.get('ends_at',0)
    status = 'LIVE' if starts < now < ends else 'UPCOMING' if now < starts else 'ENDED'
    print(f\"{status} | {c.get('title')} | \${c.get('rewards',0):,} | ends {time.strftime('%Y-%m-%d', time.gmtime(ends))}\")
"
```

## Code4rena (NO public API — scrape with Playwright)
```python
# C4 has no API. Use Playwright headless:
from playwright.async_api import async_playwright
async with async_playwright() as p:
    browser = await p.chromium.launch(headless=True)
    page = await browser.new_page()
    await page.goto("https://code4rena.com/audits", timeout=20000)
    await page.wait_for_timeout(5000)
    text = await page.inner_text("body")
    # Look for: "Submissions closed", "COMPLETED", "REPORT IN PROGRESS"
    # Active contests show dates + prize pool without "closed/completed"
```

## GitHub API (check contest repo status)
```bash
# archived=true → CLOSED, has_issues=false → can't submit via GitHub
curl -s "https://api.github.com/repos/code-423n4/2026-04-monetrix" | python3 -c "
import json,sys; d=json.load(sys.stdin)
print(f\"Archived: {d.get('archived')}  Issues enabled: {d.get('has_issues')}  Open: {d.get('open_issues_count')}\")"
```

## Cantina (scrape with Playwright)
```
URL: https://cantina.xyz/competitions
Shows: Bounties (54 active) + Competitions (1 active)
Most are "Ended" — filter for active ones
```

## Status Interpretation
| Signal | Meaning |
|--------|---------|
| GitHub archived=true | Contest CLOSED |
| GitHub has_issues=false | Can't submit via GitHub issues |
| C4 page says "Submissions closed" | Contest CLOSED |
| C4 page says "COMPLETED" | Contest DONE |
| C4 page says "REPORT IN PROGRESS" | Judging phase (can't submit) |
| Sherlock API: now > ends_at | Contest ENDED |
| Sherlock API: starts_at < now < ends_at | 🟢 LIVE |

## Key Lesson
GitHub `archived=false` does NOT mean contest is live.
C4 repos stay un-archived after contest ends.
ALWAYS cross-check with the platform page or API dates.
Sherlock API is the most reliable (has exact start/end timestamps).

## Cloudflare Blocks
- consensys.io/diligence → Cloudflare (use Playwright with stealth)
- audits.sherlock.xyz/contests → Vercel checkpoint (use API instead)
- code4rena.com → works with Playwright headless
