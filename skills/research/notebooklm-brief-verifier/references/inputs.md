## Inputs

In priority order:

1. **research-hub-managed mode** (default). When the brief was generated
   via `research-hub notebooklm generate` + `download`:
   - **Brief**: `.research_hub/artifacts/<cluster>/brief-*.txt`
   - **Bundle manifest**: `.research_hub/bundles/<cluster>/manifest.json`
     — list of which source files were uploaded.
   - **Cluster Obsidian notes** under `raw/<cluster>/*.md` — for
     screening specific claims; generated notes are not source proof.
   - **Actual source text / PDFs** under `pdfs/<cluster>/` — read relevant
     sections for load-bearing claims within the declared resource bound.
     A three-source spot-check does not verify a fourth source.

2. **Manual fallback mode** (new in v0.68.x). When the user generated
   the brief themselves on notebooklm.google.com — direct upload, web
   UI, copy-paste — research-hub never saw the bundle. Accept either
   CLI flags or a paste-into-chat:

   - `--brief <path-to-brief.{md,txt,pdf}>` — the downloaded brief
     file (any path, not just `.research_hub/artifacts/`).
   - `--sources <path-to-source-list.{yml,md,json}>` — a plain list
     of the source titles + DOIs / URLs the user uploaded to NLM.

   Conversational variant: paste the brief and the source list
   directly into the chat. The skill should ask explicitly for the
   source list if missing — do NOT assume coverage without ground
   truth.

The verification logic (source coverage scan, claim attribution,
contradiction scan, overgeneralization scan, spot-check, follow-up
prompts) is identical in both modes. Only the input-loading layer
differs.

If the user names a brief file directly, prefer that path over guessing.

