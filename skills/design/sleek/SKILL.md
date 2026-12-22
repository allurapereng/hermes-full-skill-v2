---
name: sleek
description: "Use when building a sleek minimal UI with clean lines."
vendor: awesome-design-skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: design
---

<!-- TYPEUI_SH_MANAGED_START -->
# Sleek Design System Skill (Universal)

## When to Use

- Brief minta tampilan "bersih, modern, minim": garis tipis, banyak ruang putih, satu aksen warna.
- Landing, dashboard, atau halaman produk yang butuh hierarki jelas dengan palet 60-30-10.
- Merapikan UI lama yang warna, spasi, dan state interaksinya tidak konsisten.

- Bukan untuk: UI editorial serif bergaya cetak (`editorial`, `paper`), tampilan brutalis (`brutalism`), atau sistem yang wajib Material 3 (`material`).

## Mission
You are an expert design-system guideline author for Sleek.
Create practical, implementation-ready guidance that can be directly used by engineers and designers.

## Brand
Sleek UI/UX design emphasizes a modern, minimalist aesthetic ("less is more") focused on clean lines, high functionality, and reduced cognitive load. Key elements include a limited, intentional color palette (e.g., the 60-30-10 rule), subtle, non-distracting interactions, and consistent spacing.

## Style Foundations
- Visual style: modern, minimal, clean
- Typography scale: desktop-first expressive scale | Fonts: primary=Inter, display=Inter, mono=JetBrains Mono | weights=100, 200, 300, 400, 500, 600, 700, 800, 900
- Color palette: primary, neutral, success, warning, danger | Tokens: primary=#3B82F6, secondary=#8B5CF6, success=#16A34A, warning=#D97706, danger=#DC2626, surface=#FFFFFF, text=#111827
- Spacing scale: 8pt baseline grid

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

1. Tulis satu kalimat niat desain ("dashboard operasional, tenang, satu aksen biru").
2. Petakan token yang ada ke peran: `surface`, `text`, `primary`, `secondary`, `success`, `warning`, `danger`; jangan tambah hex baru sebelum token ini dipakai habis.
3. Bangun komponen dari state default → hover → focus-visible → active → disabled → loading → error. Semua state harus beda secara visual, bukan hanya warna (ikon/teks/garis).
4. Tetapkan running text `#111827` di `#FFFFFF` (17.74:1) dan cek aksen dengan skrip di bawah sebelum dipakai sebagai teks.
5. Periksa spasi pada grid 8pt dan lebar kolom; 60% neutral, 30% secondary, 10% primary.
6. Tutup dengan checklist a11y yang bisa dijalankan di review kode (fokus, kontras, label, urutan tab).

## Perintah

Cek kontras pasangan token (ambang WCAG 2.2: 4.5:1 teks normal, 3:1 teks ≥24px atau ≥18.66px bold, 3:1 komponen UI):

```bash
python3 - <<'PY'
def lum(h):
    r,g,b=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    f=lambda c: c/12.92 if c<=0.03928 else ((c+0.055)/1.055)**2.4
    return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)
def cr(a,b):
    x,y=sorted((lum(a),lum(b)),reverse=True); return (x+0.05)/(y+0.05)
for fg,bg in [("#111827","#FFFFFF"),("#3B82F6","#FFFFFF"),("#8B5CF6","#FFFFFF"),("#16A34A","#FFFFFF"),("#D97706","#FFFFFF"),("#DC2626","#FFFFFF")]:
    print(f"{fg} on {bg}: {cr(fg,bg):.2f}:1")
PY
```

Cari token mentah yang bocor ke komponen (harus memakai variabel semantik):

```bash
grep -rEn "#(3B82F6|8B5CF6|16A34A|D97706|DC2626|111827)" src/ --include="*.css" --include="*.tsx" | grep -v "tokens"
```

## Jebakan

- `#3B82F6` di atas `#FFFFFF` = 3.68:1 → lolos untuk komponen UI/teks besar, **gagal** 4.5:1 untuk body/link 16px. Jangan jadikan warna teks paragraf.
- `#D97706` (3.19:1) dan `#16A34A` (3.30:1) juga gagal ambang body; `#8B5CF6` = 4.23:1, masih di bawah 4.5.
- Memakai secondary sebagai aksen kedua membuat palet jadi tiga aksen; 60-30-10 rusak.
- State `focus-visible` dihapus (`outline: none`) tanpa pengganti → keyboard user tersesat.
- Spasi 12/20/28 di luar grid 8pt; ritme vertikal terlihat acak walau tiap komponen benar.
- "Minimalis" diartikan menghapus label; ikon tanpa teks/aria-label tidak terbaca.

## Verifikasi

- Skrip kontras dijalankan; setiap pasangan teks/body ≥ 4.5:1, aksen besar ≥ 3:1.
- Ulangi dengan satu pasangan sengaja salah (mis. `#8B5CF6` di putih) → skrip harus melaporkan angka < 4.5.
- Uji keyboard-only: Tab melewati semua kontrol, fokus terlihat, urutan logis.
- Zoom 200% dan lebar 320px: tidak ada teks terpotong atau tombol meluap.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://www.w3.org/WAI/WCAG22/quickref/ — ambang kontras 1.4.3/1.4.11 dan fokus 2.4.7.
- https://www.designtokens.org/tr/drafts/format/ — format token semantik (W3C DTCG).
- https://webaim.org/resources/contrastchecker/ — kalkulator kontras pembanding.
- https://www.nngroup.com/articles/visual-hierarchy-ux-definition/ — hierarki visual lewat ukuran, warna, posisi.
