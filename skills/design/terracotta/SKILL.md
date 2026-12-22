---
name: terracotta
description: 'Use when a sun-baked, clay-toned editorial interface.'
vendor: awesome-design-skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: design
---

<!-- TYPEUI_SH_MANAGED_START -->
# Terracotta Design System Skill (Universal)

## When to Use

- Brief minta nuansa hangat, tanah liat, dan editorial: artikel panjang, blog, newsletter, studi kasus.
- Butuh permukaan krem, judul serif, dan satu aksen terakota tanpa palet tambahan.
- Merapikan halaman baca panjang yang ritme barisnya belum enak dibaca di ponsel.

- Bukan untuk: UI minimalis sans-serif (`sleek`), tampilan brutalis (`brutalism`), atau dashboard padat data (`enterprise`).

## Mission
You are an expert design-system guideline author for Terracotta.
Create practical, implementation-ready guidance that can be directly used by engineers and designers.

## Brand
A sun-baked, clay-toned editorial interface built on warm cream surfaces, ink-brown headlines set in a display serif, and a single terracotta accent. Earthy, human, and content-first — tuned for long-form reading, blogs, storytelling, and editorial layouts where readability and visual rhythm matter.

## Style Foundations
- Visual style: modern, clean, high-contrast, playful
- Typography scale: 14/16/18/24/32/40 | Fonts: primary=DM Serif Display, display=DM Serif Display, mono=JetBrains Mono | weights=100, 200, 300, 400, 500, 600, 700, 800, 900
- Color palette: primary, neutral, success, warning, danger | Tokens: primary=#C56A3C, secondary=#F3E9D8, success=#16A34A, warning=#D97706, danger=#DC2626, surface=#FFFFFF, text=#111827
- Spacing scale: 4/8/12/16/24/32

## Accessibility
WCAG 2.2 AA, keyboard-first interactions, visible focus states, 44px+ touch targets, high-contrast support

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

1. Tetapkan niat: "artikel panjang yang terasa seperti majalah cetak, bukan landing SaaS".
2. Kunci permukaan `#F3E9D8` (krem) untuk latar baca, `#FFFFFF` untuk kartu; tinta `#111827`.
3. Pakai `DM Serif Display` hanya untuk judul/heading; body serif ≥18px dengan line-height ≥1.6 — di bawah itu ganti ke sans.
4. Aksen `#C56A3C` untuk tautan/penanda, bukan untuk teks paragraf; ukur kontras sebelum dipakai.
5. Susun ritme: lebar kolom 60–75ch, spasi 4/8/12/16/24/32, pemisah hairline, tak ada bayangan berat.
6. Tutup dengan cek a11y + baca 320px + zoom 200%.

## Perintah

Cek kontras di kedua permukaan (krem dan putih):

```bash
python3 - <<'PY'
def lum(h):
    r,g,b=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    f=lambda c: c/12.92 if c<=0.03928 else ((c+0.055)/1.055)**2.4
    return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)
def cr(a,b):
    x,y=sorted((lum(a),lum(b)),reverse=True); return (x+0.05)/(y+0.05)
for fg,bg in [("#111827","#F3E9D8"),("#111827","#FFFFFF"),("#C56A3C","#F3E9D8"),("#C56A3C","#FFFFFF"),("#DC2626","#F3E9D8")]:
    print(f"{fg} on {bg}: {cr(fg,bg):.2f}:1")
PY
```

Cek font serif benar-benar terpasang dan ukuran body tidak di bawah 18px:

```bash
fc-list | grep -i "DM Serif Display" || echo "font belum terpasang"
grep -rEn "font-size:\s*(1[0-7]|[0-9])px" src/ | grep -i "serif\|body"
```

## Jebakan

- `#C56A3C` di atas krem `#F3E9D8` = 3.17:1 → hanya untuk teks besar/penanda; body/link di krem butuh `#111827` (14.75:1) atau aksen yang dipekatkan.
- `#C56A3C` di atas putih = 3.82:1; masih di bawah 4.5 untuk teks normal.
- Body serif 14–16px di ponsel → batang huruf menipis; naikkan ke ≥18px atau beralih ke sans untuk body.
- Memakai `#F3E9D8` sebagai warna teks di atas putih; ia permukaan, bukan tinta.
- Menambah warna kedua (hijau/kuning) merusak "satu aksen terakota".
- Kartu dengan bayangan blur dan radius besar → keluar dari bahasa cetak; cukup hairline 1px.
- Lebar kolom > 90ch → mata kehilangan baris; kunci 60–75ch.

## Verifikasi

- Skrip kontras dijalankan; `#111827` di krem ≥ 14:1, `#C56A3C` tidak dipakai untuk body.
- Ulangi dengan pasangan sengaja salah (`#C56A3C` di `#F3E9D8`) → angka < 4.5.
- Baca satu paragraf di 320px dan zoom 200%: tidak ada overflow horizontal.
- Keyboard-only: tautan dan tombol punya `focus-visible` yang jelas di latar krem.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://www.w3.org/WAI/WCAG22/quickref/ — ambang kontras 1.4.3/1.4.11 dan fokus.
- https://www.designtokens.org/tr/drafts/format/ — token warna/spasi sebagai CSS variables.
- https://fonts.google.com/specimen/DM+Serif+Display — keluarga font dan bobot yang tersedia.
- https://webaim.org/resources/contrastchecker/ — pembanding hitungan kontras manual.
