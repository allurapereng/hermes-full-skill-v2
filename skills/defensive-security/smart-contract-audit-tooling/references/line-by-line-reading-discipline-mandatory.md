## Line-by-Line Reading Discipline (MANDATORY)

**Read EVERY in-scope file LINE BY LINE. No grep/skim shortcuts, no "read later", no "skip for now".** Verdict only after 100% of lines are read. This is a hard rule, not a preference — skimming is the #1 cause of missed logic bugs.

Why it matters: **tools catch PATTERN bugs; logic bugs need eyes.** Confirmed on Metric OMM — Slither + Semgrep + Aderyn + Echidna + Medusa + Z3 + Mythril ALL returned 0 issues. The one real MEDIUM (permissionless `register()` clearing the admin blacklist) was found ONLY by reading `OracleBase.sol` line by line. See the "Documented ≠ Safe" section below for that finding.

Practical method:
- Read each contract top-to-bottom: imports → state → constructor → modifiers → external fns → internal fns.
- For each external function ask: who can call it, what state does it touch, does it bypass any control elsewhere?
- Track a per-file "read ✅" list so nothing is silently skipped in multi-repo audits.
- Abstract contracts / libraries / types still get read — they hold packing, selectors, and storage-layout logic.

