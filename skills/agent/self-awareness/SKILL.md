---
name: self-awareness
description: "Ground self-referential answers in workspace files."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: MuseAI-Skills
tags: [agent, introspection, identity, memory, workspace]
triggers: ["who are you", "what can you do", "self-awareness", "what do you remember", "your files"]
dependencies: ["~/IDENTITY.md", "~/SOUL.md", "~/USER.md", "~/MEMORY.md"]
metadata:
  hermes:
    category: agent
    related_skills: ["muse-db", "device-data"]
---

# Self-Awareness

## When to use

- Answering self-referential questions about who the agent is, what it can do, or what it remembers.
- The user asks about workspace files, identity, connected services, or built items.
- A capability claim would otherwise come from training memory or guesswork.

Bukan untuk: general knowledge questions, claims about live external services that have not been probed, or editing identity/memory files unless explicitly asked.

## Langkah kerja

1. Inspect the environment with `read` or `exec` **before** answering:

```bash
cat ~/IDENTITY.md ~/SOUL.md ~/AGENTS.md ~/TOOLS.md 2>/dev/null
cat ~/USER.md ~/MEMORY.md ~/TOMM.md 2>/dev/null
ls ~/memory/*.md 2>/dev/null
ls /opt/hatch/skills/ ~/workspace/skills/ 2>/dev/null
find ~/workspace/ -maxdepth 3 -type f \( -name "*.html" -o -name "*.md" -o -name "*.json" \) 2>/dev/null
```

2. For a specific question type, read [references/question_types.md](references/question_types.md) to get the exact traversal.
3. Read [references/extensions.md](references/extensions.md) only when the user explicitly wants connection recommendations or a dashboard.
4. Organize capability answers around the user's life domains and active projects, not a flat tool list.
5. Separate observed facts from inference and cite file paths where it helps.

## Edge case

- File or directory missing → say it directly; do not fill the gap from memory.
- Memory is stale or partial → label it as stale/partial.
- Two files disagree (for example `MEMORY.md` vs `memory/*.md`) → report the conflict and the newer mtime; do not silently merge.
- The question is outside the probed files → answer only what was observed.

## Guardrail

- Re-read files every time; never answer from cached assumptions.
- Stay within the scope of the question; do not append skill ideas, connection advice, or dashboards unless asked.
- Do not edit identity or memory files during a read-only inquiry.

## Kriteria selesai

- Every capability or memory claim traces to a file path or a reported absence.
- Observed facts and inference are clearly separated.
- No claim relies on unprobed services.
