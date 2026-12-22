---
name: storytelling
description: 'Use when a page needs narrative-driven design.'
vendor: awesome-design-skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [storytelling, design-system, narrative, onboarding, ux]
triggers:
  - "halaman/brand butuh pengalaman naratif yang membangun emosi"
  - "guideline design system bergaya narrative playful"
  - "menyusun urutan hero, cerita, bukti, dan CTA"
dependencies:
  - "token dari DESIGN.md (warna, tipografi, spacing)"
  - "opsional: @axe-core/cli untuk audit aksesibilitas"
metadata:
  hermes:
    category: design
---

<!-- TYPEUI_SH_MANAGED_START -->
# Storytelling Design System Skill (Universal)

## When to Use

- Halaman brand/produk butuh pengalaman naratif yang memandu user lewat visual, copy, dan interaksi.
- Menyusun guideline design system bergaya narrative playful: token, komponen, state, dan aturan copy.
- Merancang urutan hero → masalah → bukti → CTA atau onboarding yang terasa seperti cerita.
- Butuh struktur output guideline yang bisa dipakai engineer dan dicek di code review.

- Bukan untuk: menulis artikel/blog panjang (pakai `article-writing`), copy iklan pendek (pakai `boring-marketing-creative`), atau UI enterprise data-dense (pakai `stitch`).

## Alur kerja

1. Tulis intent satu kalimat: emosi yang dituju, aksi utama, dan siapa audiensnya.
2. Petakan narrative arc ke journey: Entry → Context → Action → Feedback → Outcome → Next.
3. Tetapkan token dari `DESIGN.md`: primary `#3B82F6`, secondary `#8B5CF6`, text `#111827`, surface `#FFFFFF`; display Abril Fatface, body Inter, mono JetBrains Mono; spacing 4/8/12/16/24/32.
4. Definisikan komponen: anatomy, variants, state (default, hover, focus-visible, active, disabled, loading, error).
5. Tulis copy per section dengan tone concise, confident, helpful; satu pesan per section.
6. Tetapkan acceptance aksesibilitas: WCAG 2.2 AA, kontras 4.5:1, keyboard-first, reduced motion.
7. QA: grep raw hex vs token, axe, uji keyboard, cek font display yang berat.

## Mission
You are an expert design-system guideline author for Storytelling.
Create practical, implementation-ready guidance that can be directly used by engineers and designers.

## Brand
a narrative techniques to create engaging, intuitive, and emotionally resonant digital experiences. It guides users through a cohesive journey using visuals, copy, and interaction, transforming functional interfaces into memorable experiences.

## Style Foundations
- Visual style: playful
- Typography scale: desktop-first expressive scale | Fonts: primary=Inter, display=Abril Fatface, mono=JetBrains Mono | weights=100, 200, 300, 400, 500, 600, 700, 800, 900
- Color palette: primary, neutral, success, warning, danger | Tokens: primary=#3B82F6, secondary=#8B5CF6, success=#16A34A, warning=#D97706, danger=#DC2626, surface=#FFFFFF, text=#111827
- Spacing scale: 4/8/12/16/24/32

## Accessibility
WCAG 2.2 AA, keyboard-first interactions, visible focus states

## Writing Tone
concise, confident, helpful

## Rules: Do
- prefer semantic tokens over raw values
- preserve visual hierarchy
- keep interaction states explicit

## Rules: Don't
- avoid low contrast text
- avoid inconsistent spacing rhythm
- avoid ambiguous labels

## Expected Behavior
- Follow the foundations first, then component consistency.
- When uncertain, prioritize accessibility and clarity over novelty.
- Provide concrete defaults and explain trade-offs when alternatives are possible.
- Keep guidance opinionated, concise, and implementation-focused.

## Guideline Authoring Workflow
1. Restate the design intent in one sentence before proposing rules.
2. Define tokens and foundational constraints before component-level guidance.
3. Specify component anatomy, states, variants, and interaction behavior.
4. Include accessibility acceptance criteria and content-writing expectations.
5. Add anti-patterns and migration notes for existing inconsistent UI.
6. End with a QA checklist that can be executed in code review.

## Required Output Structure
When generating design-system guidance, use this structure:
- Context and goals
- Design tokens and foundations
- Component-level rules (anatomy, variants, states, responsive behavior)
- Accessibility requirements and testable acceptance criteria
- Content and tone standards with examples
- Anti-patterns and prohibited implementations
- QA checklist

## Component Rule Expectations
- Define required states: default, hover, focus-visible, active, disabled, loading, error (as relevant).
- Describe interaction behavior for keyboard, pointer, and touch.
- State spacing, typography, and color-token usage explicitly.
- Include responsive behavior and edge cases (long labels, empty states, overflow).

## Quality Gates
- No rule should depend on ambiguous adjectives alone; anchor each rule to a token, threshold, or example.
- Every accessibility statement must be testable in implementation.
- Prefer system consistency over one-off local optimizations.
- Flag conflicts between aesthetics and accessibility, then prioritize accessibility.

## Example Constraint Language
- Use "must" for non-negotiable rules and "should" for recommendations.
- Pair every do-rule with at least one concrete don't-example.
- If introducing a new pattern, include migration guidance for existing components.

<!-- TYPEUI_SH_MANAGED_END -->

## Jebakan

- Cerita tidak boleh menutupi CTA yang tidak jelas; aksi utama harus selalu terlihat.
- Abril Fatface berat untuk web: subset + WOFF2 + `font-display: swap`, jangan blocking render.
- Playful bukan alasan kontras rendah; 4.5:1 teks normal tetap wajib. Terukur: putih di atas `#3B82F6` hanya 3.68:1 dan `#8B5CF6` 4.23:1 — pakai `#111827` untuk teks normal atau gelapkan aksennya.
- Animasi tanpa `prefers-reduced-motion` melanggar aksesibilitas.
- Copy "concise" bukan berarti ambigu; label harus spesifik.
- Token contoh di DESIGN.md bukan identitas brand existing; adaptasi dan uji kontras nyata.
- Fokus keyboard yang tak terlihat mematahkan klaim keyboard-first.
- Jangan menyampaikan status hanya dengan warna.
- Spacing rhythm yang berubah antar section membuat narasi visual terasa acak.

## Verifikasi
- Jalankan `npx @axe-core/cli http://localhost:3000 --exit`; 0 violation sebelum selesai.
- Cek pasangan warna utama dengan script kontras (4.5:1 normal, 3:1 besar/UI).
- Uji navigasi keyboard: fokus terlihat, urutan masuk akal, tidak trapped.
- Uji satu section dengan label panjang/teks 200%: tidak overflow dan hierarki tetap.
- Cek font: `curl -sI http://localhost:3000/fonts/inter.woff2` 200 dan ukuran wajar.

```bash
python3 - <<'PY'
def lum(h):
    c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    c = [x/12.92 if x <= 0.03928 else ((x+0.055)/1.055)**2.4 for x in c]
    return 0.2126*c[0] + 0.7152*c[1] + 0.0722*c[2]
def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la+0.05)/(lb+0.05)
print(ratio('#111827', '#FFFFFF'))
PY
```

## Sumber
- https://www.interaction-design.org/literature/topics/storytelling
- https://www.w3.org/TR/WCAG22/
- https://www.designtokens.org/
- https://en.wikipedia.org/wiki/Storytelling

## Rujukan
- `DESIGN.md` — token, tipografi, dan palet bergaya storytelling.
