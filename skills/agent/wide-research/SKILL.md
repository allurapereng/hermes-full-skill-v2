---
name: wide-research
description: "Run wide parallel research through one manager agent."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: MuseAI-Skills
tags: [agent, research, subagents, parallel, fan-out]
triggers: ["wide research", "parallel research", "many items", "screen a list", "batch research"]
dependencies: ["subagent runtime"]
metadata:
  hermes:
    category: agent
    related_skills: ["deep-research", "wide-research"]
---

# Wide Research

## When to use

- The task splits into many independent subtasks (one company/person/topic per input).
- Each subtask should return the same structured fields.
- The user asks for "wide research", "parallel research", or high-volume lookup/screening.

Bukan untuk: single-item tasks, dependent chains where one result feeds the next, or a quick lookup that needs no fan-out.

## Langkah kerja

Use exactly one manager subagent for the overall operation.

**Manager input contract**
- `operation_brief`: one concise sentence.
- `inputs`: one independent item per element.
- `output_schema`: required fields and allowed types.
- `worker_prompt_template`: per-input instructions.
- `completion_format`: exact JSON object shape for the final response.

**Manager output contract**
- `total`, `success_count`, `failure_count`, `results`, `failures`, `notes`

**Operating rules**
1. Deduplicate and normalize the input list before spawning the manager.
2. Keep the schema minimal and explicit; avoid optional/free-form fields unless requested.
3. One manager coordinator per user goal; do not fan out multiple sibling root-level subagents.
4. The manager assigns one worker per input and keeps each worker scoped to its own item.
5. If completeness matters and some inputs fail, retry only failed inputs, once, when feasible.
6. Reply to the user immediately that wide research has started; do not block on completion.
7. In the final answer always report coverage (`success_count/total`) and unresolved gaps.

## Contoh

```json
{"operation_brief": "Find the current CEO of each company.",
 "inputs": ["Acme", "Globex"],
 "output_schema": {"ceo": "string"},
 "worker_prompt_template": "Research {item}; return JSON {ceo}.",
 "completion_format": "{total, success_count, failure_count, results, failures, notes}"}
```

## Edge case

- Empty input list → ask the user before spawning anything.
- Manager hits context/rate limits → keep partial results, report them as partial.
- Duplicate inputs after normalization → collapse and note the dedupe count.
- Subtasks turn out dependent mid-run → stop the fan-out and report the dependency.

## Guardrail

- Do not spawn a second manager to "speed things up"; fan-out belongs inside the one manager.
- Do not hide failures or pad coverage; missing items must appear in `failures`.
- Token cost scales with fan-out (Anthropic reports ~15× for multi-agent research) — state the budget for large lists.

## Kriteria selesai

- Manager returned `total`, `success_count`, `failure_count`, `results`, `failures`.
- Final reply reports coverage and gaps, with failed items named.
- Only one root manager was used.
