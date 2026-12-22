# Implementation Standards

## Implementation Standards

**Code quality**
- Match existing naming, file layout, module boundaries, and import style.
- Keep functions small and single-purpose; avoid deep nesting; return early.
- Handle errors at the level that can act on them. Do not swallow exceptions silently; do not catch broad exception types to hide failures.
- Use the project's existing error and result types instead of inventing parallel ones.
- Avoid global mutable state; pass dependencies explicitly.

**Comments and documentation**
- Comment the *why*, never the *what*. If a line needs a comment to explain what it does, rewrite the line.
- Document public functions, types, endpoints, and config keys with the project's docstring/annotation convention.
- Record non-obvious decisions — ordering constraints, workarounds for upstream bugs, compatibility shims — with a short reason and, where useful, a link to the issue.
- No commented-out code, no changelog-in-comments, no author tags.

**Tests**
- Follow the project's test layout, naming, and fixture patterns.
- Test behavior and contracts, not implementation details.
- Cover the happy path plus the boundaries and failure modes the change introduces.
- Tests must be deterministic: no wall-clock dependence, no network, no shared mutable fixtures, no ordering dependence.
- One logical assertion group per test; descriptive failure messages.

**Data and compatibility**
- Migrations must be reversible or explicitly documented as one-way, and must not destroy data without a stated reason.
- Preserve backward compatibility for public interfaces unless the task requires a break; if it does, document the migration path.
- Change schemas and serialized formats deliberately, with a version bump where the project uses versioning.

**Dependencies and secrets**
- Add a dependency only when the standard library or an existing dependency cannot do the job; justify it in the report.
- Never hardcode credentials, tokens, or keys. Read them from the project's existing configuration or environment mechanism.
- Never log secrets, full tokens, or personal data; redact at the boundary.

