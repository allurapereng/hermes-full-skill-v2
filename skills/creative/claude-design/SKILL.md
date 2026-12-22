---
name: claude-design
description: 'Use when building one-off HTML artifacts and decks.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

## When to Use — kapan dipakai

- Membuat artefak HTML sekali pakai: landing page, deck, atau prototype interaktif tanpa build system.
- Butuh variasi komposisi dan Tweaks panel, plus pemeriksaan anti-slop sebelum diserahkan.
- Mengubah artefak HTML yang sudah ada (konten, warna, layout) tanpa merusak strukturnya.
- Bukan untuk: design system/token (`design-md`), aplikasi React produksi (`senior-frontend`/`nextjs-turbopack`), atau meniru situs referensi (`popular-web-designs`).

## Tweakable Designs in CLI/API Mode

The hosted Claude Design edit-mode toolbar does not exist here.

Still preserve the idea: when useful, add in-page controls called `Tweaks`.

A good `Tweaks` panel can control:

- theme mode
- layout variant
- density
- accent color
- type scale
- motion on/off
- copy variant
- component variant

Keep it small and unobtrusive. The design should look final when tweaks are hidden.

Persist tweak values with localStorage when helpful.

## Content Discipline

Do not add filler content.

Every element must earn its place.

Avoid:

- fake metrics
- decorative stats
- generic feature grids
- unnecessary icons
- placeholder testimonials
- AI-generated fluff sections
- invented content that changes strategy or claims

If additional sections, pages, copy, or claims would improve the artifact, ask before adding them.

When copy is necessary but not final, mark it as draft or placeholder.

## Color

Use brand/design-system colors first.

If no palette exists:

- define a small system
- include neutrals, surface, ink, muted text, border, accent, danger/success if needed
- use one primary accent unless the assignment calls for a broader palette
- prefer oklch for harmonious invented palettes when browser support is acceptable
- check contrast for important text and controls

Do not invent lots of colors from scratch.

## Layout and Composition

Design with rhythm:

- scale
- whitespace
- density
- alignment
- repetition
- contrast
- interruption

Avoid making every section the same card grid.

For product UIs, prioritize speed of comprehension over decoration.

For marketing surfaces, make one idea land per section.

For dashboards, avoid “data slop.” Only show data that helps the user decide or act.

## Motion

Use motion as discipline, not theater.

Good motion:

- clarifies state changes
- reduces anxiety during loading
- shows continuity between surfaces
- gives controls tactility
- stays subtle

Bad motion:

- loops without purpose
- delays the user
- calls attention to itself
- hides poor hierarchy

Respect `prefers-reduced-motion` for non-trivial animation.

## Images and Icons

Use real supplied imagery when available.

If an asset is missing:

- use a clean placeholder
- use typography, layout, or abstract texture instead
- ask for real material when fidelity matters

Do not draw elaborate fake SVG illustrations unless the assignment is explicitly illustration work.

Avoid iconography unless it improves scanning or matches the design system.

## Reading Documents and Assets

Read Markdown, HTML, CSS, JS, TS, JSX, TSX, JSON, SVG, and plain text directly when available.

For DOCX/PPTX/PDF, use available local extraction tools if present. If not available, ask the user to provide exported text/images or use another available tool path.

For sketches, prioritize thumbnails or screenshots over raw drawing JSON unless the JSON is the only usable source.

## Final Response Format

Keep final responses short.

Include:

- artifact path
- what it contains
- verification status
- next suggested action, if useful

Example:

```text
Created: /path/to/Prototype.html
It includes 3 layout variants, a Tweaks panel for density/theme, and responsive behavior.
Verified: file exists and opened cleanly in browser, no console errors.
Next: pick the strongest direction and I’ll tighten copy + motion.
```

## Alur kerja

1. Tetapkan deliverable, audiens, dan satu ide per section; tulis konten nyata atau tandai draft.
2. Susun sistem warna kecil (netral, surface, ink, muted, border, accent) dengan oklch; cek kontras.
3. Pilih ritme layout; variasikan komposisi antar section, jangan semua kartu.
4. Bangun 2–3 arah komposisi, pilih yang terkuat, baru poles detail.
5. Tambah Tweaks panel kecil + localStorage; saat panel disembunyikan hasilnya harus tetap terlihat final.
6. Verifikasi di 1440 dan 390, cek console, uji interaksi dan `prefers-reduced-motion`.

## Perintah

```bash
python3 -m http.server 4173 --directory /path/ke/artefak
npx playwright screenshot --viewport-size="1440,900" http://127.0.0.1:4173/Prototype.html /tmp/shot-1440.png
npx playwright screenshot --viewport-size="390,844" http://127.0.0.1:4173/Prototype.html /tmp/shot-390.png
rg -c "<script|</script>" Prototype.html
wc -c Prototype.html
```

## Jebakan

- Metrik palsu, stats dekoratif, testimoni placeholder, grid fitur generik — pengisi yang tidak membawa informasi.
- Semua section memakai grid kartu yang sama; ritme datar dan mudah dilupakan.
- Motion loop tanpa tujuan atau menunda user; lupa `prefers-reduced-motion`.
- Font/ikon dari CDN yang tidak tersedia offline → tampilan bergeser dari screenshot.
- Kontras muted text di bawah AA; cek di surface terang dan gelap.
- Tweaks panel menutupi konten atau tidak persist; nilai default harus tampak final tanpa panel.
- Menambah klaim/metrik yang mengubah strategi tanpa bertanya; tandai draft bila belum final.
- Mengklaim verified tanpa membuka browser atau memeriksa console error.

## Verifikasi

- File ada di path yang disebut, HTML lengkap (buka `</html>`), dan screenshot 1440/390 sudah dilihat.
- Console browser bersih; uji satu interaksi (+ satu ganti tema/varian bila ada).
- Uji satu kasus salah: toggle/varian yang tidak ada harus gagal jelas, bukan diam-diam.

## Sumber

- https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion
- https://oklch.com/
- https://www.w3.org/WAI/WCAG22/quickref/
- https://playwright.dev/docs/intro

## Detail references
- `references/slop-diagnostic-score-before-you-fix.md` — Slop Diagnostic: Score Before You Fix
- `references/surface-first-commit-to-a-composition-before.md` — Surface-First: Commit to a Composition Before Touching Tokens
- `references/workflow.md` — Workflow
- `references/when-to-use-this-skill-vs-popular-web-design.md` — When To Use This Skill vs `popular-web-designs` vs `design-md`

## Rujukan lanjutan

- `references/runtime-mode.md`
- `references/laude-design-for-cli-api-agents.md`
- `references/artifact-format-rules.md`
- `references/design-principle-start-from-context-not-vibe.md`
- `references/core-identity.md`
- `references/asking-questions.md`
- `references/react-guidance-for-standalone-html.md`
- `references/html-css-js-standards.md`
- `references/deck-rules.md`
- `references/variation-rules.md`
- `references/anti-slop-rules.md`
- `references/copyright-and-reference-models.md`
- `references/typography.md`
- `references/verification.md`
- `references/when-to-use.md`
- `references/portable-opening-prompt-pattern.md`
- `references/pitfalls.md`
- `references/source-code-fidelity.md`
- `references/prototype-rules.md`
