---
name: agentic-verify
description: 'Use when proving a Python change is tested by mutants.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
    tags: [pytest, mutation-testing, verification, python, coverage]
    triggers: [is this change tested, mutation testing, test-suite-audit]
    related_skills: [superpowers-test-driven-development, systematic-debugging]
---

# Agentic verify

Prove a Python change is tested: define the check first, run every mutant of the changed lines
with a pinned runner, and close the gaps it reports.

## When to use

- After implementing a feature or fix in a Python/pytest project, before saying it is done.
- The user asks whether a change is tested, or you need evidence instead of a diff.
- A refactor or migration needs proof that tests fail on the old code.
- Bukan untuk: auditing a whole test suite (`@agentic-test-audit`), writing new product features,
  or JS/TS projects outside the pytest runner.

## Alur

1. **Define the check first** — before writing code, or before testing existing code: behaviour
   a user depends on (result, effect, state).
2. **Keep the loop fast** — while iterating run only the tests for the touched area.
3. **Run `verify`** once change + tests exist; read the verdict.
4. **Close each gap**: surviving mutant → read `mutants/<id>.patch`; uncovered line → test it or
   delete dead code; `change-weak-tests` → strengthen the assertion.
5. Rerun `verify`; stop after three rounds and report what is left.
6. **Report evidence, not a diff**: verdict first, then killed mutants, new tests, gaps.

Test choice ladder: end-to-end/public API if a flow exists → property test for pure logic →
differential test for refactors (`git show <base>:<file>`) → example tests incl. named edge cases.

## Perintah nyata

```bash
AV='uvx --from git+https://github.com/timini/agentic-verification@07608b3b9e4e359bc0b93b3eca94bb78d67e369e#subdirectory=runner agentic-verification'

# Uncommitted work
$AV verify . --base HEAD --budget-minutes 10

# Whole branch or a range
$AV verify <project-root> --base main

# Confirm a new test kills a surviving mutant
$AV replay --run .test-suite-audit/<run-dir> --mutant <id> --all

# Which tests pass now but fail on the old source
$AV base-check <project-root> --base <rev> [tests...]
```

Verdicts: `verified` (every changed line runs and every mutant of changed lines killed);
`gaps` (uncovered lines / surviving mutants / non-green suite); `incomplete` (budget ended —
rerun with a larger `--budget-minutes`); `no change` (nothing under source packages changed —
check the base).

## Jebakan

- Never weaken, skip, or delete an existing test to reach `verified`; never edit a test to hide a gap.
- Never stash, revert, or edit production files to make a test fail on old code — use `base-check`.
- Only the runner decides a mutant is killed; do not call one "equivalent" yourself.
- Do not retry a failing/flaky test until it passes; report it.
- Pass the project root (where pytest runs), not a package dir or file.
- The runner writes only to `.test-suite-audit/` in the project; it works in a disposable copy.
- A runner verdict covers coverage and supported mutants; it can't prove every possible defect
  would fail a test — say so in the report.

## Verifikasi

- `verify` verdict and run dir exist under `.test-suite-audit/`; read `findings` before reporting.
- Replay the reported mutant id and confirm it is actually killed (or still surviving).
- Rerun `verify` after fixes; verdict must change from `gaps` to `verified` only when all closed.
- Report totals as the runner printed them; never round up.

## Sumber

- https://github.com/timini/agentic-verification
- https://github.com/timini/agentic-verification/tree/v0.3.0/plugin/skills/verify
- https://github.com/timini/agentic-verification/blob/v0.3.0/plugin/skills/audit/reference/report.md
