---
name: wiki-builder
description: 'Use when scaffolding a research wiki in Markdown.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [wiki, knowledge-base, markdown, research, provenance, claude-plugin]
triggers:
  - membuat wiki penelitian atau knowledge base dari sumber
  - mengkompilasi halaman konsep dari raw notes dan sumber
  - mengajukan pertanyaan ke wiki lalu menyimpan jawabannya
dependencies:
  - bash (scripts/init_wiki.sh)
  - filesystem lokal yang bisa ditulis (default ~/dair-wikis)
  - sumber mentah (PDF, artikel, catatan) yang siap dirawat di raw/
metadata:
  hermes:
    category: software-development
    tags: [wiki, knowledge-base, markdown, research, provenance, claude-plugin]
---

# Wiki builder — wiki penelitian berkonfigurasi, dengan provenans

Satu wiki = satu folder mandiri: `wiki.config.md` (tujuan, audiens, tipe
halaman, aturan), `raw/` (sumber mentah), `wiki/` (halaman terkompilasi),
`prompts/` (perintah kompilasi), `logs/maintenance-log.md`, dan `sources.md`.
Config lokal adalah sumber kebenaran — jangan hard-code struktur satu topik.
Tersedia flavor: research, paper, domain, product, person, organization,
project.

## When to use

- Memulai wiki/knowledge base baru untuk riset, paper, domain, produk,
  orang, organisasi, atau proyek.
- Memasukkan materi sumber baru ke wiki yang sudah ada dan merekam
  provenansnya.
- Menghasilkan halaman sumber/konsep, peta, timeline, brief, atau indeks.
- Mengajukan pertanyaan ke wiki dan menyimpan jawabannya kembali ke wiki.
- Merapikan struktur (refactor) atau menjalankan pemeliharaan berkala.

**Bukan untuk:** catatan rapat ad-hoc (cukup file markdown biasa); mengganti
dokumentasi kode proyek (gunakan docs repo); menyalin isi web tanpa
mencatat sumber; wiki yang tidak butuh profil/flavor khusus.

## Langkah kerja

1. Scaffold wiki (slug huruf kecil kebab-case, `--title` wajib bila diset):

```bash
bash "$SKILL_DIR/scripts/init_wiki.sh" my-wiki \
  --title "My Research Wiki" --flavor research
# lokasi default: ${WIKI_ROOT:-$HOME/dair-wikis}/my-wiki
# Ubah root: --root /path/ke/wikis atau env WIKI_ROOT
```

   Skrip menolak slug tidak valid (mis. `--help` dianggap slug buruk) dan
   membuat: `wiki.config.md`, `raw/`, `wiki/index.md`, `derived/`, `prompts/`
   (compile-index, compile-source-page, compile-concept-page, query-and-file,
   lint-wiki), `logs/maintenance-log.md`, `sources.md`, `assets/`.

2. Edit `wiki.config.md` agar sesuai tujuan nyata: purpose, audience, scope
   (in/out), source policy, page types, aturan update. Jangan mengandalkan
   default flavor.

3. Masukkan sumber ke `raw/` (salin/unduh, jangan edit isinya) dan catat
   setiap sumber besar di `sources.md` (URL, penulis, tanggal, catatan).

4. Kompilasi halaman ke `wiki/` mengikuti prompt yang relevan. Setiap halaman
   memuat: ikhtisar singkat, poin kunci berbasis sumber, tautan ke halaman
   terkait, pertanyaan terbuka/ketidakpastian, dan catatan update. Halaman
   pertama (`wiki/index.md`) harus langsung berguna.

5. Tanya jawab: gunakan `prompts/query-and-file.md`, simpan jawaban di
   `wiki/questions/` (dan tautkan), bukan hanya di chat.

6. Pemeliharaan: jalankan `prompts/lint-wiki.md` untuk mencari halaman tipis,
   backlink hilang, dan raw yang belum dikompilasi. Catat tindakan besar di
   `logs/maintenance-log.md`.

7. Verifikasi: setiap klaim di halaman wiki punya sumber di `sources.md`/`raw/`;
   tautan internal tidak putus; tidak ada ringkasan sumber yang sama ditulis
   berulang di banyak tempat.

## Contoh

```
my-wiki/
├── wiki.config.md
├── raw/
├── wiki/          index.md, konsep, halaman sumber
├── derived/       peta, timeline, brief
├── prompts/       compile-*.md, query-and-file.md, lint-wiki.md
├── logs/maintenance-log.md
└── sources.md
```

`init_wiki.sh demo-wiki --title "Demo Wiki" --flavor research --root /tmp/w`
menghasilkan kerangka di atas (dijalankan pada run ini, exit 0).

## Edge case

- Slug dengan huruf besar/spasi/`--help` ditolak skrip; pakai kebab-case.
- `--root`/`WIKI_ROOT` harus dapat ditulis; skrip gagal dengan set -e bila
  membuat direktori gagal.
- Jangan mengedit `raw/`; bila sumber salah, tambahkan koreksi sebagai sumber
  baru atau catatan di halaman, bukan menimpa bukti.
- Sumber yang tidak bisa diverifikasi tetap dicatat sebagai "belum
  terverifikasi", jangan dihapus diam-diam.
- Wiki yang sangat besar: pecah per domain dan tautkan, jangan satu indeks
  raksasa.
- Menjalankan ulang `init_wiki.sh` pada slug yang sudah ada berisiko konflik;
  periksa dulu isi folder tujuan.

## Guardrail

- Jangan mengarang sumber atau atribusi; provenans adalah inti skill ini.
- Jangan menyalin ringkasan yang sama ke banyak halaman — satu halaman sumber,
  tautkan dari tempat lain.
- Jangan menghapus halaman/sumber tanpa mencatat alasan di maintenance log.
- Jangan mengubah config untuk "mempercepat" tanpa memperbarui aturan sumber.
- Jangan mengklaim wiki lengkap tanpa lint dan cek tautan.

## Kriteria selesai

- Wiki ter-scaffold, `wiki.config.md` disunting sesuai tujuan, flavor cocok.
- Setiap halaman baru berbasis sumber yang tercatat; tautan internal valid.
- Jawaban yang disimpan ada di `wiki/questions/` dan tertaut.
- Lint dijalankan; temuan (halaman tipis, backlink hilang) dicatat/diperbaiki
  di maintenance log.

## Sumber

- https://academy.dair.ai/blog/wiki-builder-claude-code-plugin — alur, flavor, query-and-file
- https://github.com/dair-ai/dair-academy-plugins/tree/main/plugins/wiki-builder — plugin upstream (MIT)
- `scripts/init_wiki.sh` — dijalankan lokal (membuat kerangka, exit 0)
