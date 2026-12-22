---
name: obsidian-markdown
description: "Use when writing Obsidian Flavored Markdown notes."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [obsidian, markdown, wikilinks, callouts, frontmatter, vault]
triggers: ["write a note for my Obsidian vault", "fix wikilinks and backlinks", "add properties or callouts to a note", "embed a PDF or image with ![[...]]", "convert markdown to Obsidian syntax"]
metadata:
  hermes:
    category: software-development
---

# Obsidian markdown

Obsidian Flavored Markdown = CommonMark + wikilinks, embeds, callouts, tags, block IDs, dan
properties (YAML frontmatter). Tulis note yang benar di vault, bukan sekadar Markdown yang tampil
di preview lain.

## When to use

- Menulis atau menyunting note yang ditujukan untuk vault Obsidian.
- Task melibatkan wikilink, embed, callout, frontmatter properties, tag, atau block reference.
- User ingin note merender dengan benar di reading view Obsidian (termasuk tabel, task, math).
- Bukan untuk: Markdown umum di GitHub/README (pakai Markdown biasa), publikasi web statis, atau
  mengelola aplikasi Obsidian itu sendiri. Untuk membaca/menulis lewat API vault, pakai tool vault.

## Alur kerja

1. **Frontmatter** di baris pertama: `---` … `---`, isi `title`, `tags`, `aliases`, `status`.
   Semua nilai YAML valid; tanggal pakai `YYYY-MM-DD`.
2. **Struktur** dengan heading `#`/`##`; satu H1 per note.
3. **Link** internal dengan `[[Note]]`, tampilan kustom `[[Note|teks]]`, heading `[[Note#Bagian]]`,
   block `[[Note#^block-id]]`. URL eksternal pakai Markdown biasa.
4. **Embed** dengan `![[file]]`: note, gambar, PDF, bahkan heading (`![[Note#Bagian]]`).
5. **Callout** dengan `> [!type]` + judul opsional; isi callout di baris `>` berikutnya.
6. **Tag** inline `#tag/subtag` atau di frontmatter `tags: [project, active]`.
7. **Task** `- [ ]` / `- [x]`; di reading view bisa diklik.
8. **Verifikasi**: buka di Obsidian reading view; cek link tidak merah dan frontmatter valid.

## Perintah nyata

```sh
# cari wikilink yang menunjuk note yang tidak ada (nama file tanpa .md)
rg -o '\[\[[^\]|#]+' -g '*.md' "$VAULT" | sed 's/.*\[\[//' | sort -u > /tmp/links.txt
find "$VAULT" -name '*.md' -printf '%f\n' | sed 's/\.md$//' | sort -u > /tmp/notes.txt
comm -23 /tmp/links.txt /tmp/notes.txt

# validasi frontmatter YAML semua note (butuh pyyaml)
python3 - <<'PY'
import glob, yaml, sys
bad = []
for p in glob.glob('/path/vault/**/*.md', recursive=True):
    t = open(p, encoding='utf-8').read()
    if not t.startswith('---'): continue
    fm = t.split('---', 2)[1]
    try: yaml.safe_load(fm)
    except Exception as e: bad.append((p, str(e).split('\n')[0]))
print(len(bad), 'rusak'); [print(x) for x in bad[:10]]
PY

# buka note di aplikasi (macOS)
open "obsidian://open?vault=MyVault&file=Catatan/Baru"
```

Sintaks kunci:

```
[[Note Name]]                          Link ke note
[[Note Name|Display Text]]             Teks tampilan kustom
[[Note Name#Heading]]                  Link ke heading
[[Note Name#^block-id]]                Link ke block
[[#Heading in same note]]              Link heading di note yang sama
![[Note Name#Heading]]                 Embed heading
![[gambar.png|300]]                    Embed gambar dengan lebar 300
> [!warning] Judul
> isi peringatan
```

```markdown
---
title: Rencana Proyek
tags: [project, active]
aliases: [Proyek Alpha]
status: active
---
```

```
This paragraph can be linked to. ^my-block-id
```

## Aturan kerja

- Nama file = nama note; wikilink memakai nama tanpa `.md` dan case-sensitive di Linux.
- Jangan menaruh `#` di dalam tag; satu tag satu token (`#project/alpha`).
- Properti bertipe list harus YAML list (`tags: [a, b]` atau blok `- a`), bukan string koma.
- Callout default `note`; tipe tak dikenal tetap tampil sebagai note.
- Jangan menulis blok HTML berat yang tidak dirender Obsidian; pakai sintaks native.
- Do not treat the output as a substitute for environment-specific validation, testing, or expert review.

## Jebakan

- Frontmatter dengan `:` di nilai tanpa kutip → YAML rusak, properti hilang.
- `[[Note.md]]` tidak resolve di banyak vault; tulis `[[Note]]`.
- Embed PDF butuh `![[file.pdf]]`, bukan link Markdown biasa.
- Block ID harus unik per note; menduplikasi `^id` membuat link ambigu.
- Rename lewat filesystem memutus link; lebih aman rename di Obsidian (auto-update).
- Tabel dan callout di dalam list perlu indentasi yang benar.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah (link ke note yang tidak ada harus terdeteksi).
- Buka reading view: callout, embed, dan properties tampil; tidak ada link merah.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/CALLOUTS.md
- references/EMBEDS.md
- references/PROPERTIES.md
- references/asli.md

## Sumber

- [Obsidian — Obsidian Flavored Markdown](https://help.obsidian.md/obsidian-flavored-markdown)
- [Obsidian — Internal links](https://help.obsidian.md/links)
- [Obsidian — Callouts](https://help.obsidian.md/callouts)
- [Obsidian — Properties](https://help.obsidian.md/properties)
