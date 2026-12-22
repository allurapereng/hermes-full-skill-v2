# Architecture and Security Review

## Architecture and Security Review

Run this checklist against any non-trivial change before declaring it done.

**Architecture**
- Does the change land in the right layer, or does it leak responsibility across a boundary?
- Does it increase coupling between modules that should stay independent?
- Is the data flow one-directional and traceable, or are there hidden side effects?
- Are new abstractions justified by at least two concrete uses, or are they speculative?
- What happens under concurrency, retries, partial failure, and duplicate delivery?
- Is the failure mode loud and recoverable, or silent and corrupting?
- Can the change be rolled back without data loss?
- Does it scale with the data volume and request rate the system actually sees, not a hypothetical one?

**Security**
- Is every external input validated (type, range, length, encoding, allow-list) at the trust boundary?
- Are queries parameterized and shell invocations argument-escaped — no string concatenation into SQL, shell, LDAP, or templates?
- Are file paths resolved and constrained to an allowed root, with traversal and symlink handling considered?
- Is authorization checked on the server for every new operation, not just hidden in the UI?
- Is output encoded for its context (HTML, JSON, shell, URL)?
- Are secrets absent from code, logs, error messages, and committed config?
- Are new dependencies pinned, from a reputable source, and free of known critical advisories?
- Does the change widen privilege, disable a check, or loosen a default? If yes, is that explicitly required and documented?
- Are sensitive values excluded from caches, telemetry, and crash reports?

