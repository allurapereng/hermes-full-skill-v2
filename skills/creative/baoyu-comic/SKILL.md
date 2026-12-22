---
name: baoyu-comic
description: Use when making knowledge comics from an article.
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Knowledge Comic Creator

Adapted from [baoyu-comic](https://github.com/JimLiu/baoyu-skills) for Hermes Agent's tool ecosystem.

Create original knowledge comics with flexible art style × tone combinations.

## When to Use

- User asks for a **knowledge/educational comic**, biography comic, or tutorial comic, or uses terms like "知识漫画", "教育漫画", or "Logicomix-style".
- User supplies content (text, file path, URL, or topic) and optionally chooses art style, tone, layout, aspect ratio, or language — multi-page or single-page.
- You need the full pipeline: source capture → analysis → storyboard → characters → per-page prompts → generated PNGs → review sheet.
- Bukan untuk: satu ilustrasi editorial lepas (itu `editorial-illustration` / `baoyu-article-illustrator`), infografis data (itu `baoyu-infographic`), atau slideshow HTML (itu `frontend-slides`). Skrip ini memakai `image_generate` yang prompt-only — tidak menerima gambar referensi sebagai input visual.

Trigger this skill when the user provides content and optionally specifies art style, tone, layout, aspect ratio, or language.

## Alur Kerja

1. **Simpan sumber** ke `comic/{slug}/source-{slug}.md` (slug 2–4 kata kebab-case; tambah timestamp bila bentrok).
2. **Analisis** isi → `analysis.md` (kerangka, tokoh, momen visual) memakai `references/analysis-framework.md`.
3. **Konfirmasi opsi** ke user (gaya, tone, layout, rasio, bahasa) — Step 2 confirmation **wajib**, jangan lewati.
4. **Storyboard** → `storyboard.md` (`references/storyboard-template.md`); tiap panel punya tujuan naratif, bukan sekadar kata.
5. **Karakter** → `characters/characters.md` (deskripsi teks yang akan disisipkan ke tiap prompt). Opsional: buat sheet PNG untuk review manusia.
6. **Prompt per halaman** → `prompts/NN-{cover|page}-[slug].md`; bila ada referensi, catat traits di frontmatter prompt.
7. **Generate** tiap halaman dengan `image_generate` (rasio sesuai opsi), unduh URL ke PNG lokal dengan **path absolut**.
8. **Review** contact sheet / halaman; perbaiki dengan mengubah **prompt dulu** baru generate ulang.

## Reference Images

Hermes' `image_generate` tool is **prompt-only** — it accepts a text prompt and an aspect ratio, and returns an image URL. It does **NOT** accept reference images. When the user supplies a reference image, use it to **extract traits in text** that get embedded in every page prompt:

**Intake**: Accept file paths when the user provides them (or pastes images in conversation).
- File path(s) → copy to `refs/NN-ref-{slug}.{ext}` alongside the comic output for provenance
- Pasted image with no path → ask the user for the path via `clarify`, or extract style traits verbally as a text fallback
- No reference → skip this section

**Usage modes** (per reference):

| Usage | Effect |
|-------|--------|
| `style` | Extract style traits (line treatment, texture, mood) and append to every page's prompt body |
| `palette` | Extract hex colors and append to every page's prompt body |
| `scene` | Extract scene composition or subject notes and append to the relevant page(s) |

**Record in each page's prompt frontmatter** when refs exist:

```yaml
references:
  - ref_id: 01
    filename: 01-ref-scene.png
    usage: style
    traits: "muted earth tones, soft-edged ink wash, low-contrast backgrounds"
```

Character consistency is driven by **text descriptions** in `characters/characters.md` (written in Step 3) that get embedded inline in every page prompt (Step 5). The optional PNG character sheet generated in Step 7.1 is a human-facing review artifact, not an input to `image_generate`.

## File Structure

Output directory: `comic/{topic-slug}/`
- Slug: 2-4 words kebab-case from topic (e.g., `alan-turing-bio`)
- Conflict: append timestamp (e.g., `turing-story-20260118-143052`)

**Contents**:
| File | Description |
|------|-------------|
| `source-{slug}.md` | Saved source content (kebab-case slug matches the output directory) |
| `analysis.md` | Content analysis |
| `storyboard.md` | Storyboard with panel breakdown |
| `characters/characters.md` | Character definitions |
| `characters/characters.png` | Character reference sheet (downloaded from `image_generate`) |
| `prompts/NN-{cover\|page}-[slug].md` | Generation prompts |
| `NN-{cover\|page}-[slug].png` | Generated images (downloaded from `image_generate`) |
| `refs/NN-ref-{slug}.{ext}` | User-supplied reference images (optional, for provenance) |

## Perintah Nyata

```bash
# 0. Siapkan folder + sumber (slug 2-4 kata kebab-case, cek bentrok dulu)
slug=alan-turing-bio
[ -d "comic/$slug" ] && slug="${slug}-$(date +%Y%m%d-%H%M%S)"
mkdir -p "comic/$slug"/{characters,prompts,refs}
printf '%s\n' "$PWD/comic/$slug"          # path absolut untuk semua unduhan

# 1. Simpan sumber & cek tidak ada rahasia sebelum ditulis
cp source.md "comic/$slug/source-$slug.md"
grep -n -E '(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})' \
  "comic/$slug/source-$slug.md" || echo "no secrets found"

# 2. Hitung cakupan: jumlah halaman & prompt yang sudah ada
ls "comic/$slug"/prompts/*.md 2>/dev/null | wc -l
grep -c '^## ' "comic/$slug/storyboard.md"

# 3. Unduh hasil image_generate ke path ABSOLUT (jangan andalkan CWD)
curl -sS -L -o "/root/comic/$slug/01-cover-alan-turing.png" "$IMAGE_URL"
file "/root/comic/$slug/01-cover-alan-turing.png"

# 4. Audit keluaran: semua halaman ada, ukuran wajar, tidak ada URL tersisa
ls -l "comic/$slug"/*.png | wc -l
python3 - <<'PY'
import glob, os
for p in sorted(glob.glob("comic/*/*.png")):
    print(os.path.getsize(p), p)
PY

# 5. Setelah edit halaman: prompt berubah dulu, baru gambar
git diff --stat -- "comic/$slug/prompts" 2>/dev/null || true
```

## Language Handling

**Detection Priority**:
1. User-specified language (explicit option)
2. User's conversation language
3. Source content language

**Rule**: Use user's input language for ALL interactions:
- Storyboard outlines and scene descriptions
- Image generation prompts
- User selection options and confirmations
- Progress updates, questions, errors, summaries

Technical terms remain in English.

## References

**Core Templates**:
- [analysis-framework.md](references/analysis-framework.md) - Deep content analysis
- [character-template.md](references/character-template.md) - Character definition format
- [storyboard-template.md](references/storyboard-template.md) - Storyboard structure
- [ohmsha-guide.md](references/ohmsha-guide.md) - Ohmsha manga specifics

**Style Definitions**:
- `references/art-styles/` - Art styles (ligne-claire, manga, realistic, ink-brush, chalk, minimalist)
- `references/tones/` - Tones (neutral, warm, dramatic, romantic, energetic, vintage, action)
- `references/presets/` - Presets with special rules (ohmsha, wuxia, shoujo, concept-story, four-panel)
- `references/layouts/` - Layouts (standard, cinematic, dense, splash, mixed, webtoon, four-panel)

**Workflow**:
- [workflow.md](references/workflow.md) - Full workflow details
- [auto-selection.md](references/auto-selection.md) - Content signal analysis
- [partial-workflows.md](references/partial-workflows.md) - Partial workflow options

## Page Modification

| Action | Steps |
|--------|-------|
| **Edit** | **Update prompt file FIRST** → regenerate image → download new PNG |
| **Add** | Create prompt at position → generate with character descriptions embedded → renumber subsequent → update storyboard |
| **Delete** | Remove files → renumber subsequent → update storyboard |

**IMPORTANT**: When updating pages, ALWAYS update the prompt file (`prompts/NN-{cover|page}-[slug].md`) FIRST before regenerating. This ensures changes are documented and reproducible.

## Jebakan

- Image generation: 10-30 seconds per page; auto-retry once on failure
- **Always download** the URL returned by `image_generate` to a local PNG — downstream tooling (and the user's review) expects files in the output directory, not ephemeral URLs
- **Use absolute paths for `curl -o`** — never rely on persistent-shell CWD across batches. Silent footgun: files land in the wrong directory and subsequent listing on the intended path shows nothing. See Step 7 "Download step".
- Use stylized alternatives for sensitive public figures
- **Step 2 confirmation required** - do not skip; gaya/tone/rasio yang salah membuat semua halaman harus diulang
- **Steps 4/6 conditional** - only if user requested in Step 2
- **Step 7.1 character sheet** - recommended for multi-page comics, optional for simple presets. The PNG is a review/regeneration aid; page prompts (written in Step 5) use the text descriptions in `characters/characters.md`, not the PNG. `image_generate` does not accept images as visual input
- **Strip secrets** — scan source content for API keys, tokens, or credentials before writing any output file
- **Nama berkas tidak konsisten** antar halaman (cover vs page, nomor tidak urut) → tooling review gagal; ikuti pola `NN-{cover|page}-[slug].png`.
- **Menambah/menghapus halaman tanpa menomori ulang** → storyboard, prompt, dan PNG tidak cocok.

## Detail references
- `references/workflow-2.md` — Workflow
- `references/options.md` — Options
- `references/base-prompt.md` — berkas pendukung skill ini

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://github.com/JimLiu/baoyu-skills — repo asal skill ini + skill saudara (infografis, ilustrasi artikel).
- https://github.com/JimLiu/baoyu-skills/tree/main/skills/baoyu-comic — templat analisis, storyboard, karakter, style/tone/layout.
- https://en.wikipedia.org/wiki/Logicomix — contoh "Logicomix-style" (komik pengetahuan naratif) yang dirujuk.
- https://platform.openai.com/docs/guides/images — perilaku model gambar (prompt + ukuran/rasio, tanpa input gambar di alur ini).
