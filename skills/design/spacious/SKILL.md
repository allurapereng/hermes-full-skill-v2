---
name: spacious
description: 'Use when a UI needs whitespace and 8pt rhythm.'
vendor: awesome-design-skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design-system, whitespace, spacing, 8pt-grid, minimal, tokens]
triggers: [spacious design system, layout lapang, 8pt grid, whitespace audit]
dependencies: [css]
metadata:
  hermes:
    category: design
    tags: [design-system, whitespace, spacing, 8pt-grid, minimal, tokens]
    related_skills: [awesome-design-skills-codex, clean, minimal, ui-ux-pro-max]
---

<!-- TYPEUI_SH_MANAGED_START -->
# Spacious Design System Skill (Universal)

## When to Use
Generous whitespace, consistent padding, and a grid-based spacing rhythm.

- User minta UI terasa lapang dan mudah dipindai: padding konsisten, ritme 4/8pt, hierarki jelas.
- Proyek punya spacing acak (`13px`, `17px`, margin ad-hoc) dan perlu diseragamkan ke skala token.
- Butuh aturan desain siap-implementasi untuk dashboard, halaman konten, atau form yang padat tapi tidak sesak.

Bukan untuk: tugas di luar cakupan skill ini; pakai skill domain yang lebih tepat.
Bukan untuk: UI yang memang harus padat data (console operator: `enterprise`, `ant`), atau gaya dekoratif/berekspresi (`vibrant`, `brutalism`).

## Mission
You are an expert design-system guideline author for Spacious.
Create practical, implementation-ready guidance that can be directly used by engineers and designers.

## Brand
Spacious UI/UX design uses generous white space, consistent padding, and a 4- or 8-point grid system to create clean, readable, and intuitive interfaces

## Style Foundations
- Visual style: minimal, clean
- Typography scale: 12/14/16/18/24/30/36 | Fonts: primary=Open Sans, display=Montserrat, mono=IBM Plex Mono | weights=100, 200, 300, 400, 500, 600, 700, 800, 900
- Color palette: primary, neutral, success, warning, danger | Tokens: primary=#3B82F6, secondary=#8B5CF6, success=#16A34A, warning=#D97706, danger=#DC2626, surface=#FFFFFF, text=#111827
- Spacing scale: 8pt baseline grid

## Accessibility
WCAG 2.2 AA, keyboard-first interactions, visible focus states, semantic HTML before ARIA, screen-reader tested labels, reduced-motion support, 44px+ touch targets, high-contrast support

## Writing Tone
concise, confident, helpful, clear, friendly, professional, action-oriented, low-jargon

## Rules: Do
- prefer semantic tokens over raw values
- preserve visual hierarchy
- keep interaction states explicit
- design for empty/loading/error states
- ensure responsive behavior by default
- document accessibility rationale

## Rules: Don't
- avoid low contrast text
- avoid inconsistent spacing rhythm
- avoid decorative motion without purpose
- avoid ambiguous labels
- avoid mixing multiple visual metaphors
- avoid inaccessible hit areas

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

## Token dasar (siap pakai)

```css
:root {
  /* spacing: kelipatan 4, dipakai berpasangan agar ritme 8pt terjaga */
  --space-1: 4px;  --space-2: 8px;  --space-3: 12px; --space-4: 16px;
  --space-6: 24px; --space-8: 32px; --space-12: 48px; --space-16: 64px;

  --radius-sm: 8px; --radius-md: 12px;
  --surface: #ffffff; --text: #111827; --muted: #4b5563;
  --primary: #3b82f6; --focus: #2563eb;

  --measure: 68ch;          /* lebar baca */
  --container: 1200px;
  --gutter: clamp(16px, 4vw, 48px);
}

.container {
  max-width: var(--container);
  margin-inline: auto;
  padding-inline: var(--gutter);
}

/* ritme vertikal konsisten: semua section memakai langkah yang sama */
.stack > * + * { margin-top: var(--space-8); }
.section { padding-block: clamp(48px, 8vw, 96px); }
```

## Perintah nyata (audit spacing)

```bash
# temukan spacing ad-hoc di CSS/TSX (nilai px yang bukan kelipatan 4)
grep -rnoE "(margin|padding|gap)[a-z-]*:\s*[0-9]+px" src/ \
  | awk -F'[ :px]+' '{ if ($NF % 4 != 0) print }' | head -40

# hitung nilai spacing yang dipakai -> lihat apakah skalanya kacau
grep -rhoE "(margin|padding|gap)[a-z-]*:\s*[0-9]+px" src/ \
  | grep -oE "[0-9]+px" | sort -n | uniq -c | sort -rn

# cek target sentuh minimal 44px pada tombol/link
grep -rnE "min-height:\s*(2[0-9]|3[0-9])px" src/ | head
```

## Jebakan

- **Padding 12px di semua sisi terlihat "hampir" 8pt** — 12 boleh, tapi jangan dicampur 10/14/18 dalam satu komponen; pilih satu langkah dari skala.
- **`padding` vs `gap` bercampur** — jarak antar-item sebaiknya `gap`, jarak dalam komponen `padding`; kalau tidak, ritme berubah saat item dibungkus.
- **Max-width teks tanpa batas** — paragraf selebar 1400px melelahkan dibaca; pakai `--measure` (65-75ch).
- **Ruang kosong diisi kartu** — jangan menutup whitespace dengan card dekoratif; itu membatalkan tujuan gaya ini.
- **Container: 1440px viewport** → isi jadi terlalu lebar; `max-width` + gutter `clamp()` menjaga ritme.
- **Kontras abu-abu muda** — `--muted` tetap harus ≥4.5:1 di atas `--surface`; jangan pakai #9CA3AF untuk teks isi.
- **Skala tipografi bukan dari token** — 12/14/16/18/24/30/36 harus dipakai; `15px` merusak ritme baris dengan baseline 4pt.
- **Mobile diabaikan** — padding besar di 360px menghabiskan layar; pakai `clamp()` atau turunkan langkah spacing di breakpoint kecil.

## Verifikasi

- Hitung nilai spacing unik di kode: hasil grep hanya berisi kelipatan 4 dari skala (tidak ada 10/14/18/22).
- Cek satu komponen di 360px, 768px, 1440px: padding dan lebar teks tetap dalam batas.
- Ukur kontras teks utama dan muted dengan alat kontras → ≥4.5:1.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Sumber

- https://www.w3.org/WAI/WCAG22/quickref/ — kriteria 1.4.3 (kontras), 2.5.8 (target 24px), dan 2.4.7 (fokus terlihat).
- https://m3.material.io/foundations/layout/understanding-layout/spacing — dasar spacing dan layout grid yang sejalan dengan ritme 8pt.
- https://developer.mozilla.org/en-US/docs/Web/CSS/clamp — penerapan `clamp()` untuk gutter dan padding responsif.
