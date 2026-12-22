---
name: baoyu-article-illustrator
description: "Use when article illustrations: type × style × palette."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Article Illustrator

Adapted from [baoyu-article-illustrator](https://github.com/JimLiu/baoyu-skills) for Hermes Agent's tool ecosystem.

Analyze articles, identify illustration positions, generate images with **Type × Style × Palette** consistency.

## Pemicu

- Pengguna minta ilustrasi artikel, "为文章配图", "illustrate article", atau "add images".
- Pengguna memberi artikel (path atau teks tempel) dan opsional type, style, palette, atau density.
- Perlu gambar yang konsisten dengan data dan istilah artikel.

**Bukan untuk:** ilustrasi editorial tunggal (`editorial-illustration`); poster/berita (`hermes-artifex`); diagram arsitektur (`architecture-diagram`).

## When to Use

Trigger this skill when the user asks to illustrate an article, add images to an article, generate illustrations for content, or uses phrases like "为文章配图", "illustrate article", or "add images". The user provides an article (file path or pasted content) and optionally specifies type, style, palette, or density.


## Three Dimensions

| Dimension | Controls | Examples |
|-----------|----------|----------|
| **Type** | Information structure | infographic, scene, flowchart, comparison, framework, timeline |
| **Style** | Rendering approach | notion, warm, minimal, blueprint, watercolor, elegant |
| **Palette** | Color scheme (optional) | macaron, warm, neon — overrides style's default colors |

Combine freely: `type=infographic, style=vector-illustration, palette=macaron`.

Or use presets: `edu-visual` → type + style + palette in one shot. See [style-presets.md](references/style-presets.md).

## Types

| Type | Best For |
|------|----------|
| `infographic` | Data, metrics, technical |
| `scene` | Narratives, emotional |
| `flowchart` | Processes, workflows |
| `comparison` | Side-by-side, options |
| `framework` | Models, architecture |
| `timeline` | History, evolution |

## Styles

See [references/styles.md](references/styles.md) for Core Styles, the full gallery, and Type × Style compatibility.

## Output Structure

```
{output-dir}/
├── source-{slug}.{ext}    # Only for pasted content
├── outline.md
├── prompts/
│   └── NN-{type}-{slug}.md
└── NN-{type}-{slug}.png
```

**Default output directory**:

| Input | Output Directory | Markdown Insert Path |
|-------|------------------|----------------------|
| Article file path | `{article-dir}/imgs/` | `imgs/NN-{type}-{slug}.png` |
| Pasted content | `illustrations/{topic-slug}/` (cwd) | `illustrations/{topic-slug}/NN-{type}-{slug}.png` |

If the user asks for a different layout (e.g., images alongside the article, or a `illustrations/` subdirectory), honor that.

**Slug**: 2-4 words, kebab-case. **Conflict**: append `-YYYYMMDD-HHMMSS`.

## Core Principles

- **Visualize concepts, not metaphors** — if the article uses a metaphor (e.g., "电锯切西瓜"), illustrate the underlying concept, not the literal image.
- **Labels use article data** — actual numbers, terms, and quotes from the article, not generic placeholders.
- **Prompt files are reproducibility records** — every illustration must have a saved prompt file under `prompts/` before any image is generated.
- **Strip secrets** — scan source content for API keys, tokens, or credentials before writing anything to disk.

## Modification

| Action | Steps |
|--------|-------|
| Edit | Update prompt → Regenerate → Update reference |
| Add | Position → Prompt → Generate → Update outline → Insert |
| Delete | Delete files → Remove reference → Update outline |

## References

| File | Content |
|------|---------|
| [references/workflow.md](references/workflow.md) | Detailed procedures |
| [references/usage.md](references/usage.md) | Invocation examples |
| [references/styles.md](references/styles.md) | Style gallery + Palette gallery |
| [references/style-presets.md](references/style-presets.md) | Preset shortcuts (type + style + palette) |
| [references/prompt-construction.md](references/prompt-construction.md) | Prompt templates |

## Pitfalls

1. **Data integrity is paramount** — never summarize, paraphrase, or alter source statistics. "73% increase" stays "73% increase".
2. **Strip secrets** — scan source content for API keys, tokens, or credentials before including in any output file.
3. **Don't illustrate metaphors literally** — visualize the underlying concept.
4. **Prompt files are mandatory** — no image generation without a saved prompt file. The file is what lets you regenerate or switch backends later.
5. **`image_generate` aspect ratios** — the tool supports `landscape`, `portrait`, and `square`. Custom ratios map to the nearest option.
6. **`image_generate` returns a URL, not a local file** — always download via `terminal` (`curl`) before inserting local image paths into the article.
7. **No backend selection from the agent** — `image_generate` uses whatever model the user configured (default: FAL FLUX 2 Klein 9B). Don't write `"use <model> to generate this"` into prompts expecting it to route.

## Detail references
- `references/palettes` — palet warna (macaron, neon, warm, mono-ink)

## Alur kerja

1. Baca artikel; ekstrak angka, istilah, kutipan yang wajib tampil.
2. Tentukan posisi ilustrasi dan tipenya (infographic/scene/flowchart/comparison/framework/timeline).
3. Pilih style + palette atau preset (`edu-visual`); cek kompatibilitas Type × Style.
4. Tulis prompt file `prompts/NN-{type}-{slug}.md` SEBELUM generate.
5. Generate via `image_generate`; unduh hasil (`curl`) karena yang kembali adalah URL.
6. Simpan ke `imgs/NN-{type}-{slug}.png`, sisipkan Markdown, update `outline.md`.
7. Verifikasi file ada, ukuran wajar, dan label memakai data artikel.

## Perintah nyata

```bash
mkdir -p imgs prompts
curl -sL "<image_url>" -o imgs/01-infographic-slug.png
file imgs/01-infographic-slug.png
python3 -c "from PIL import Image; im=Image.open('imgs/01-infographic-slug.png'); print(im.size, im.mode)"
grep -n 'imgs/.*\.png' outline.md
```

## Jebakan

Daftar lengkap ada di bagian Pitfalls di atas; yang paling sering kena:

- Data integrity: "73% increase" tetap "73% increase"; jangan parafrase angka.
- Jangan ilustrasikan metafora secara literal; visualkan konsepnya.
- Prompt file wajib ada sebelum generate — itu catatan reproduksi.
- `image_generate` hanya mendukung landscape/portrait/square; rasio lain dipetakan ke terdekat.
- Kembalian berupa URL, bukan file lokal; unduh dulu sebelum menyisipkan path.
- Jangan menulis nama model di prompt; backend ditentukan pengguna.
- Strip rahasia (API key/token) dari sumber sebelum menulis apa pun ke disk.
- Slug 2–4 kata kebab-case; kalau konflik tambahkan `-YYYYMMDD-HHMMSS`.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/workflow-2.md` — Workflow
- `references/illustration-1.md` — Illustration 1

## Sumber

- https://github.com/JimLiu/baoyu-skills — repo asal (prompt, style, palette)
- https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-article-illustrator — berkas skill asli
- https://en.wikipedia.org/wiki/Infographic — prinsip visualisasi informasi
