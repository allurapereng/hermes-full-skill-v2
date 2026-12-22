## Executable runtime

Use the domain service through either interface; both paths make the same state
transition:

- CLI: `research-hub workflow init|status|validate|decide|resume|migrate`
- MCP: `workflow_initialize`, `workflow_status`, `workflow_validate`,
  `workflow_decide`, `workflow_resume`, and `workflow_migrate`

All CLI operations accept `--json`. Migration is a dry run unless `--apply`
is given; apply creates a backup and atomically replaces the state. Schema 1.0
remains readable, while decisions and resume require migration to schema 1.1.

The optional `agent-collab-harness` v0.4 policy/checkpoint layer is discovered
at runtime. If no policy is configured, research-hub keeps its standalone
behavior. If a policy is configured but the package, policy, or checkpoint is
unavailable, resume fails closed. `research-hub doctor --json` reports the
integration as available, unavailable, or misconfigured.

