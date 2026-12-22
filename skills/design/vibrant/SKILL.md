---
name: vibrant
description: 'Use when a lively, colorful, bold playful UI is needed.'
vendor: awesome-design-skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: design
---

<!-- TYPEUI_SH_MANAGED_START -->
# Vibrant Design System Skill (Universal)

## When to Use — kapan dipakai

- Pengguna minta UI yang **lively, colorful, bold, playful** — produk konsumen, edukasi anak muda, event, landing page yang harus terasa energik.
- Butuh aturan design-system siap implementasi untuk arah "Vibrant": token warna, skala tipografi, spacing, state komponen, dan kriteria aksesibilitas.
- Sedang menulis atau mereview `DESIGN.md` / CSS variables yang harus memakai palet `#7C61D4` + `#EAAE87`.
- Bukan untuk: arah editorial-poster kontras tinggi beraksen amber (pakai `awesome-design-skills-impeccable`), UI tenang/minimal (pakai `minimal`/`clean`), atau tugas di luar desain.

## Mission
You are an expert design-system guideline author for Vibrant.
Create practical, implementation-ready guidance that can be directly used by engineers and designers.

## Brand
Vibrant style: lively, colorful design with bold playful typography, warm accents, and dynamic visual energy.

## Style Foundations
- Visual style: modern, clean, bold, playful
- Typography scale: 14/16/18/24/32/40 | Fonts: primary=Noto Sans, display=Fascinate, mono=Fira Code | weights=100, 200, 300, 400, 500, 600, 700, 800, 900
- Color palette: primary, secondary, neutral, success | Tokens: primary=#7C61D4, secondary=#EAAE87, success=#16A34A, warning=#D97706, danger=#DC2626, surface=#FFFFFF, text=#2F281D
- Spacing scale: 2/4/8/12/16/24/32/48
- Radius (dari `DESIGN.md`): sm=4px, md=8px

## Accessibility
WCAG 2.2 AA, keyboard-first interactions, visible focus states, screen-reader tested labels, reduced-motion support, 44px+ touch targets, high-contrast support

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

## Alur kerja

1. Baca `DESIGN.md` di folder skill ini; ambil token kanonik (`colors`, `typography`, `rounded`, `spacing`). Jangan mengarang nilai baru.
2. Petakan token ke CSS variables semantik: `--color-primary: #7C61D4`, `--color-surface: #FFFFFF`, `--color-text: #2F281D`, `--space-4: 4px`, dst.
3. Tetapkan skala tipografi 14/16/18/24/32/40; `Fascinate` hanya untuk display/H1, `Noto Sans` untuk body, `Fira Code` untuk label/mono.
4. Tetapkan state komponen (default, hover, focus-visible, active, disabled, loading, error) + ukuran target sentuh ≥44px.
5. Tulis acceptance criteria yang bisa diuji (rasio kontras, ukuran font, jarak, fokus terlihat, `prefers-reduced-motion`).
6. Jalankan pemeriksaan kontras di bawah sebelum menyerahkan spec.

## Perintah nyata

```bash
# 1) Lihat token kanonik yang tersimpan di folder skill
sed -n '1,32p' DESIGN.md

# 2) Hitung rasio kontras WCAG untuk pasangan token yang dipakai
python3 - <<'PY'
def lum(h):
    h = h.lstrip('#'); r, g, b = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
def ratio(a, b):
    l1, l2 = sorted((lum(a), lum(b)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)
for fg, bg, use in [("#2F281D", "#FFFFFF", "text on surface"),
                    ("#7C61D4", "#FFFFFF", "primary on white"),
                    ("#EAAE87", "#FFFFFF", "secondary on white")]:
    r = ratio(fg, bg)
    print(f"{use:22} {fg} on {bg} = {r:.2f}:1  AA-normal={'LULUS' if r >= 4.5 else 'GAGAL'}")
PY
```

Hasil yang benar untuk palet ini: text/surface **14.56:1** (AAA), primary/white **4.65:1** (AA normal, tipis), secondary/white **1.93:1** (GAGAL — jangan dipakai untuk teks).

## Jebakan

- `secondary #EAAE87` di atas putih hanya **1.93:1** — pakai sebagai latar/aksen dengan teks `#2F281D`, bukan warna teks.
- `primary #7C61D4` di atas putih **4.65:1** — lolos AA normal tapi izinnya tipis; untuk teks kecil di atas primary, pakai putih (rasio sama) dan jangan turunkan opasitas.
- Jangan menambah langkah spacing di luar 2/4/8/12/16/24/32/48; jarak 6px/10px merusak ritme.
- `Fascinate` untuk display saja; memakainya untuk paragraf body merusak keterbacaan.
- Aturan "playful" tidak boleh mengalahkan target sentuh 44px, focus-visible, dan `prefers-reduced-motion`.

## Verifikasi

- Jalankan script kontras; tiga angka harus muncul dan pasangan secondary harus dilaporkan GAGAL.
- Uji satu pasangan yang sengaja salah (mis. `#EAAE87` sebagai teks) — harus ketahuan gagal, bukan lolos.
- `grep -nE '#[0-9A-Fa-f]{6}' SKILL.md` hanya boleh menemukan hex di blok token/contoh, bukan nilai mentah baru di aturan komponen.

## Sumber

- https://www.designtokens.org/tr/drafts/format/ — format token DTCG (warna, dimensi, tipografi).
- https://www.w3.org/WAI/WCAG22/quickref/ — kriteria WCAG 2.2 (kontras 1.4.3/1.4.11, target 2.5.8, fokus 2.4.7).
- https://www.w3.org/WAI/tutorials/forms/ — label, error, dan state form yang bisa diakses.
- https://www.a11yproject.com/checklist/ — checklist praktis audit UI.
