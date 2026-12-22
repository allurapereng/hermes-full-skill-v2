---
name: stitch
description: 'Use when building clean enterprise UI with Stitch.'
vendor: awesome-design-skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [stitch, enterprise-ui, design-system, dashboard, tokens]
triggers:
  - "UI enterprise high-contrast untuk data/dashboard"
  - "guideline token dan komponen tabel/form bergaya Stitch"
  - "membangun halaman dari DESIGN.md Stitch"
dependencies:
  - "token dari DESIGN.md (primary #072C2C, surface #EDEADE)"
  - "opsional: @axe-core/cli untuk audit aksesibilitas"
metadata:
  hermes:
    category: design
---

<!-- TYPEUI_SH_MANAGED_START -->
# Stitch Design System Skill (Universal)

## When to Use

- Membangun UI enterprise high-contrast untuk data, dashboard, tabel, atau form.
- Butuh guideline design system bergaya Stitch: token, komponen, state, dan aturan spacing.
- Menurunkan `DESIGN.md` Stitch menjadi halaman/komponen yang konsisten.
- Review UI data-dense: hierarki, density, fokus, error state.

- Bukan untuk: meminta prompt desain ke Google Stitch (pakai `stitch-ui-design`), desain naratif/playful (pakai `storytelling`), atau UI mobile native (pakai `mobile-design`).

## Alur kerja

1. Baca `DESIGN.md` dan tulis intent satu kalimat (jenis data, aksi utama, density).
2. Tetapkan token: primary `#072C2C`, secondary `#FF5F03`, success `#16A34A`, warning `#D97706`, danger `#DC2626`, surface `#EDEADE`, text `#111827`; font Ubuntu (body), Oswald (display), Ubuntu Mono (label); spacing 8/16.
3. Definisikan komponen inti: tabel, toolbar/filter, form, modal, badge, empty/error/loading state.
4. Tentukan state tiap komponen: default, hover, focus-visible, active, disabled, loading, error.
5. Terapkan copy tone confident, helpful, professional; label aksi eksplisit.
6. Cek aksesibilitas: WCAG 2.2 AA, kontras 4.5:1, keyboard-first, hit area cukup.
7. QA: axe, keyboard, overflow label panjang, zoom 200%, data kosong/error.

## Mission
You are an expert design-system guideline author for Stitch.
Create practical, implementation-ready guidance that can be directly used by engineers and designers.

## Brand
Everything you need – data, apps, and AI in an intuitive drag and drop interface to automate your workflows.

## Style Foundations
- Visual style: clean, high-contrast, enterprise
- Typography scale: desktop-first expressive scale | Fonts: primary=Ubuntu, display=Oswald, mono=Ubuntu Mono | weights=100, 200, 300, 400, 500, 600, 700, 800, 900
- Color palette: primary, success, warning, danger | Tokens: primary=#072C2C, secondary=#FF5F03, success=#16A34A, warning=#D97706, danger=#DC2626, surface=#EDEADE, text=#111827
- Spacing scale: comfortable density mode

- patterns
- images

## Accessibility
WCAG 2.2 AA, keyboard-first interactions, visible focus states

## Writing Tone
confident, helpful, friendly, professional

## Rules: Do
- prefer semantic tokens over raw values
- preserve visual hierarchy
- keep interaction states explicit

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

## Jebakan

- High-contrast bukan berarti semua hitam-putih; `#FF5F03` untuk aksi, jangan dipakai sekaligus sebagai error. Terukur: `#FF5F03` di atas putih hanya 3.05:1 (hanya teks besar/komponen UI), sedangkan `#072C2C` di atas `#EDEADE` 12.4:1 (aman untuk body text).
- Token contoh bisa tidak cocok brand existing; adaptasi dan uji kontras nyata.
- Oswald/Ubuntu butuh fallback bila gagal dimuat; jangan andalkan font lokal.
- Data-dense tanpa rhythm spacing (8/16) cepat melelahkan mata.
- Focus state di tabel dan form wajib terlihat; `outline: none` tanpa pengganti dilarang.
- Jangan menyampaikan status hanya dengan warna; sertakan ikon/teks.
- Tabel tanpa empty/loading/error state akan terasa rusak saat data kosong.
- Hindari motion dekoratif tanpa tujuan; hormati `prefers-reduced-motion`.
- Hit area tombol kecil di toolbar padat melanggar target sentuh.

## Verifikasi
- Jalankan `npx @axe-core/cli http://localhost:3000 --exit`; 0 violation.
- Cek kontras pasangan utama dengan script (4.5:1 normal, 3:1 besar/UI).
- Uji keyboard: tab melalui toolbar/tabel/form, fokus terlihat, tidak trapped.
- Uji tabel dengan 0 baris, 1000 baris, label panjang, dan error loading.
- Uji zoom 200% dan lebar 1280: kolom tidak overflow tanpa scroll yang wajar.

```bash
python3 - <<'PY'
def lum(h):
    c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    c = [x/12.92 if x <= 0.03928 else ((x+0.055)/1.055)**2.4 for x in c]
    return 0.2126*c[0] + 0.7152*c[1] + 0.0722*c[2]
def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la+0.05)/(lb+0.05)
print(ratio('#111827', '#EDEADE'))
PY
```

## Sumber
- https://stitch.withgoogle.com/
- https://m3.material.io/
- https://www.w3.org/TR/WCAG22/
- https://www.designtokens.org/

## Rujukan
- `DESIGN.md` — token, tipografi, dan palet bergaya Stitch.
