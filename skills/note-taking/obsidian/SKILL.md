---
name: obsidian
description: "Use when reading, searching or writing Obsidian notes."
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [note-taking, obsidian, markdown, vault, wikilinks, properties]
triggers: ["read my Obsidian note", "search my vault", "create an Obsidian note", "add a wikilink"]
dependencies: []
metadata:
  hermes:
    category: note-taking
---

# Obsidian Vault

Pekerjaan vault berorientasi filesystem: baca, daftar, cari, buat, tambah, dan
sunting catatan markdown, termasuk `[[wikilink]]` dan properti YAML di awal note.

## When to use

- "Read my Obsidian note" / "search my vault" / "list notes about X".
- "Create an Obsidian note" / "append this" / "add a wikilink".
- Perlu menyunting properti (tags, aliases, dates) atau frontmatter note.
- "Buka/tulis catatan di vault Obsidian saya".

**Bukan untuk:** wiki riset berjejaring dengan ingest sumber (`llm-wiki`); catatan
Zotero (`zotero-skills`); database/Notion (`notion`); PDF/Office dokumen (skill
document terkait).

## Langkah kerja

1. **Resolusi path dulu** — `OBSIDIAN_VAULT_PATH` dari `${HERMES_HOME:-~/.hermes}/.env`;
   fallback `~/Documents/Obsidian Vault`. File tool TIDAK mengekspansi variabel:
   resolve ke path absolut konkret sebelum memanggil `read_file`/`write_file`/`patch`/
   `search_files`. Jika path belum diketahui, `terminal` boleh dipakai sekali untuk
   resolve, lalu kembali ke file tool.
2. **Baca**: `read_file` dengan path absolut (beri nomor baris + pagination).
3. **Daftar**: `search_files` `target:"files"` `pattern:"*.md"` di path vault; subfolder
   → cari di path absolut subfolder.
4. **Cari isi**: `search_files` `target:"content"`, regex sebagai `pattern`,
   `file_glob:"*.md"` agar hanya markdown.
5. **Buat**: `write_file` path absolut + markdown penuh (hindari heredoc/echo).
6. **Tambah**: baca dulu → `patch` berjangkar (setelah heading / sebelum blok akhir)
   atau `write_file` bila menulis ulang lebih jelas. Append polos tanpa konteks boleh
   `terminal` bila itu opsi teraman.
7. **Edit terarah**: `patch` dengan konteks stabil.
8. **Wikilink**: `[[Note Name]]`; beri nama sesuai nama berkas note target.

## Contoh

```markdown
---
tags: [project, riset]
aliases: [Catatan Riset]
---
# Catatan Riset

Lihat [[Metode Eksperimen]] untuk detail.
```

- Properti ada di frontmatter YAML; tipe nilai bisa teks, link, tanggal, checkbox,
  angka. `tags`, `cssclasses`, `aliases` adalah properti bawaan.

## Edge case

- **Path mengandung spasi** → kutip path; file tool lebih aman daripada shell.
- **`$OBSIDIAN_VAULT_PATH` diteruskan apa adanya** → gagal; resolve dulu.
- **Vault tidak ada** → tanya user; jangan membuat vault di lokasi salah.
- **Nama note duplikat** → wikilink ambigu; pakai path relatif `[[folder/Note]]`.
- **Menambah di akhir note tanpa anchor stabil** → baca ulang, lalu tentukan anchor.
- **Frontmatter rusak** → perbaiki YAML dulu sebelum menambah properti.
- **Note besar** → baca bertahap; jangan menimpa seluruh isi dari ingatan.

## Guardrail

- JANGAN memakai path relatif/bervariabel tanpa resolve.
- JANGAN menimpa note yang belum dibaca; JANGAN menghapus note.
- JANGAN mengubah isi yang tidak diminta; pertahankan frontmatter yang ada.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.

## Kriteria selesai

- Operasi file berhasil dan path absolut yang dipakai disebut.
- Isi yang ditulis terbaca ulang; wikilink menunjuk note yang ada atau ditandai.
- Tidak ada perubahan di luar note yang diminta.

## Sumber

- https://obsidian.md/help/links (internal links / wikilink)
- https://help.obsidian.md/properties (properti dan tipe)
- https://obsidian.md/help/data-storage (vault sebagai folder lokal)
- https://github.com/coddingtonbear/obsidian-local-rest-api (API lokal, opsional)
