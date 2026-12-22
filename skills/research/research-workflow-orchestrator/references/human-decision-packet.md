## Human decision packet

At a gate, present only what the researcher needs to decide:

```text
Gate: <gate id>
Decision: <one sentence>
Why now: <evidence and uncertainty>
Proposed action: <tool + exact mutation/cost/scope>
Preview: <diff, plan, candidates, or artifact link>
Reversible: <yes/no and rollback>
Options: accept / decline / revise / cancel
```

- `accept`: record approval for the exact action and scope, then continue.
- `decline`: record the decision, choose a safe alternative if one exists, and
  do not repeatedly ask for the same rejected action.
- `revise`: block execution until a replacement action with a new hash is
  presented and accepted.
- `cancel`: record cancellation and stop the workflow cleanly.

An `accept` is valid only through a signed policy checkpoint or exact local-TTY
hash confirmation. A bare actor label from an agent or MCP caller is not human
authorization.

Approval is scoped to the described action. A later public, destructive, more
expensive, or semantically different action needs a new decision.

