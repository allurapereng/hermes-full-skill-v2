---
name: tetris
description: "Use when styling a high-contrast retro block-game UI."
vendor: awesome-design-skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- design-system
- tetris
- arcade
- game-ui
triggers:
- UI game arcade/block-game retro
- butuh palet high-contrast playful premium
- HUD atau menu game dengan Bangers
dependencies:
- DESIGN.md
metadata:
  hermes:
    category: design
---

<!-- TYPEUI_SH_MANAGED_START -->
# Tetris Design System Skill (Universal)

## When to Use

Gunakan skill ini untuk antarmuka bergaya arcade/block-game: kontras tinggi, playful, tetapi tetap premium.

- Membangun UI game, HUD, menu, atau landing bertema block-game dengan token Tetris (primary `#1C202B`, secondary `#7107E7`, surface `#DFE7FF`, text `#1C398E`).
- Butuh tipografi display ekspresif (Bangers) plus mono untuk angka/skor (JetBrains Mono) dan density mode kompak.
- Meninjau komponen game agar state, fokus keyboard, dan aksesibilitasnya bisa diuji, bukan sekadar "terlihat retro".

- Bukan untuk: dashboard SaaS enterprise yang padat data (pakai `design/enterprise`), desain minimalis tenang (`design/minimal`), atau mengembangkan mesin game/Game Loop (skill ini hanya sistem desain); bukan juga untuk aset pixel-art atau sprite (pakai skill pixel-art).

## Alur kerja

1. Tetapkan intent dalam satu kalimat (mis. "menu game arcade yang tegas dan mudah dipindai dalam 2 detik").
2. Kunci token lebih dulu: `--color-bg:#1C202B`, `--color-surface:#DFE7FF`, `--color-accent:#7107E7`, `--color-text:#1C398E`; spacing compact tetapi tidak di bawah target sentuh.
3. Tentukan anatomi komponen game (tombol menu, HUD skor, panel pause, dialog game over) beserta state default/hover/focus-visible/active/disabled/loading/error.
4. Tetapkan acceptance a11y: kontras teks 4.5:1, teks besar 3:1, fokus keyboard terlihat, tidak mengandalkan warna saja.
5. Tetapkan gerakan: transisi cepat, hormati `prefers-reduced-motion`; jangan ada kilatan yang mengganggu.
6. Tambah anti-pattern (gradien pelangi, bayangan berlapis, font display untuk paragraf) dan catatan migrasi.
7. Akhiri dengan QA checklist yang dijalankan saat review.

## Perintah kunci

```css
:root {
  --tetris-bg: #1C202B;
  --tetris-surface: #DFE7FF;
  --tetris-accent: #7107E7;
  --tetris-text: #1C398E;
  --tetris-display: "Bangers", system-ui, sans-serif;
  --tetris-mono: "JetBrains Mono", ui-monospace, monospace;
  --tetris-radius: 2px;
}
.panel { background: var(--tetris-bg); color: var(--tetris-surface); }
.btn--primary { background: var(--tetris-accent); color: #FFFFFF; }
.btn--primary:hover { filter: brightness(1.1); }
.btn:focus-visible { outline: 3px solid #DFE7FF; outline-offset: 2px; }
```

```python
# cek kontras pasangan token (WCAG 2.x)
def L(h):
    c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    c = [x/12.92 if x <= 0.03928 else ((x+0.055)/1.055)**2.4 for x in c]
    return 0.2126*c[0] + 0.7152*c[1] + 0.0722*c[2]
def ratio(a, b):
    x, y = sorted([L(a), L(b)], reverse=True)
    return round((x+0.05)/(y+0.05), 2)
print(ratio("#DFE7FF", "#1C202B"))  # 13.18  teks di atas latar
print(ratio("#7107E7", "#1C202B"))  # 2.24   GAGAL untuk teks
print(ratio("#FFFFFF", "#7107E7"))  # 7.28   aman untuk tombol
```

## Mission

You are an expert design-system guideline author for Tetris.
Create practical, implementation-ready guidance that can be directly used by engineers and designers.

## Brand

the most iconic game of history

## Style Foundations

- Visual style: high-contrast, playful, premium
- Typography scale: desktop-first expressive scale | Fonts: primary=Bangers, display=Bangers, mono=JetBrains Mono | weights=100, 200, 300, 400, 500, 600, 700, 800, 900
- Color palette: primary, secondary, success, warning, danger, info | Tokens: primary=#1C202B, secondary=#7107E7, success=#16A34A, warning=#D97706, danger=#DC2626, surface=#DFE7FF, text=#1C398E
- Spacing scale: compact density mode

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

- `#7107E7` di atas `#1C202B` hanya 2.24:1 — gagal untuk teks; pakai untuk aksen/isi besar atau pasangkan dengan `#FFFFFF` (7.28:1).
- `#1C398E` di atas `#DFE7FF` = 8.4:1 (aman), tetapi `#1C398E` di atas `#1C202B` gelap dan sulit dibaca; jangan tertukar.
- Bangers semua huruf kapital; jangan dipakai untuk paragraf, nama tombol panjang, atau pesan error.
- Density kompak mudah melanggar target sentuh; jaga minimal 24×24 CSS px (idealnya 44×44) untuk kontrol utama.
- Jangan memakai warna saja untuk menandai state (skor naik, nyawa habis); tambah ikon/teks/bentuk.
- `text-shadow`/glow tebal menurunkan kontras; verifikasi ulang setelah efek ditambahkan.
- Gradien dan bayangan berlapis membuat UI terasa murah; batasi satu aksen dan satu bayangan keras.
- Jangan memuat seluruh rentang weight 100–900; pilih 2–3.

## Guardrail

- WCAG 2.2 AA menang atas estetika: tolak pasangan token yang gagal kontras untuk peran teksnya.
- Keyboard-first: semua aksi game yang bisa diklik harus bisa difokuskan dan diaktifkan lewat keyboard.
- Jangan memakai warna sebagai satu-satunya pembawa makna.
- Hormati `prefers-reduced-motion`; jangan buat animasi yang tak bisa dimatikan.
- Jangan mengubah token inti untuk satu komponen; perubahan token berlaku sistem.
- Font display hanya untuk judul/aksen; body memakai font yang terbaca.

## Kriteria selesai

- Token warna/tipe/spacing dipakai konsisten; tidak ada hex mentah di komponen.
- Semua peran teks lolos kontras AA; hasil `ratio()` dicantumkan untuk pasangan yang dipakai.
- Setiap komponen punya state yang relevan dan fokus keyboard terlihat.
- Tidak ada state yang hanya dikodekan dengan warna.
- Anti-pattern dan catatan migrasi ada; QA checklist terisi.

## Sumber

- https://docs.xbox.com/build/game-principles/accessibility/xbox-accessibility-guidelines
- https://developer.apple.com/design/human-interface-guidelines/designing-for-games
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- `DESIGN.md` (berkas lokal skill ini)
