---
name: voice-selector
description: "Locate the static voice catalog data for Jarvis."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: MuseAI-Skills
tags: [agent, voice, catalog, data, jarvis]
triggers: ["voice catalog", "voice_source.json", "jarvis voices", "system voices"]
dependencies: ["voice_source.json", "muse.voice_options"]
metadata:
  hermes:
    category: agent
    related_skills: ["voice-design", "tts"]
---

# Voice Catalog Data

## When to use

- You need to locate or inspect `voice_source.json`, the static system voice catalog used by Jarvis.
- A packaging or catalog-integrity question asks what this skill ships.
- Someone asks whether a voice id exists in the shipped catalog data.

Bukan untuk: handling voice requests, choosing or designing a voice for a user, or creating voice widgets — use the active agent instructions and `muse.voice_options` for selection and `voice-design` for design.

## Langkah kerja

1. Treat this directory as data-only: its purpose is to ship `voice_source.json`.
2. Read the catalog from this skill directory; do not fetch a catalog from the network.
3. Check that the file parses as JSON and that entries have a stable id plus display name.
4. If asked to select a voice, hand off to `muse.voice_options` and the agent's voice workflow.

## Contoh

```bash
python3 -c "import json; d=json.load(open('voice_source.json')); print(len(d))"
```

## Edge case

- `voice_source.json` missing → report a packaging defect; do not substitute an upstream vendor list (OpenAI-style names such as `alloy`, `echo`, `fable`, `onyx`, `nova`, `shimmer` are a different catalog).
- Catalog present but stale relative to `muse.voice_options` → the live option tool wins for selection.
- A user asks "which voice should I use?" → this is not a catalog lookup; route to voice selection.

## Guardrail

- Do not edit the shipped catalog to add or rename voices; that is a release change.
- Do not answer from the catalog when the question is about live voice availability or cloning.
- Keep responses factual about what the file contains; never invent voice metadata.

## Kriteria selesai

- The catalog file is located and its parse status verified.
- Voice-request handoffs went to `muse.voice_options`, not this skill.
- Any missing or malformed file is reported as a defect.
