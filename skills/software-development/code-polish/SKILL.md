---
name: code-polish
description: 'Use when polishing comments without changing code logic.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
    tags: [comments, docstrings, cleanup, refactor-safety, style]
    triggers: [clean up comments, professionalize code, comment audit]
    related_skills: [code-review-and-quality, simplify-code]
---

# Code polish

Constraint-based protocol for normalizing comments and formatting in existing code **without
changing behaviour**. Logic edits are out of scope.

## When to use

- The user asks to "clean up", "professionalize", or "polish" existing code or comments.
- Code is being prepped for review, handoff, open-sourcing, or documentation.
- A file mixes human and AI comments and needs one consistent professional voice.
- Comments are outdated, redundant, or casual (venting, placeholders, inside jokes).
- Bukan untuk: bug fixes or behaviour changes, full rewrites/restructuring, adding features
  (use `bug-hunter` / `simplify-code`).

## Alur

- **Phase 0 — Full read.** Read the whole file first; note style already in use.
- **Phase 1 — Comment audit.** Classify each comment: keep / rewrite / delete. Flag real warnings.
- **Phase 2 — Non-semantic cleanup.** Whitespace, indentation, brace style matching the file,
  long lines. Never delete executable statements; flag unreachable code instead of removing it.
- **Phase 3 — Comment rewrite/addition.** Explain *why*, not *what*; use the language's idiomatic
  doc format (JSDoc, docstrings, `///`, XML doc comments) and match existing convention.
- **Phase 4 — Verification.** `git diff` must be comment/whitespace only; behaviour identical.
- **Phase 5 — Report back.** What changed, what was left alone, what needs a separate review.

## Perintah nyata

```bash
# Snapshot before touching anything
git diff --stat
git stash list   # never stash to "test" — read only

# Step 1: find files and comment density
rg -n "^\s*(//|#|/\*|\*)" --type-add 'src:*.{py,js,ts,tsx,jsx,go,rs,java,kt}' -tsrc -c

# Step 2: extract only comments for a full audit
rg -n "^\s*(//|#|/\*)" path/to/file.py

# Step 3: after edits, prove no logic changed (whitespace/comments only)
git diff -w --word-diff=porcelain path/to/file.py
git diff --stat

# Python: docstring convention check
python -m pydocstyle path/to/file.py     # if installed
python -m compileall -q path/to/file.py  # syntax must stay valid
```

Before:

```js
// ugh this took forever to figure out. api rate limits us super hard in prod so we have to do exponential backoff here. just leave it alone
function retryFetch(url, attempts) { ... }
```

After:

```js
// Uses exponential backoff to handle aggressive API rate-limiting in production.
function retryFetch(url, attempts) { ... }
```

Python docstring:

```python
def parse_retry_after(header: str) -> float:
    """Return the Retry-After delay in seconds; 0.0 when the header is absent."""
```

Delete what the code already says:

```python
count += 1        # before: count += 1  # increment count by 1  ->  after: drop the comment
```

## Jebakan

- Any comment carrying real non-obvious information — race conditions, external bug workarounds,
  "don't reorder this", business-rule justifications — must survive the rewrite.
- **Don't invent behaviour.** If you are not certain why something is done, say what the code
  does, not a fabricated justification.
- Keep flagged "informal but contained a real warning" comments; confirm the warning is preserved.
- Do not delete apparently unreachable statements under a comments-only task — flag them.
- Match the project's existing comment style instead of importing a foreign convention.
- Whitespace-only churn in unrelated lines makes review harder; keep the diff scoped.

## Verifikasi

- `git diff -w` shows only comment/formatting changes, never a changed expression.
- Syntax still compiles/tests still pass unchanged.
- Re-run the audit command; the count of stale/casual comments dropped.
- Report "Changes made" and "Left alone"; claim done after reading the diff.

## Sumber

- https://peps.python.org/pep-0257/
- https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings
- https://jsdoc.app/about-getting-started
- https://doc.rust-lang.org/rustdoc/how-to-write-documentation.html
