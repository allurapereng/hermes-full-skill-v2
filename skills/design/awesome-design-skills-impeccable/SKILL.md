---
name: awesome-design-skills-impeccable
description: 'Use when an editorial-poster UI needs warm amber style.'
vendor: awesome-design-skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: design
---

<!-- TYPEUI_SH_MANAGED_START -->
# Impeccable Design System Skill (Universal)

## When to Use — kapan dipakai

- Pengguna minta estetika **editorial-poster**: tipografi grafis, blok krem dan burnt-orange bergantian, aksen amber, kesan cetak modern dan percaya diri.
- Butuh aturan design-system siap implementasi untuk arah "Impeccable": token warna `#CC8800`/`#C55221`, skala tipe 12/14/16/20/24/32, font `Chakra Petch` + `JetBrains Mono`.
- Sedang menulis atau mereview `DESIGN.md` / halaman yang memakai section bergantian cream dan burnt orange.
- Bukan untuk: UI ceria playful (pakai `vibrant`), UI minimal tanpa aksen (pakai `minimal`), atau pekerjaan non-desain.

## Mission
You are an expert design-system guideline author for Impeccable.
Create practical, implementation-ready guidance that can be directly used by engineers and designers.

## Brand
A modern, graphic, editorial-poster aesthetic — warm and confident — built on alternating cream and burnt orange sections, an amber brand color.

## Style Foundations
- Visual style: modern, clean, high-contrast
- Typography scale: 12/14/16/20/24/32 | Fonts: primary=Chakra Petch, display=Chakra Petch, mono=JetBrains Mono | weights=100, 200, 300, 400, 500, 600, 700, 800, 900
- Color palette: primary, neutral, success, warning, danger | Tokens: primary=#CC8800, secondary=#C55221, success=#16A34A, warning=#D97706, danger=#DC2626, surface=#FFFFFF, text=#111827
- Spacing scale: 4/8/12/16/24/32
- Radius (dari `DESIGN.md`): sm=4px, md=8px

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

## Alur kerja

1. Baca `DESIGN.md` di folder skill; pakai token kanonik (`primary #CC8800`, `secondary #C55221`, `text #111827`, spacing 4/8/12/16/24/32).
2. Susun ritme halaman: section cream/putih (`#FFFFFF`) bergantian dengan blok burnt-orange (`#C55221`); amber hanya sebagai aksen, bukan latar teks panjang.
3. Pakai `Chakra Petch` untuk display dan body, `JetBrains Mono` untuk label/meta; skala 12/14/16/20/24/32.
4. Tetapkan anatomi komponen: hero editorial, kartu, label caps, tombol, state fokus/disabled.
5. Tulis acceptance criteria yang dapat diuji (rasio kontras, ukuran tipe, ritme jarak, fokus keyboard).
6. Jalankan pemeriksaan kontras sebelum menyerahkan spec.

## Perintah nyata

```bash
# 1) Lihat token kanonik
sed -n '1,31p' DESIGN.md

# 2) Cek kontras pasangan yang direncanakan (WCAG 2.2)
python3 - <<'PY'
def lum(h):
    h = h.lstrip('#'); r, g, b = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
def ratio(a, b):
    l1, l2 = sorted((lum(a), lum(b)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)
pairs = [("#111827", "#FFFFFF", "text on surface"),
         ("#CC8800", "#FFFFFF", "amber on white"),
         ("#C55221", "#FFFFFF", "burnt orange on white"),
         ("#FFFFFF", "#C55221", "white on burnt orange")]
for fg, bg, use in pairs:
    r = ratio(fg, bg)
    print(f"{use:26} {fg} on {bg} = {r:.2f}:1  AA-normal={'LULUS' if r >= 4.5 else 'GAGAL'}")
PY
```

Angka yang benar: text/white **17.74:1**; amber/white **2.96:1** (gagal AA normal DAN di bawah 3:1 untuk teks besar); burnt-orange/white **4.56:1** (lulus AA normal); putih di atas burnt-orange juga **4.56:1**.

## Jebakan

- `primary #CC8800` di atas putih hanya **2.96:1** — jangan dipakai untuk teks sekecil apa pun; amber hanya untuk garis, ikon dekoratif, atau latar dengan teks gelap/gelap-pekat yang diuji ulang.
- `#C55221` lolos AA normal (4.56:1) tetapi tipis; jangan turunkan opasitas teks atau menimpanya dengan gradien.
- Ritme "cream dan burnt orange bergantian" tidak boleh membuat teks putih di atas oranye muda; selalu ukur pasangan aktual.
- Spacing hanya 4/8/12/16/24/32; jarak 6/10/14 merusak ritme editorial.
- `Chakra Petch` kurang terbaca di ukuran 12px; label 12px pakai `JetBrains Mono`, atau naikkan body ke 14–16px.

## Verifikasi

- Jalankan script kontras; empat baris harus muncul, dan amber/white harus GAGAL.
- Uji satu halaman dengan amber sebagai teks body — pemeriksaan harus menolaknya; perbaiki ke `#111827`.
- Periksa `grep -nE '#[0-9A-Fa-f]{6}' DESIGN.md` cocok dengan palet di SKILL.md; tidak ada token liar.

## Sumber

- https://www.designtokens.org/tr/drafts/format/ — spesifikasi format token desain.
- https://www.w3.org/WAI/WCAG22/quickref/ — ambang kontras 4.5:1 / 3:1 dan kriteria 2.2 lainnya.
- https://www.w3.org/WAI/tutorials/forms/ — state form, label, error yang dapat diakses.
- https://www.a11yproject.com/checklist/ — checklist audit aksesibilitas praktis.
