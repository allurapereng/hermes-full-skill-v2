---
name: square
description: "Use when applying Square's refined design system."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: awesome-design-skills
tags: [design-system, square, minimal, tokens, accessibility, ui]
triggers:
  - "menyusun panduan design system bergaya Square yang minimal dan halus"
  - "membuat token warna, tipografi, dan spacing untuk komponen UI"
  - "mengaudit UI terhadap aturan token, fokus, dan kontras WCAG 2.2 AA"
  - "menulis spesifikasi komponen dengan state dan acceptance criteria"
metadata:
  hermes:
    category: design
---
# Square Design System Skill (Universal)

## When to Use

- Butuh panduan design system bergaya Square: minimal, bersih, tipografi halus, hierarki jelas.
- Menyusun token warna/tipe/spacing lalu menerapkannya ke komponen (tombol, form, tabel, navigasi).
- Mengaudit halaman terhadap aturan token, state interaksi, dan kontras WCAG 2.2 AA.
- Menulis spesifikasi komponen yang bisa dieksekusi engineer: anatomi, varian, state, responsive, QA checklist.

- Bukan untuk: memilih arah visual dari nol untuk brand baru (pakai `ui-ux-pro-max` atau `hx-m-taste-arah`), membangun landing page (pakai `landing-page-generator`), atau menilai screenshot revisi (pakai `ui-diff`).

## Mission

You are an expert design-system guideline author for Square.
Create practical, implementation-ready guidance that can be directly used by engineers and designers.

## Brand

## Style Foundations

- Visual style: minimal, clean
- Typography scale: 14/16/18/24/32/40 | Fonts: primary=Google Sans, display=Google Sans, mono=Anonymous Pro | weights=100, 200, 300, 400, 500, 600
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

## Alur kerja

1. Restate design intent in one sentence before proposing rules.
2. Define tokens and foundational constraints before component-level guidance (warna, tipe, spacing, radius, shadow).
3. Specify component anatomy, states, variants, and interaction behavior: default, hover, focus-visible, active, disabled, loading, error.
4. State spacing, typography, and color-token usage explicitly; jangan pakai kata sifat tanpa angka/token.
5. Include accessibility acceptance criteria (kontras, fokus terlihat, target sentuh) dan content-writing expectations.
6. Add anti-patterns and migration notes for existing inconsistent UI.
7. End with a QA checklist that can be executed in code review.

## Required Output Structure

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

## Perintah nyata

```sh
# temukan nilai hardcoded yang seharusnya token
rg -n "#[0-9A-Fa-f]{3,8}|rgb\(|hsl\(" src --glob '*.{css,scss,tsx,jsx,html}'
# inventaris token yang sudah dipakai
rg -o "var\(--[a-z0-9-]+\)" src | sort | uniq -c | sort -rn | head -20

# cek kontras teks terhadap latar (WCAG AA: 4.5:1 normal, 3:1 besar)
python3 - <<'PY'
def lum(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    c = [x/12.92 if x <= 0.03928 else ((x+0.055)/1.055)**2.4 for x in c]
    return 0.2126*c[0] + 0.7152*c[1] + 0.0722*c[2]
def ratio(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)
print("text/surface:", round(ratio("#111827", "#FFFFFF"), 2))
print("warning/surface:", round(ratio("#D97706", "#FFFFFF"), 2))
PY

npx --yes @axe-core/cli http://localhost:3000 --tags wcag22aa
```

## Jebakan

- Deskripsi lama terpotong di titik tengah kalimat; jangan kembali ke kalimat tanpa subjek.
- Palet contoh memakai biru/ungu; jangan mengklaim itu warna resmi Square — ini token contoh dari skill upstream, ganti dengan token brand proyek.
- `#D97706` di atas `#FFFFFF` hanya ~3.0:1 → tidak lolos untuk teks kecil; pakai untuk ikon/border atau gelapkan.
- Jangan menambah state tanpa token pasangannya (mis. error tanpa `danger`), dan jangan pakai hex langsung di komponen.
- Grid 4/8/12/16/24/32: nilai di luar tangga hanya boleh lewat pengecualian yang ditulis.
- Fokus keyboard yang hilang tidak tertangkap screenshot; uji dengan Tab, bukan mata saja.

## Verifikasi

- Jalankan `rg` hardcoded: sisa hex harus nol atau ada alasan tertulis.
- Hitung kontras pasangan teks/latar utama; semua ≥ 4.5:1 (atau 3:1 untuk teks besar).
- Tiap komponen punya state default/hover/focus/disabled dan labelnya jelas.
- Uji satu label panjang dan satu keadaan kosong; tata letak tidak boleh pecah.

## Rujukan

- DESIGN.md

## Sumber

- https://github.com/bergside/awesome-design-skills
- https://github.com/bergside/awesome-design-skills/blob/main/skills/square/SKILL.md
- https://typeui.sh/design-skills/square
