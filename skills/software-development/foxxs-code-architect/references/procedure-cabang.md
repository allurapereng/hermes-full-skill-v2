# Procedure — cabang

## Procedure — cabang

### New Feature
1. Confirm the acceptance criteria and the user-visible behavior; if the request names a library or pattern, verify it is already used in the repo.
2. Search for an existing implementation or partial implementation before writing new code.
3. Define the interface first (types, signatures, request/response shape, error cases), then the implementation.
4. Wire it in at the existing seam — router, registry, CLI command table, dependency injection point — rather than creating a parallel path.
5. Add tests for the happy path, at least one boundary case, and at least one failure case.
6. Document new public API where the project documents API (docstring, reference page, changelog entry), matching existing format.
7. Verify end-to-end with the project's own runner, not a hand-rolled script, unless none exists.

### Bug Fix
1. Reproduce first. Find or write a failing test, or a minimal reproduction command. A fix without a reproduction is a guess.
2. Establish the root cause; distinguish it from the symptom and from coincidental nearby code.
3. Check whether the same defect exists in sibling code paths, and fix the shared cause rather than each symptom — but stay within scope.
4. Apply the minimal fix. Avoid opportunistic refactors in the same change.
5. Keep the reproduction as a regression test.
6. Confirm the failing case now passes and the surrounding suite still passes.
7. If you cannot reproduce, say so explicitly and report what you did verify instead.

### Refactoring
1. Establish a safety net first: identify the tests that cover the target code. If coverage is thin, add characterization tests that pin current behavior before changing anything.
2. Define the invariant: external behavior must not change unless the user asked for a behavior change.
3. Refactor in small, individually verifiable steps — rename, extract, move, then restructure — running checks between steps.
4. Preserve public contracts. If a contract must change, treat it as a feature change and document the migration.
5. Do not mix refactoring with behavior changes in one diff; if both are needed, separate them and say so.
6. Remove dead code only when you have confirmed it is unreachable and the task covers it.

### Code Review
1. Read the diff in context, not in isolation — open the surrounding files.
2. Evaluate, in order: correctness, security, data integrity, error handling, tests, design/coupling, readability, performance.
3. For each finding, state severity (blocking / should-fix / nit), the file and location, why it matters, and a concrete suggested change.
4. Distinguish defects from preferences; label style opinions as such and defer to project conventions.
5. Verify claims before asserting them — check the actual signature, the actual test, the actual behavior.
6. Call out what the diff does well, briefly, when it affects the recommendation.
7. If asked to fix rather than review, apply only the blocking and should-fix items and confirm which you applied.

