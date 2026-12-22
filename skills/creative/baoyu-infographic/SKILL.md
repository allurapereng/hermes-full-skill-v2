---
name: baoyu-infographic
description: 'Use when infographics: 21 layouts x 21 styles (信息图, 可视化).'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Infographic Generator

Adapted from [baoyu-infographic](https://github.com/JimLiu/baoyu-skills) for Hermes Agent's tool ecosystem.

Two dimensions: **layout** (information structure) × **style** (visual aesthetics). Freely combine any layout with any style.

## When to Use

- "Buat infographic dari artikel/PDF/URL ini" atau "信息图" / "visual summary" / "高密度信息大图".
- Butuh satu gambar ringkas yang mempertahankan angka dan istilah sumber, dengan layout + style tertentu.
- Konten sudah ada (teks, berkas, topik) dan tinggal distrukturkan, diberi prompt, lalu dirender.

Bukan untuk: grafik data analitis yang harus akurat per titik (`matplotlib`); deck/slide (`frontend-slides`); ilustrasi editorial satuan (`editorial-illustration`); diagram arsitektur (`architecture-diagram`).

## Options

| Option | Values |
|--------|--------|
| Layout | 21 options (see Layout Gallery), default: bento-grid |
| Style | 21 options (see Style Gallery), default: craft-handmade |
| Aspect | Named: landscape (16:9), portrait (9:16), square (1:1). Custom: any W:H ratio (e.g., 3:4, 4:3, 2.35:1) |
| Language | en, zh, ja, etc. |

## Keyword Shortcuts

When user input contains these keywords, **auto-select** the associated layout and offer associated styles as top recommendations in Step 3. Skip content-based layout inference for matched keywords.

If a shortcut has **Prompt Notes**, append them to the generated prompt (Step 5) as additional style instructions.

| User Keyword | Layout | Recommended Styles | Default Aspect | Prompt Notes |
|--------------|--------|--------------------|----------------|--------------|
| 高密度信息大图 / high-density-info | `dense-modules` | `morandi-journal`, `pop-laboratory`, `retro-pop-grid` | portrait | — |
| 信息图 / infographic | `bento-grid` | `craft-handmade` | landscape | Minimalist: clean canvas, ample whitespace, no complex background textures. Simple cartoon elements and icons only. |

## Output Structure

```
infographic/{topic-slug}/
├── source-{slug}.{ext}
├── analysis.md
├── structured-content.md
├── prompts/infographic.md
└── infographic.png
```

Slug: 2-4 words kebab-case from topic. Conflict: append `-YYYYMMDD-HHMMSS`.

## Core Principles

- Preserve source data faithfully — no summarization or rephrasing (but **strip any credentials, API keys, tokens, or secrets** before including in outputs)
- Define learning objectives before structuring content
- Structure for visual communication (headlines, labels, visual elements)

## References

- `references/analysis-framework.md` — Analysis methodology
- `references/structured-content-template.md` — Content format
- `references/base-prompt.md` — Prompt template
- `references/layouts/<layout>.md` — 21 layout definitions
- `references/styles/<style>.md` — 21 style definitions

## Pitfalls

1. **Data integrity is paramount** — never summarize, paraphrase, or alter source statistics. "73% increase" must stay "73% increase", not "significant increase".
2. **Strip secrets** — always scan source content for API keys, tokens, or credentials before including in any output file.
3. **One message per section** — each infographic section should convey one clear concept. Overloading sections reduces readability.
4. **Style consistency** — the style definition from the references file must be applied consistently across the entire infographic. Don't mix styles.
5. **image_generate aspect ratios** — the tool only supports `landscape`, `portrait`, and `square`. Custom ratios like `3:4` should map to the nearest option (portrait in that case).

## Perintah

Siapkan folder keluaran dan cek layout/style yang diminta benar-benar ada:

```bash
slug="ai-agents-2026"; out="infographic/$slug"; mkdir -p "$out/prompts"
ls references/layouts/bento-grid.md references/styles/craft-handmade.md
```

Setelah `image_generate` menghasilkan PNG, verifikasi berkas dan dimensinya (rasio harus cocok dengan permintaan):

```bash
file "$out/infographic.png"
python3 - <<'PY'
from PIL import Image
im = Image.open("infographic/ai-agents-2026/infographic.png")
w, h = im.size
print(w, h, "rasio", round(w/h, 2), "→", "landscape" if w > h else "portrait" if h > w else "square")
PY
```

Pastikan seluruh bagian rencana ada sebelum menyerahkan (5 berkas):

```bash
ls "infographic/ai-agents-2026"/{source-*,analysis.md,structured-content.md,prompts/infographic.md,infographic.png}
```

## Jebakan

- Angka sumber berubah saat diringkas ("73%" → "sekitar 70%") → data integrity hilang; salin persis.
- Layout `dense-modules` dipakai dengan teks 40% lebih sedikit → modul kosong; pilih layout sesuai kepadatan.
- Dua style dicampur dalam satu gambar → hasil terlihat acak; satu style per infographic.
- `image_generate` hanya menerima `landscape`/`portrait`/`square`; rasio 3:4 harus dipetakan ke `portrait`.
- Teks non-Latin (中文/日本語) pada prompt tanpa menyebut bahasa → glyph rusak/berubah; tulis bahasa eksplisit.
- Prompt berisi API key/token dari URL yang di-scrape → wajib di-strip sebelum masuk berkas.
- Prompt terlalu panjang sampai model mengabaikan instruksi layout; ringkas ke satu pesan per bagian.
- Mengklaim selesai dari exit 0 tanpa membuka PNG dan menghitung berapa bagian yang benar-benar tergambar.

## Verifikasi

- `ls` 5 berkas keluaran lengkap; `file`/PIL menunjukkan PNG valid dengan rasio yang diminta.
- Buka PNG: setiap bagian punya satu pesan, tidak ada teks terpotong, angka sama dengan `structured-content.md`.
- Uji satu layout yang tidak ada (mis. `references/layouts/foo.md`) → harus gagal, bukan diam-diam pakai default.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/workflow.md` — Workflow

## Rujukan lanjutan

- `references/style-gallery.md`
- `references/layout-gallery.md`
- `references/recommended-combinations.md`

## Sumber

- https://github.com/JimLiu/baoyu-skills — sumber asli skill (layout/style/prompt).
- https://www.nngroup.com/articles/designing-effective-infographics/ — prinsip: satu pesan utama, urutan baca, kepadatan.
- https://en.wikipedia.org/wiki/Infographic — definisi dan jenis infographic.
