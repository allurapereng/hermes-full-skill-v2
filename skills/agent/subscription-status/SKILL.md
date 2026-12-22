---
name: subscription-status
description: "Answer questions on Muse subscription plan and usage."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: MuseAI-Skills
tags: [agent, muse, billing, subscription, usage]
triggers: ["subscription", "my plan", "usage allowance", "reset timing", "subscription plans"]
dependencies: ["subscription-status CLI"]
metadata:
  hermes:
    category: agent
    related_skills: ["muse-early-access", "muse-feedback"]
---

# Subscription Status

## When to use

- The user directly asks about their Muse subscription, current plan, or tier.
- The user asks about usage allowance, credits, reset timing, or plan prices.

Bukan untuk: changing or cancelling a plan, billing-portal actions, refunds, org admin tasks, or questions about other products.

## Langkah kerja

1. Classify the question and run **exactly one** command:
   - `subscription-status status` — current subscription, usage, reset timing, credits.
   - `subscription-status plans` — current tier plus available plans and prices.
   - `subscription-status overview` — both usage and plan options.
2. Read the command's factual brief and answer naturally; do not read labels aloud.
3. If the user asks for exact token counts, explain that Muse reports usage against the subscription allowance, not an exact token balance.

## Contoh

```bash
subscription-status overview
```

## Edge case

- Command fails or returns no data → say you could not retrieve it; never invent a price or reset date.
- User asks about both usage and plans → `overview` once, not two commands.
- User asks to change plan → this skill is read-only; explain where the change is made and stop.

## Guardrail

- Never mention commands, internal services, APIs, caches, field names, or backend status values in the answer.
- Do not probe for JSON or other output formats.
- Do not copy the brief mechanically or expose internal identifiers.

## Kriteria selesai

- Exactly one command was run and its output checked.
- The reply answers the user's actual question in natural language with no internal leaks.
- Missing data is reported as unavailable, not guessed.
