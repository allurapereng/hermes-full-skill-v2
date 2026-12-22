---
name: awesome-design-skills-sketch
description: "Use when a hand-drawn sketch UI fits a friendly brand."
vendor: awesome-design-skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: design
---

<!-- TYPEUI_SH_MANAGED_START -->
# Sketch Design System Skill (Universal)

## When to Use

- Brief minta tampilan ramah, terasa digambar tangan: sketsa pensil, kertas krem, kartu bergaris putus-putus.
- Produk edukasi, komunitas, atau landing yang harus terasa personal dan tidak korporat.
- Butuh aksen teal lembut + bayangan "pensil" offset pada kartu dan tombol pil.

- Bukan untuk: minimalisme bersih tanpa tekstur (`sleek`), tampilan brutalis (`brutalism`), atau sistem korporat padat (`enterprise`).

## Mission
You are an expert design-system guideline author for Sketch.
Create practical, implementation-ready guidance that can be directly used by engineers and designers.

## Brand
A friendly, hand-drawn sketch interface inspired by pencil illustrations on warm cream paper. Soft teal brand accents, hand-written display headings, rounded pill controls, dashed card outlines, and chunky offset "pencil-drawn" shadows give every surface a tactile, illustrated feel.

## Style Foundations
- Visual style: modern, clean, high-contrast
- Typography scale: 12/14/16/20/24/32 | Fonts: primary=Delicious Handrawn, display=Delicious Handrawn, mono=JetBrains Mono | weights=100, 200, 300, 400, 500, 600, 700, 800, 900
- Color palette: primary, secondary, neutral, success, warning, danger | Tokens: primary=#1DAD97, secondary=#F4EDE0, success=#16A34A, warning=#D97706, danger=#DC2626, surface=#FFFFFF, text=#111827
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

## Alur kerja

1. Tetapkan satu kalimat niat ("halaman kelas online yang terasa seperti buku catatan").
2. Pasang fondasi: permukaan `#F4EDE0`/`#FFFFFF`, tinta `#111827`, aksen `#1DAD97`; radius penuh untuk pil, `12–16px` untuk kartu.
3. Terapkan garis putus-putus hanya pada kartu/pemisah (`border: 2px dashed`) dan bayangan offset keras (`box-shadow: 4px 4px 0 #111827`), bukan blur.
4. Font: `Delicious Handrawn` untuk display/judul saja; body ≥18px atau ganti ke `Inter`/sistem agar tetap terbaca. `JetBrains Mono` untuk label.
5. Bangun state: default, hover (geser 2px + bayangan mengecil), focus-visible (outline 3px), disabled (opacity 0.55), error (teks + ikon, bukan hanya warna).
6. Uji keyboard, zoom 200%, dan 320px; pastikan garis putus-putus tidak memotong teks.

## Perintah

Cek kontras token (ambang WCAG 2.2: 4.5:1 body, 3:1 teks besar/komponen):

```bash
python3 - <<'PY'
def lum(h):
    r,g,b=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    f=lambda c: c/12.92 if c<=0.03928 else ((c+0.055)/1.055)**2.4
    return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)
def cr(a,b):
    x,y=sorted((lum(a),lum(b)),reverse=True); return (x+0.05)/(y+0.05)
for fg,bg in [("#111827","#FFFFFF"),("#111827","#F4EDE0"),("#111827","#1DAD97"),("#1DAD97","#FFFFFF"),("#DC2626","#FFFFFF")]:
    print(f"{fg} on {bg}: {cr(fg,bg):.2f}:1")
PY
```

Cek font dan fallback benar-benar dimuat, bukan faux bold dari sistem:

```bash
fc-list | grep -i "Delicious Handrawn" || echo "font belum terpasang"
grep -rn "font-family" src/ | grep -v "Inter\|JetBrains\|\"sans-serif\""
```

## Jebakan

- `#1DAD97` sebagai teks di atas putih = 2.81:1 → gagal bahkan untuk 3:1. Pakai sebagai latar dengan tinta `#111827` (6.32:1), atau pekatkan aksen sebelum dipakai sebagai teks.
- `#F4EDE0` sebagai teks di atas putih nyaris hilang; ia warna permukaan, bukan warna teks.
- Body memakai Delicious Handrawn 14px → huruf `a/e/o` saling menutup; batasi ke judul atau naikkan ukuran.
- Garis putus-putus di semua tempat (termasuk teks) → ramai dan aksesibilitas turun; simpan untuk kartu saja.
- Bayangan blur lembut bertabrakan dengan konsep pensil; konsep ini butuh offset keras tanpa blur.
- Pil tanpa `min-height: 44px` → target sentuh terlalu kecil di ponsel.
- Angka/label di kolom tanpa font mono → kolom tidak sejajar.

## Verifikasi

- Skrip kontras dijalankan; `#111827` di kedua permukaan ≥ 15:1, aksen tidak dipakai sebagai teks putih.
- Ulangi dengan satu pasangan salah (`#1DAD97` di `#FFFFFF`) → skrip melaporkan < 3.
- Keyboard-only: semua kontrol tercapai, `focus-visible` terlihat di atas bayangan offset.
- 320px + zoom 200%: garis putus-putus dan bayangan tidak menimpa teks.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://www.w3.org/WAI/WCAG22/quickref/ — ambang kontras dan fokus.
- https://www.designtokens.org/tr/drafts/format/ — token warna/spasi yang bisa dipetakan ke CSS vars.
- https://webaim.org/resources/contrastchecker/ — pembanding hasil hitungan manual.
- https://www.nngroup.com/articles/visual-hierarchy-ux-definition/ — hierarki saat gaya ilustratif dipakai berlebihan.
