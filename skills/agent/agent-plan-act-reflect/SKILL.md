---
name: agent-plan-act-reflect
description: "Route deprecated plan-act-reflect loops to successors."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: agent-collab-skills
tags: [agent, deprecated, redirect, plan-act-reflect, agent-collab]
triggers: ["plan act reflect", "agent loop", "agent-collab migration", "deprecated skill"]
dependencies: ["agent-context-budget", "agent-debate"]
metadata:
  hermes:
    category: agent
    related_skills: ["agent-context-budget", "agent-debate"]
---

# agent-plan-act-reflect (deprecated)

## When to use

- A plan, prompt, or document still names `agent-plan-act-reflect` or an `agent-collab` loop policy.
- You need the former body of this skill, now kept as a reference under `agent-context-budget`.
- Someone asks which successor replaces this deprecated redirect.

Bukan untuk: ordinary iterate-until-it-passes work with the user present (edit, run the check, fix, repeat needs no skill), or choosing between two consequential alternatives (use `agent-debate`).

## Status

Deprecated in `agent-collab-skills` 0.6.0 and removed in 0.7.0. This file is a redirect stub only; upstream lists it among the stubs replaced by a successor skill (agent-output-reconciler → agent-acceptance-gate, agent-shared-memory → agent-context-budget).

## Langkah kerja

1. **Interactive work** — keep the acceptance check runnable, edit, run it, fix, repeat. No skill or loop harness is needed.
2. **Unattended multi-cycle loop** under a configured `agent-collab` policy — open [harness-loop.md](../agent-context-budget/references/harness-loop.md). Run `agent-collab policy evaluate` after every cycle and before every spawn.
3. **Two consequential alternatives** — follow [agent-debate](../agent-debate/SKILL.md), not a loop.
4. Report which successor you routed to; do not rebuild the old loop.

## Contoh

```bash
# Before spawning a worker in harness mode, evaluate policy
agent-collab policy evaluate
# Then run the cycle and re-evaluate before the next spawn
```

## Edge case

- The legacy link `../../docs/migration-0.6.md` may not exist in this library. Do not chase it; the successor files above are authoritative.
- An older installed plugin still invokes `agent-plan-act-reflect` → map the call to `agent-context-budget`'s harness loop.
- If `agent-collab` is not installed, tell the user plainly and fall back to the interactive loop; do not silently install tooling.

## Guardrail

- Never run an unbounded loop: the policy `max_cycles` cap must be stated before spawning.
- Do not claim completion without checking real tool output.
- Do not edit or delete this stub without preserving the migration pointers.

## Kriteria selesai

- The caller is routed to exactly one successor (interactive loop, harness loop, or debate).
- Loop cap or policy evaluation is confirmed where a loop is used.
- No step depends on the removed skill body.
