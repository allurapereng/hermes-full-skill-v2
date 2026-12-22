## Sherlock Contest Submission Format

```
1. Findings submitted via PRIVATE REPO Issues (not the public contest page)
2. Label each issue as "Medium" or "High" (no LOW/INFO — those are not paid)
3. Issue title: concise description of the vulnerability
4. Issue body: Summary → Vulnerability Details → Impact → Recommendation → PoC
5. Attach PoC as code block or linked file
6. One finding per issue — do NOT combine multiple findings
7. After contest ends, judges review all issues and assign severity + reward share
```

### Submission ZIP structure (for user download):
```
PROJECT-AUDIT-SUBMISSION/
├── README.md                    ← overview + how to run PoC
├── report/
│   └── FindingName_Report.md    ← full report (paste to platform)
├── poc/
│   └── FindingNamePoC.t.sol     ← Foundry test proving the bug
├── source/
│   └── VulnerableContract.sol   ← the vulnerable contract source
└── tools-output/
    └── aderyn-report.md         ← tool results for credibility
```

