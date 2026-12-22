---
name: magic-moment
description: "Turn a talking-head clip into a Muse story video."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: MuseAI-Skills
tags: [agent, video, muse, storytelling, render]
triggers: ["magic moment", "talking head video", "turn my video into", "muse story video"]
dependencies: ["./mm", "guide/story_and_canon.md", "reference/design.md"]
metadata:
  hermes:
    category: agent
    related_skills: ["generate-podcast", "article-writing"]
---

# Magic Moment

## When to use

- A user with talking-head or selfie footage wants it turned into a shareable vertical clip of their Muse story.
- A request says "make a magic moment", "turn this video of me into…", "add the chat over my video", or "retell what Muse did for me".
- A creator wants their real work replayed through artifacts and brief exchanges synced to their voiceover.

Bukan untuk: general video editing, clips without narration or source footage, music videos, or inventing work the VM never did.

## Langkah kerja

The build is a guided pipeline: read the guides in order and follow them exactly. This file is only the map.

1. `guide/story_and_canon.md` — transcribe the clip, ground every beat in the real work this VM actually did, lock the fact sheet.
2. `guide/conversation_shape.md` — choose the exchanges and artifact reveals that carry the story.
3. `guide/visuals.md` — plan and preview visuals; match component to narrated action and give the actual artifact room to be seen.
4. `guide/screenplay.md` and `guide/timeline.md` — assemble beats.
5. `guide/screenplay_review.md` — the review gate before any render.

Look and motion: `reference/design.md` (doctrine), `reference/design-system/muse-moments-kit.html` (product components), `reference/visual-storytelling.md` (diagram composition/motion), `reference/card-spec.md` (card mechanics), `reference/overlay-spec.md` (renderer contracts). See `references/component-index.md` for the component list.

```bash
./mm transcribe | validate | preview | render | inspect | publish | webshots | snap | avatar | example
```

Run `./mm webshots` first on any browser story: it copies the browser's own captures of the pages it drove; read and crop those before rebuilding pages for the browser beat. `./mm snap` captures artifacts and live pages.

## Edge case

- No talking-head footage or transcript → ask for it; do not fabricate a story from imagination.
- Missing dependency or guide file → report the exact missing path before rendering.
- A beat references work that cannot be evidenced in the fact sheet → drop or rewrite the beat, do not gloss over it.
- Render output fails → inspect `./mm inspect` output and logs; do not publish a failed render.

## Guardrail

- Every story beat must trace to real activity recorded in the fact sheet.
- Never publish without passing `guide/screenplay_review.md` and the user's approval.
- Do not upscale, fake artifacts, or imply tool actions that did not occur.

## Kriteria selesai

- Guides 1–5 completed in order and the review gate passed.
- Rendered video inspected with `./mm inspect`, with the output path reported.
- Beat list, narration, and visible artifacts all match the fact sheet.
