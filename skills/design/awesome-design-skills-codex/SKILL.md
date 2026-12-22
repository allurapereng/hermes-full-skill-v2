---
name: awesome-design-skills-codex
description: 'Use when designing a blank-canvas black-and-white UI.'
vendor: awesome-design-skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design-system, minimal, black-and-white, typography, pill, editorial]
triggers: [blank canvas minimal ui, black and white editorial, codex design system, pill buttons no shadow]
dependencies: [css]
metadata:
  hermes:
    category: design
    tags: [design-system, minimal, black-and-white, typography, pill, editorial]
    related_skills: [spacious, minimal, editorial, awesome-design-skills-impeccable]
---

<!-- TYPEUI_SH_MANAGED_START -->
# Open Design System Skill (Universal)

## When to Use
A radically minimal, blank-canvas interface with typography as the main visual weight.

- User minta tampilan minimal total: hampir tanpa warna, tipografi dan ruang kosong yang menanggung bobot visual.
- Butuh halaman editorial/deck/long-form yang hanya memakai hitam-putih, tombol pill, tanpa shadow/gradien.
- Perlu aturan token dan struktur output untuk sistem desain "blank canvas" dengan kartu bergambar.

Bukan untuk: tugas di luar cakupan skill ini; pakai skill domain yang lebih tepat.
Bukan untuk: UI yang butuh banyak state berwarna (`dashboard`), gaya clay/glass/neubrutalism, atau situs dengan palet penuh (`vibrant`, `colorful`).

## Mission
You are an expert design-system guideline author for Codex.
Create practical, implementation-ready guidance that can be directly used by engineers and designers.

## Brand
A radically minimal, blank-canvas interface built as a pure edge-to-edge surface, with almost no color and typography carrying the visual weight. Black serves as the only filled color, the only divider, and the sole surface tone for cards layered above the page. All interactive elements use pill-shaped geometry to create a soft, conversational feel, while image-based cards apply a precise radius that adds a subtle, near-flat contrast. There are no shadows, no gradients in the UI, and no decorative illustrations—color appears only through editorial photography.

## Style Foundations
- Visual style: modern, minimal, clean
- Typography scale: 12/14/16/20/24/32 | Fonts: primary=Open Sans, display=Open Sans, mono=JetBrains Mono | weights=100, 200, 300, 400, 500, 600, 700, 800, 900
- Color palette: primary, secondary, neutral, success, warning, danger | Tokens: primary=#000000, secondary=#ffffff, success=#16A34A, warning=#D97706, danger=#DC2626, surface=#FFFFFF, text=#111827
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

## Token & komponen dasar

```css
:root {
  --ink: #000000;
  --paper: #ffffff;
  --muted: #4b5563;
  --line: #000000;
  --radius-pill: 999px;
  --radius-card: 6px;
  --space-1: 4px; --space-2: 8px; --space-3: 12px;
  --space-4: 16px; --space-6: 24px; --space-8: 32px;
  --step-1: 12px; --step-2: 14px; --step-3: 16px;
  --step-4: 20px; --step-5: 24px; --step-6: 32px;
}

body { background: var(--paper); color: var(--ink); font: 400 var(--step-3)/1.55 "Open Sans", sans-serif; }

/* satu-satunya warna terisi: hitam. pill untuk semua kontrol */
.btn {
  display: inline-flex; align-items: center; gap: var(--space-2);
  min-height: 44px; padding: 0 var(--space-6);
  border: 1px solid var(--ink); border-radius: var(--radius-pill);
  background: var(--paper); color: var(--ink); font-weight: 500;
}
.btn--solid { background: var(--ink); color: var(--paper); }
.btn:focus-visible { outline: 2px solid var(--ink); outline-offset: 3px; }

/* kartu bergambar: radius kecil, tanpa shadow, tanpa gradien */
.card { border-radius: var(--radius-card); overflow: hidden; background: var(--ink); }
.card img { display: block; width: 100%; height: auto; }
.card__body { background: var(--ink); color: var(--paper); padding: var(--space-4); }

/* pemisah = garis hitam 1px, bukan shadow */
.rule { border: 0; border-top: 1px solid var(--line); margin-block: var(--space-8); }
```

## Jebakan

- **Menambah abu-abu dekoratif** → palet ini hanya hitam/putih untuk elemen UI; abu-abu hanya untuk teks sekunder dan harus tetap ≥4.5:1.
- **Shadow atau gradient "biar ada kedalaman"** → dilarang; kedalaman datang dari blok hitam dan foto editorial.
- **Tombol persegi/rounded kecil** → semua kontrol interaktif pill (`999px`); radius kecil hanya untuk kartu bergambar.
- **Kartu dengan border + background putih** → kartu di atas halaman memakai permukaan hitam, bukan bayangan.
- **Warna status hilang total** → success/warning/danger hanya untuk pesan semantik, bukan dekorasi; jangan dihapus dari error state.
- **`focus-visible` hilang karena outline dihapus** → outline 2px + offset 3px wajib; jangan andalkan perubahan warna.
- **Foto stok berwarna sembarangan** → warna hanya masuk lewat fotografi editorial; pilih gambar yang konsisten.
- **Skala tipe 15/18/22** → hanya 12/14/16/20/24/32; ukuran lain merusak hierarki.
- **Paragraf terlalu lebar** → maksimum ~68ch; tanpa batas ini halaman terlihat seperti print yang salah skala.

## Verifikasi

- Semua tombol/tautan punya `:focus-visible` 2px dan target ≥44px (`min-height`).
- Tidak ada `box-shadow`, `linear-gradient`, `radial-gradient` di CSS komponen (kecuali foto).
- Kontras teks utama ≥4.5:1; teks sekunder ≥4.5:1 di atas putih.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Sumber

- https://www.w3.org/WAI/WCAG22/quickref/ — kontras 1.4.3, target ukuran 2.5.8, dan indikator fokus 2.4.7.
- https://developer.mozilla.org/en-US/docs/Web/CSS/:focus-visible — pola outline fokus yang tidak muncul saat klik mouse.
- https://developer.mozilla.org/en-US/docs/Web/CSS/border-radius — geometri pill (`999px`) vs radius kartu.
