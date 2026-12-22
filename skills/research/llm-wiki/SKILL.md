---
name: llm-wiki
description: "Use when building or querying Karpathy's LLM wiki."
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [research, knowledge-base, wiki, markdown, llm-wiki, obsidian]
triggers: ["build my wiki", "ingest this source into the wiki", "ask my knowledge base", "lint my wiki"]
dependencies: []
metadata:
  hermes:
    category: research
---

# Karpathy's LLM Wiki

Pola basis pengetahuan pribadi: LLM **menambah dan memelihara** wiki markdown
berjejaring (entitas, konsep, perbandingan) di antara user dan sumber mentah —
bukan RAG yang mengambil potongan tiap pertanyaan. Lihat gist aslinya:
https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f

## When to use

- User minta membuat/membangun wiki atau knowledge base markdown.
- User minta menelan sumber baru ("ingest this", "tambahkan ke wiki").
- User bertanya dan wiki sudah ada di `WIKI_PATH` (atau `~/wiki`).
- User minta lint/audit/health-check wiki, atau menyebut "notes/wiki" dalam konteks riset.

**Bukan untuk:** catatan sehari-hari di vault Obsidian milik user (pakai `obsidian`);
pengambilan sumber ke repo (`code-digest`); penyusunan manuskrip
(`academic-writing-skills`); sekadar mencari satu fakta web (`web_search`).

## Langkah kerja

1. Tentukan lokasi: `WIKI="${WIKI_PATH:-$HOME/wiki}"` (env dari
   `${HERMES_HOME:-~/.hermes}/.env`). Ini hanya direktori markdown — bisa dibuka di
   Obsidian/VS Code.
2. **Inisialisasi** (jika belum): buat `SCHEMA.md` (domain + taksonomi tag),
   `index.md`, `log.md`. Lihat `references/initializing-a-new-wiki.md`.
3. **Ingest sumber**: baca sumber → ekstrak fakta kunci → perbarui halaman entitas/
   konsep yang ada, tambah `[[wikilink]]`, catat sumber di halaman. Jangan membuat
   halaman untuk sebutan sepintas.
4. **Query**: baca `index.md` → buka halaman relevan → jawab dengan sitasi halaman
   wiki (`[[Page]]`) dan sumber aslinya.
5. **Lint**: cek tautan rusak, tag di luar taksonomi, halaman yatim, duplikat, dan
   kontradiksi; perbaiki lalu tambahkan entri `log.md`.
6. **Catat setiap aksi** ke `log.md` (append-only, format
   `## [YYYY-MM-DD] action | subject`).

## Contoh

Ambang pembuatan halaman:

- **Buat halaman** bila entitas/konsep muncul di ≥2 sumber ATAU sentral di satu sumber.
- **Tambah ke halaman ada** bila sumber menyebut sesuatu yang sudah dibahas.
- **Jangan buat** untuk sebutan sepintas atau di luar domain.
- **Pecah** bila >~200 baris menjadi subtopik dengan tautan silang.
- **Arsipkan** ke `_archive/` bila sudah tergantikan, lalu hapus dari indeks.
- **Skala**: penampang >50 entri → subbagian; indeks >200 entri → `_meta/topic-map.md`.

## Edge case

- **Wiki belum ada** → tawarkan `dashboard`/inisialisasi; jangan mengarang isi.
- **Tag baru** → tambahkan ke taksonomi `SCHEMA.md` DULU, baru dipakai.
- **Dua sumber bertentangan** → tulis kedua klaim dengan sumber dan tanggal, tandai
  kontradiksi; jangan memilih diam-diam.
- **Halaman >200 baris** → pecah, jangan biarkan menggemuk.
- **Melanjutkan wiki lama** → baca `log.md` + `index.md` dulu; jangan menimpa
  (lihat `references/resuming-an-existing-wiki-critical-do-this-e.md`).
- **Sumber tidak bisa dibaca** → catat `_TODO_` dan minta sumber lain.

## Guardrail

- JANGAN mengarang fakta, sitasi, atau hubungan entitas.
- JANGAN menghapus halaman tanpa mengarsipkannya ke `_archive/`.
- JANGAN memakai tag di luar taksonomi; JANGAN membuat halaman duplikat.
- JANGAN mengubah nada/klaim user; wiki merangkum sumber, bukan opini model.

## Kriteria selesai

- `log.md` punya entri untuk aksi yang dilakukan; `index.md` diperbarui.
- Halaman baru memenuhi ambang dan semua tautan/tag valid.
- Jawaban query menyebut halaman wiki + sumber asli.

## Sumber

- https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f (pola LLM Wiki)
- https://gist.githubusercontent.com/karpathy/442a6bf555914893e9891c11519de94f/raw/ac46de1ad27f92b28ac95459c782c07f6b8c964a/llm-wiki.md
- https://help.obsidian.md/links (wikilink)

## Rujukan

- `references/core-operations.md`, `references/working-with-the-wiki.md`
- `references/frontmatter.md`, `references/conventions.md`, `references/update-policy.md`
- `references/architecture-three-layers.md`, `references/pitfalls.md`
