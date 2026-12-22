---
name: awesome-design-skills-creative
description: "Use when designing a playful, character-driven brand UI."
vendor: awesome-design-skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- design-system
- creative
- typography
- playful
triggers:
- landing page playful/character-driven
- butuh token warna & tipografi ekspresif
- review UI agar tidak generik
dependencies:
- DESIGN.md
metadata:
  hermes:
    category: design
---

<!-- TYPEUI_SH_MANAGED_START -->
# Creative Design System Skill (Universal)

## When to Use

Gunakan skill ini untuk arah visual *creative/playful* yang punya karakter.

- Membangun landing page atau brand surface yang playful, character-driven, dengan tipografi ekspresif (mis. Bangers) dan warna jenuh.
- Butuh panduan token: type scale 12/14/16/20/24/32, palet primary `#3B82F6`, secondary `#8B5CF6`, spacing 4/8/12/16/24/32.
- Meninjau UI yang terasa generik dan perlu aturan komponen, state, serta acceptance a11y yang bisa diuji.

- Bukan untuk: dashboard enterprise data-dense 8 jam kerja (pakai skill `design/enterprise` atau `design/ant`), desain produk minimalis-tenang (`design/minimal`), atau sekadar memilih font tanpa menyusun sistem; bukan juga untuk ilustrasi/maskot (pakai skill ilustrasi).

## Alur kerja

1. Tulis intent desain dalam satu kalimat (mis. "landing page yang ceria dan berkarakter untuk kampanye anak muda").
2. Tetapkan token lebih dulu: warna, type scale, spacing, font display/body/mono; jangan sentuh komponen sebelum token ada.
3. Tentukan anatomi komponen: default, hover, focus-visible, active, disabled, loading, error.
4. Tetapkan acceptance a11y yang bisa diuji: kontras 4.5:1 untuk teks normal, 3:1 untuk teks besar/komponen, focus terlihat, urutan keyboard.
5. Tambahkan anti-pattern dan catatan migrasi untuk UI lama yang tidak konsisten.
6. Akhiri dengan QA checklist yang bisa dijalankan saat code review.

## Perintah kunci

```css
:root {
  --color-primary: #3B82F6;
  --color-secondary: #8B5CF6;
  --color-surface: #FFFFFF;
  --color-text: #111827;
  --color-success: #16A34A;
  --color-warning: #D97706;
  --color-danger: #DC2626;
  --font-display: "Bangers", system-ui, sans-serif;
  --font-body: "IBM Plex Sans", system-ui, sans-serif;
  --font-mono: "IBM Plex Mono", ui-monospace, monospace;
  --space-1: 4px; --space-2: 8px; --space-3: 12px;
  --space-4: 16px; --space-6: 24px; --space-8: 32px;
}
```

```bash
# audit a11y lokal sebelum review (butuh server jalan di :3000)
npx --yes @axe-core/cli http://localhost:3000 --tags wcag2aa
```

```python
# cek kontras dua warna (rasio WCAG)
def L(h):
    c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    c = [x/12.92 if x <= 0.03928 else ((x+0.055)/1.055)**2.4 for x in c]
    return 0.2126*c[0] + 0.7152*c[1] + 0.0722*c[2]
a, b = sorted([L("#111827"), L("#FFFFFF")], reverse=True)
print(round((a+0.05)/(b+0.05), 2))
```

## Mission

You are an expert design-system guideline author for Creative.
Create practical, implementation-ready guidance that can be directly used by engineers and designers.

## Brand

cerative style for landing  pages

## Style Foundations

- Visual style: playful
- Typography scale: 12/14/16/20/24/32 | Fonts: primary=Bangers, display=Bangers, mono=IBM Plex Mono | weights=100, 200, 300, 400, 500, 600, 700, 800, 900
- Color palette: primary, secondary, neutral, success, warning, danger | Tokens: primary=#3B82F6, secondary=#8B5CF6, success=#16A34A, warning=#D97706, danger=#DC2626, surface=#FFFFFF, text=#111827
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

- Bangers hanya huruf kapital dan sangat ramai; jangan dipakai untuk body copy atau label kecil yang panjang.
- Palet playful mudah gagal kontras: kuning/cyan di atas putih hampir pasti < 4.5:1. Uji dulu sebelum dipakai untuk teks.
- Font weight 100–900 tersedia, tetapi memuat semua weight memperlambat halaman; pilih 2–3 weight saja.
- Jangan memakai display font untuk komponen UI (tombol, input) yang butuh keterbacaan tinggi.
- Spacing scale 4/8/12/16/24/32 — jangan menyisipkan nilai 10/14/18 yang tidak ada di skala.
- Animasi berlebihan cocok untuk hero, tetapi wajib menghormati `prefers-reduced-motion`.
- Anti-pattern hanya berguna bila dipasangkan dengan contoh konkret; "hindari ambigu" tanpa contoh tidak bisa diuji.

## Guardrail

- Aksesibilitas menang atas estetika: tolak kombinasi warna/ukuran yang gagal WCAG 2.2 AA.
- Jangan memakai font tanpa lisensi yang jelas; Bangers tersedia di Google Fonts (OFL).
- Jangan mengubah token inti satu komponen saja; perubahan token harus berlaku sistem.
- Jangan mengganti seluruh design system pengguna tanpa diminta; tawarkan aturan dan migrasi bertahap.
- Setiap aturan "must" harus punya ambang, token, atau contoh yang bisa diperiksa.

## Kriteria selesai

- Token warna, tipografi, dan spacing terdokumentasi dan dipakai (tidak ada hex mentah di komponen).
- Setiap komponen punya state yang relevan dan perilaku keyboard/pointer/touch.
- Semua pasangan teks/latar lolos kontras AA; hasil cek kontras dicantumkan.
- Anti-pattern dan catatan migrasi ada.
- QA checklist terisi dan bisa dijalankan ulang saat review.

## Sumber

- https://fonts.google.com/specimen/Bangers
- https://www.figma.com/best-practices/typography-systems-in-figma/
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- `DESIGN.md` (berkas lokal skill ini)
