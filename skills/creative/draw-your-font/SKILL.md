---
name: draw-your-font
description: 'Use when a handwriting photo must become a real TTF font.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [font, handwriting, ttf, woff2, vision]
triggers:
  - "foto tulisan tangan jadi font TTF yang bisa diinstal"
  - "butuh template lembar tulis untuk dipotret user"
  - "refine font hasil build: smooth, weight, label huruf"
dependencies:
  - Node.js >= 18 dan npx (paket draw-your-font@0.1.0)
  - vision_analyze untuk membaca contact sheet & preview
metadata:
  hermes:
    category: creative
---

# draw-your-font

## When to Use

- User membagikan foto tulisan tangan (satu atau beberapa halaman) dan ingin font TTF/WOFF yang bisa diinstal.
- User belum punya foto dan mau lembar template (`minimal`/`spanish`) untuk ditulis lalu dipotret.
- User meminta iterasi font hasil build sesi ini: lebih halus, lebih tebal, label salah, atau format web.
- Butuh penilaian legibility pasangan huruf yang mirip (rn/m, cl/d, I/l/1, O/0).

- Bukan untuk: OCR tulisan tangan menjadi teks (pakai `ocr-and-documents`), membuat logo atau vektor manual (pakai `illustration-arsenal`), atau mengedit path SVG/koordinat glyph sendiri (CLI yang mengurus seluruh geometri).

## Alur kerja

1. Cek runtime: `node --version` (>= 18), lalu `npx -y draw-your-font@0.1.0 --help`.
2. Pilih jalur: template (kualitas terbaik) atau langsung dari foto.
3. Template: `npx -y draw-your-font@0.1.0 template -o template.pdf --charset minimal`
4. Segment: `npx -y draw-your-font@0.1.0 segment photo1.jpg photo2.jpg -d work`
5. Lihat `work/contact-1.png` dengan `vision_analyze`; tulis `work/labels.json` (blob id -> karakter, sampah `""`).
6. Build: `npx -y draw-your-font@0.1.0 build -d work --labels work/labels.json --name "Dan's Hand"`
7. Periksa `work/preview.png` dan `work/glyphs.png`; refine dengan `--smooth 1.5` (maks 2), `--weight 1` / `--weight=-1`, atau perbaiki labels lalu build ulang.
8. Serahkan path TTF yang dicetak build; tawarkan `--formats ttf,woff,woff2,css` dan laporan legibility bila perlu.

## Setup in Hermes (once per session)

The CLI is the pinned npm package `draw-your-font@0.1.0` — run it via npx (Node ≥ 18 required, no global install needed):

```bash
npx -y draw-your-font@0.1.0 --help
```

Wherever the examples below show `$DYF`, use `npx -y draw-your-font@0.1.0`. Shell variables do not persist between tool calls, so paste the full command each time. Everything runs locally; the user's handwriting never leaves the machine.

Photos arrive in Hermes either as a file path in the message or via the gateway image cache — use the actual file path with the CLI. When a photo lands in the conversation with no path, ask the user for the file (the CLI needs a real file, not your memory of the image).

Do the visual steps (contact sheets, previews, glyph sheets) by loading the PNGs with `vision_analyze`.

## Decide the flow

- **User has no photo yet** → offer the template: print, write, photograph.
- **User shares photo(s) of handwriting** → main flow below.
- **User pasted an image but there is no file path** → you can see it, but the
  CLI needs a file. Ask them to drag the image file into the terminal (that
  inserts its path) or give the path directly. Do not proceed from memory.
- **User wants changes to a font built this session** → Refine section.

## Template flow (best quality)

```bash
$DYF template -o template.pdf --charset minimal   # or: spanish
```

Tell the user: print it, write one character per box with a dark pen
(0.5 mm+), keep the letter sitting on the solid line, then photograph each
page from above in good light and share the file paths. The grid prints in
light grey and vanishes during processing - only their ink survives.

## Main flow: photo(s) → font

- `references/main-flow-photo-s-font.md`
## Refine (conversational iteration)

| User says | Do |
|---|---|
| "smoother / rounder" | `build … --smooth 1.5` (max 2) |
| "thicker / bolder" | `build … --weight 1` (max 2) |
| "thinner / lighter" | `build … --weight=-1` (negative needs the `=` form) |
| "the g looks bad" | show them `work/crops/<id>.png` for that letter; offer re-shoot or smooth |
| "wrong letter" / swap | edit labels.json, rebuild |
| "give me woff2 / web" | `build … --formats ttf,woff,woff2,css` |
| custom preview text | `$DYF preview -d work --text "…"` (after a build) |

All refine commands rebuild from the stored crops - no re-photographing
needed unless the ink itself is the problem.

## Legibility report (offer after delivering)

```bash
$DYF preview -d work --text "minimum mill rn m cl d I l 1 O 0 quick brown fox" -o work/legibility.png
```

Read it and give an honest, kind read: a score out of 10 for body-text use,
the 2–3 letter pairs most likely to confuse (rn→m, cl→d, I/l/1, O/0), and one
or two concrete fixes (rewrite those letters larger, more spacing). 
display use (headings, notes) is more forgiving than paragraphs. Never gate
delivery on this - it's advice, not a blocker.

## Troubleshooting

Segmentation found far too many / too few blobs, grey guide lines surviving,
shadow blobs, faint ballpoint strokes → see
`references/troubleshooting.md`.

## Jebakan

- `--weight -1` harus ditulis `--weight=-1`; batas `--smooth` dan `--weight` masing-masing 2.
- Segment ulang semua foto (lama + baru) -> blob id berubah; `labels.json` lama tidak berlaku.
- Huruf dengan stroke terpisah jadi dua blob: beri karakter ke blob utama, fragmen `""`.
- Dua huruf menyatu dalam satu blob: minta foto ulang atau terima gap; jangan mengarang label.
- Bayangan, garis tebal, smudge, tepi halaman jangan dilabeli; tandai `""`.
- Grid template abu-abu hilang saat diproses; hanya tinta yang tersisa.
- Karakter yang tidak ada di foto tidak akan ada di font; build mencetak daftar yang belum tercakup.
- Jangan menebak path file foto dari ingatan/vision; CLI butuh path nyata di disk.

## Verifikasi
- Jalankan `build` 2× dengan labels sama; bandingkan `sha256sum` TTF bila identik (cek stabil).
- Pastikan output nyata: `ls -l work/*.ttf && file work/*.ttf` (harus TrueType font).
- Uji labels salah (tukar dua huruf) -> preview harus berubah; bila tidak, berarti path/label tidak terpakai.
- Periksa `work/preview.png` dan `work/glyphs.png` dengan `vision_analyze` sebelum menyerahkan.

## Sumber
- https://github.com/danilo-znamerovszkij/draw-your-font
- https://registry.npmjs.org/draw-your-font
- https://fonttools.readthedocs.io/en/latest/
- https://developer.mozilla.org/en-US/docs/Web/CSS/@font-face
