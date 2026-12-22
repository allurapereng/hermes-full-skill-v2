---
name: pretext
description: 'Use when building text-layout browser demos with pretext.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Pretext Creative Demos

## Overview

[`@chenglou/pretext`](https://github.com/chenglou/pretext) is a 15KB zero-dependency TypeScript library by Cheng Lou (React core, ReasonML, Midjourney) for **DOM-free multiline text measurement and layout**. It does one thing: given `(text, font, width)`, return the line breaks, per-line widths, per-grapheme positions, and total height — all via canvas measurement, no reflow.

That sounds like plumbing. It is not. Because it is fast and geometric, it is a **creative primitive**: you can reflow paragraphs around a moving sprite at 60fps, build games whose level geometry is made of real words, drive ASCII logos through prose, shatter text into particles with exact per-grapheme starting positions, or pack shrink-wrapped multiline UI without any `getBoundingClientRect` thrash.

This skill exists so Hermes can make **cool demos** with it — the kind people post to X. See `pretext.cool` and `chenglou.me/pretext` for the community demo corpus.

## When to Use

Use when the user asks for:
- A "pretext demo" / "cool pretext thing" / "text-as-X"
- Text flowing around a moving shape (hero sections, editorial layouts, animated long-form pages)
- ASCII-art effects using **real words or prose**, not monospace rasters
- Games where the playfield / obstacles / bricks are made of text (Tetris-from-letters, Breakout-of-prose)
- Kinetic typography with per-glyph physics (shatter, scatter, flock, flow)
- Typographic generative art, especially with non-Latin scripts or mixed scripts
- Multiline "shrink-wrap" UI (smallest container width that still fits the text)
- Anything that would require knowing line breaks *before* rendering

Don't use for:
- Static SVG/HTML pages where CSS already solves layout — just use CSS
- Rich text editors, general inline formatting engines (pretext is intentionally narrow)
- Image → text (use `ascii-art` / `ascii-video` skills)
- Pure canvas generative art with no text role — use `p5js`

- Bukan untuk: tugas di luar cakupan skill ini; pakai skill domain yang lebih tepat.

## Alur kerja

1. Mulai dari `templates/hello-orb-flow.html` atau `templates/donut-orbit.html`.
2. Salin ke satu berkas `.html` mandiri; jangan tambah build tool.
3. Import `@chenglou/pretext` dari `esm.sh` dengan versi dipin (`@0.0.6`).
4. Panggil `prepare()`/`prepareWithSegments()` **sekali** di luar loop frame.
5. Gambar ulang hanya posisi memakai hasil ukur; jangan sentuh DOM untuk layout.
6. Uji lewat `python3 -m http.server`; cek konsol bebas error.
7. Ukur fps; kalau berat, reduksi partikel atau pakai `layoutNextLineRange`.

## Perintah

```bash
cd ~/.hermes/skills/creative/pretext/templates
python3 -m http.server 8765
# buka http://localhost:8765/hello-orb-flow.html

# cek import yang dipakai template
rg -n "esm.sh/@chenglou/pretext" templates/
# uji URL modul benar-benar 200
curl -sI https://esm.sh/@chenglou/pretext@0.0.6 | head -1
```

## Verification Checklist

- [ ] Demo is a single self-contained `.html` file — opens by double-click or `python -m http.server`
- [ ] `@chenglou/pretext` imported via `esm.sh` with pinned version
- [ ] Corpus is real prose, not lorem ipsum, and matches the demo's concept
- [ ] Font string passed to `prepare` matches the CSS font exactly
- [ ] `prepare()` / `prepareWithSegments()` called once, not per frame
- [ ] Dark background + considered palette — not the default white canvas
- [ ] At least one interactive response (drag / hover / scroll / click) or idle auto-motion
- [ ] Tested locally with `python -m http.server` and confirmed no console errors
- [ ] 60fps on a mid-tier laptop (or graceful degradation documented)
- [ ] One "extra mile" detail the user didn't ask for

## Jebakan

- Font string di `prepare()` beda dari CSS → lebar baris salah; samakan family/weight/size.
- Memanggil `prepare` tiap frame → alokasi dan ukur ulang; cukup sekali per (text, font, width).
- Import tanpa versi (`@chenglou/pretext` polos) → API bisa berubah; pin `@0.0.6`.
- Menyentuh `getBoundingClientRect` untuk layout → memicu reflow, membuang alasan memakai pretext.
- `references/common-pitfalls.md` memuat daftar lengkap; baca sebelum mengklaim "sudah 60fps".

## Reference: Community Demos

Clone these for inspiration / patterns (all MIT-ish, linked from [pretext.cool](https://www.pretext.cool/)):

- **Pretext Breaker** — breakout with word-bricks — `github.com/rinesh/pretext-breaker`
- **Tetris × Pretext** — `github.com/shinichimochizuki/tetris-pretext`
- **Dragon animation** — `github.com/qtakmalay/PreTextExperiments`
- **Somnai editorial engine** — `github.com/somnai-dreams/pretext-demos`
- **Bad Apple!! ASCII** — `github.com/frmlinn/bad-apple-pretext`
- **Drag-sprite reflow** — `github.com/dokobot/pretext-demo`
- **Alarmy editorial clock** — `github.com/SmisLee/alarmy-pretext-demo`

Official playground: [chenglou.me/pretext](https://chenglou.me/pretext/) — accordion, bubbles, dynamic-layout, editorial-engine, justification-comparison, masonry, markdown-chat, rich-note.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil).
- Uji satu kasus sah (template terbuka, tanpa error konsol) dan satu kasus salah
  (URL modul salah versi harus 404) — keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://github.com/chenglou/pretext
- https://chenglou.me/pretext/
- https://www.pretext.cool/
- https://esm.sh/@chenglou/pretext

## Detail references
- `references/the-two-use-cases.md` — The Two Use Cases
- `references/common-pitfalls.md` — Common Pitfalls

## Rujukan lanjutan

- `references/demo-recipe-patterns.md`
- `references/performance-notes.md`
- `references/workflow.md`
- `references/creative-standard.md`
- `references/stack.md`
