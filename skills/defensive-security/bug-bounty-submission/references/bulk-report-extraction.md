# Bulk Report Extraction for Pattern Study

Developed 2026-08-01. Reading 4,611 findings from 20 contests to build pattern recognition.

## Why Read Reports

Live bounty: 1 protocol = 1-2 weeks, maybe 0 findings.
Bug reports: 100 reports = 100 bug patterns in 2-3 days.
Top auditors (pashov, solodit, 0xKofi) all say: "Read 500+ reports before starting."

## C4 Findings Extraction (GitHub API)

```bash
# List all findings repos
curl -s "https://api.github.com/orgs/code-423n4/repos?per_page=100&sort=created&direction=desc"
# Filter for *-findings repos

# Fetch HIGH findings
curl -s "https://api.github.com/repos/code-423n4/REPO-findings/issues?state=all&per_page=100&labels=3%20(High%20Risk)"

# Fetch MEDIUM findings
curl -s "https://api.github.com/repos/code-423n4/REPO-findings/issues?state=all&per_page=100&labels=2%20(Med%20Risk)"

# Accepted = labels contain "primary issue" OR "selected for report" OR "sponsor confirmed"
# Rejected = labels contain "unsatisfactory" OR "low quality report" OR "duplicate-*"
```

### C4 label taxonomy:
- `3 (High Risk)` / `2 (Med Risk)` — severity
- `primary issue` — accepted as unique finding
- `selected for report` — included in final report
- `sponsor confirmed` — sponsor acknowledged
- `duplicate-NNN` — duplicate of issue #NNN
- `unsatisfactory` — valid but poorly written
- `low quality report` — rejected for quality
- `sponsor disputed` — sponsor disagrees

## Sherlock Findings Extraction (git clone — bypasses API rate limit)

```bash
# GitHub API: 60 requests/hr unauthenticated. 10 repos = rate limited.
# SOLUTION: git clone (no API needed)
git clone --depth 1 "https://github.com/sherlock-audit/REPO-judging.git"
```

### Sherlock markdown format:
```
Line 1: Codename (e.g., "Brief Grey Mustang")
Line 2: (blank)
Line 3: Severity ("High" / "Medium" / "Low")
Line 4+: Finding content (# Title, ## Summary, ## Root Cause, etc.)
```

### Parsing:
```python
lines = content.strip().split('\n')
severity_line = lines[2].strip().lower()  # "high", "medium", "low"
title_m = re.search(r'^#\s+(.+)', content, re.MULTILINE)
```

### Pitfall: initial parsing missed 99% of findings
First attempt checked for "severity" keyword in first 500 chars — wrong.
Sherlock puts severity on LINE 3 as a bare word. Fix: `lines[2].strip().lower()`.

## Rate Limit Bypass

GitHub API: 60/hr unauthenticated, 5000/hr with token.
When rate limited:
1. `git clone --depth 1` — works for all public repos, no API
2. Wait for reset: check `curl -s "https://api.github.com/rate_limit"` → `resources.core.reset`
3. Use `gh` CLI if authenticated: `gh api repos/ORG/REPO/issues --paginate`

## Accessible C4 Repos (as of 2026-08)

Page 1 (6 repos): unruggable, ethena-labs, loopfi-2024-10, kleidi, ronin, nibiru
Page 2 (35 repos): superposition, ramses, panoptic, fenix, kakarot, reserve-mitigation,
  karak-mitigation, coded-estate, wildcat, chakra, basin-2024-08, superposition-2024-08,
  phi, axelar, reserve, traitforge, basin-2023-07, munchables, benddao, karak, dittoeth,
  badger, optimism, krystal, vultisig, size, renzo-mitigation, panoptic-2024-06,
  thorchain, canto, predy, munchables-2024-05, bakerfi, gondi-mitigation, loopfi-2024-07

Many older C4 repos are now private/renamed. Always check accessibility first.

## Study Storage

All extracted reports saved to:
```
~/.hermes/superagent-v7/tools/bug-report-study/
├── basin-high/          (53 files)
├── basin-medium/        (74 files)
├── nibiru-high/         (28 files)
├── 2024-10-loopfi/      (6 files)
├── 2024-10-kleidi/      (6 files)
├── 2024-10-ronin/       (17 files)
├── 2024-05-predy/       (26 files)
├── 2024-06-panoptic/    (12 files)
├── 2024-06-size/        (100 files)
├── 2024-07-loopfi/      (100 files)
├── 2024-07-optimism/    (38 files)
├── 2024-07-reserve/     (27 files)
├── 2024-08-wildcat/     (12 files)
├── sherlock-*/          (4,108 files across 6 contests)
├── complete_analysis.json
├── sherlock_FINAL_analysis.json
├── FINAL_503_analysis.json
└── acceptance_rate_data.md
```
