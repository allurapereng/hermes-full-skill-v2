# Sources — MOTION repos (verified 2026-12-08 via GitHub API + local clone)

All three exist (**HTTP 200**). Cloned with `git clone --depth 1` into `/root/repo-killer/<name>`.

| Repo | Lang | Stars | License (SPDX) | pushed_at | Clone size / files | Content kind |
|---|---|---|---|---|---|---|
| `greensock/gsap-skills` | — (no code lang) | 19665 | **MIT** | 2026-07-29 | 596 KB / 42 files | (b) markdown skill set + (c) minimal examples |
| `Vincentwei1021/video-shotcraft` | TypeScript | 25734 | **Apache-2.0** | 2026-12-05 | 101 MB / 1226 files | (b) agent skill + (c) Remotion demo library |
| `Tejashmakwana/motionmaxxing` | JavaScript | 2034 | **Apache-2.0** | 2026-10-06 | 47 MB / 105 files | (b) agent skill + (c) GSAP runtime + node/python tools |

## gsap-skills (greensock) — MIT
- **What:** official GSAP AI skills. 8 `SKILL.md` files under `skills/` (`gsap-core`, `-timeline`, `-scrolltrigger`,
  `-plugins`, `-utils`, `-react`, `-performance`, `-frameworks`) + `skills/llms.txt` index; 1,854 lines of skill total.
- **Examples:** `examples/{vanilla,react,vue,nuxt}` — runnable demos. Not an npm package (no root `package.json`;
  package.json only in example folders). GSAP itself installs from public npm (`gsap@3.15.1`), all plugins now free.
- **Install into an agent:** `npx skills add https://github.com/greensock/gsap-skills`, or copy `skills/<name>/` into
  the agent's skill dir. Skill dirs land in `~/.claude/skills/`, `~/.cursor/skills/`, `~/.codex/skills/`, etc.

## video-shotcraft (Vincentwei1021) — Apache-2.0
- **What:** agent skill for cinematic product promos rendered with **Remotion**. Entry `SKILL.md` (Chinese) +
  `references/pipeline.md`. Shot library: **125 shot recipe cards** under `references/shots/<category>/` across 10
  categories (124 cards / 150 shots), with **136 demo dirs** under `demos/`.
- **Big:** 101 MB clone (207 MB repo). `template/package.json` deps: `remotion@4.0.484`, `@remotion/cli`, `react@19.2.7`,
  `react-dom@19.2.7`. `workbench/` is a Vite + Remotion Player browser editor (`node workbench/scripts/open.mjs <project>`).
- **Output:** MP4 1920×1080, 30 fps, h264 + editable Remotion source + optional JianYing (CapCut CN) draft.
- **Needs:** Node + npm, ffmpeg/ffprobe, uv (BGM beat analysis), puppeteer (page capture). Remotion downloads its own
  headless Chrome on first render.

## motionmaxxing (Tejashmakwana) — Apache-2.0
- **What:** agent skill that "looksmaxxes" AI motion. Entry `SKILL.md` (rules, "never ship" list, G0–G5 gates, 10-step
  protocol) + 14 files under `references/` (judgment, idea, world, motion, type, slop, tools…).
- **Runtime:** `runtime/motion.js` — one `<script>` on top of vendored GSAP, 12 named measured eases, seek-safe
  (every frame = pure function of time), `hero3d` (vendored Three.js r186), `native-ui`.
- **Tools:** `scripts/` (13): `providers.sh` (readiness), `brand.mjs`, `fetch_logo.mjs`, `precedent.py`,
  `imagegen.py`, `voice.py`, `sync.mjs`, `mix.py`, `render.mjs`, `look.py`, `lint.mjs`, `blind_review.py`. Zero deps.
- **Corpus:** `library/moments.jsonl` = **717 rows** (rule-only precedent). Evidence: ~4,300 measured moves from 53
  pro moments, 12 measured eases.
- **Copy/fork & ship commercially OK; keep `NOTICE`.** Bundled GSAP/Three.js/opentype.js/Inter keep their own licenses.
