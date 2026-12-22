## State and provenance

- Canonical state path: `.research/workflow_state.yml`.
- Store artifact paths plus SHA-256, stage, and timestamp. Do not store artifact
  contents in state.
- Store action IDs, exact scope, parameter/preview hashes, resource bounds, and
  decision summaries—not private deliberation or credentials. Execute an
  accepted action only when these machine-verifiable fields still match.
- Store every attempt and validation result in `actions[]`; terminal
  `completed`/`cancelled` states have no pending action, and `cancelled` must
  include a `cancel` decision.
- Keep `pending_action` specific enough to resume, but never include API keys,
  cookies, OAuth tokens, or secrets.
- If current bytes, dependencies, or time-sensitive inputs differ from the
  recorded evidence, rerun only the smallest affected validation.

