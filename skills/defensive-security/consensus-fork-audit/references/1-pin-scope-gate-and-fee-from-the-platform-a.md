# 1. Pin scope, gate and fee from the platform API before anything else

## 1. Pin scope, gate and fee from the platform API before anything else

Rendered program pages lie by omission — the JSON carries the numbers that decide whether
the report can even be submitted:

```bash
curl -s -H 'User-Agent: Mozilla/5.0' \
  https://hackenproof.com/programs-api/programs/<slug> | python3 -m json.tool | head -60
```

Read: `scopes[].target` + `scopes[].criticality`, `max_bounty`, `min_bounty`,
`min_reputation_points` (the points gate), `submission_cost`, `kyc_required`,
`poc_required`, `published_date`. Write those six numbers into the target workspace before
spending a day: a repo-only program can still be gated at 100+ points or cost $5-$10.

Then read the long `focus_area` field, not just the rendered page — it carries the terms that
decide whether an hour of work can ever be paid:

- **Which severities pay.** Some programs accept *only* Critical (a clean Medium is worth $0 and
  still costs review trust). If the page says Critical-only, skip every Low/Medium class up front.
- **Per-subtarget caps.** A program-wide $10k can hide a sub-target capped at $5k (bridge contracts
  are the usual case). Price the cap before choosing which sub-target to audit.
- **Explicit exclusion paragraphs.** They are written to kill the findings an auditor would submit
  first ("informational metadata is not an authorisation input", "adaptors called by an EOA are out
  of scope", "DoS/griefing excluded", "upstream dependency bugs excluded"). Copy them into the ledger
  as do-not-report lines so a later session does not re-derive them.
- **PoC harness requirements.** When the program demands a reproducer on the project's own harness
  (`flow-emulator`, `xcm-emulator`, an unmodified deploy), a unit test in your own repo is rejected
  as out of scope however correct it is.

