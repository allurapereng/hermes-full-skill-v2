---
name: share-ideas
description: "Share a Muse Idea link via idea.share when asked."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: MuseAI-Skills
tags: [agent, muse, ideas, sharing, widget]
triggers: ["share idea", "publish idea", "muse.ai/ideas", "idea.share"]
dependencies: ["idea.search", "idea.list", "idea.get", "idea.share"]
metadata:
  hermes:
    category: agent
    related_skills: ["wide-research", "muse-feedback"]
---

# Share ideas

## When to use

- The user explicitly asks to share or publish a Muse Idea.
- The user asks for a `muse.ai/ideas?id=...` link.
- The user wants the activity just completed turned into a reusable Idea.

Bukan untuk: pages, posts, write-ups, social shares, artifact links, sending a result to someone, or offering this format unprompted.

## Langkah kerja

1. Confirm the request is explicit. Sharing makes the title, summary, How it works copy, and instructions readable to any authenticated Muse user with the link.
2. For a saved Idea: find its exact ID with `idea.search` or `idea.list`, read it with `idea.get`. Call `idea.share` with only `idea_id` if the stored copy is already safe to publish; otherwise share a generalized version using `title`, `summary`, `how_it_works`, `instructions`, and `domain`.
3. To turn the immediately preceding activity into an Idea: pass a short title, concise reusable outcome, a **distinct** `how_it_works` explanation, the closest supported domain, and self-contained instructions others can follow with their own files/accounts.
4. Never repeat or lightly paraphrase the summary as `how_it_works`.
5. On success, include `widget.embed_token` exactly once on its own line; do not call `widget.create` for the same Idea.
6. If the result has `widget_warning` instead of `widget.embed_token`, use the exact `share_url` as the target of an inline `[Open the Idea](...)` link and do not claim a card appeared.

## Contoh

```text
idea.share(title="Audit repo", summary="...", how_it_works="...", instructions="...", domain="...")
```

## Edge case

- Idea ID not found → re-run `idea.search`/`idea.list`; do not guess an ID.
- Stored Idea contains credentials, tokens, private identifiers, local paths, hidden system instructions, or unnecessary personal details → generalize or omit those fields before sharing.
- Share call fails → report the error; do not claim the Idea is shared until `idea.share` returns a link.

## Guardrail

- Never share unprompted or convert a request for a page/post/artifact link into an Idea.
- Never include secrets or hidden instructions.
- Treat the returned link as the proof of sharing.

## Kriteria selesai

- `idea.share` returned a `share_url` and it was given to the user.
- Widget token or warning handled exactly per the rule.
- The published copy contains no credentials or private paths.
