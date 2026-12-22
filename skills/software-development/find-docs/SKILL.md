---
name: find-docs
description: 'Use when you need current library docs via ctx7 CLI.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: ok-skills
tags: [documentation, context7, ctx7, library-docs, cli]
triggers:
  - butuh API/konfigurasi pustaka yang versinya bisa berubah
  - ragu antara dokumentasi terbaru dan ingatan model
  - perlu contoh kode resmi dari docs library
dependencies:
  - node >= 22.13
  - npx / ctx7 CLI
metadata:
  hermes:
    category: software-development
    tags: [documentation, context7, library-docs]
---

# find-docs — dokumentasi pustaka terbaru lewat `ctx7`

Context7 CLI mengambil dokumentasi versi terbaru dan contoh kode tanpa membuka
browser. Dua langkah: resolve nama → query ID.

## When to use

- Perlu API, opsi konfigurasi, atau contoh resmi dari library (React, Next.js,
  Prisma, SDK cloud) yang bisa berubah antar versi.
- Jawaban bergantung pada versi; dokumentasi di memori model mungkin usang.
- Error "deprecated/unknown option" dan perlu memastikan signature terbaru.

**Bukan untuk:** kode proyek sendiri (pakai `read_file`/`search_files`), arsitektur
tingkat tinggi tanpa detail API, atau pustaka yang tidak terindeks Context7.

## Langkah kerja

1. Jalankan tanpa instalasi (atau pasang global `npm install -g ctx7`):

```bash
npx ctx7@latest --version
```

2. Pertanyaan langsung (Context7 memilih library sendiri) atau resolve dulu:

```bash
npx ctx7@latest search "How to stream an OpenAI response from a Next.js route"
npx ctx7@latest library vue "How to define props with TypeScript"
```

`ctx7 library` mengembalikan **Library ID** berformat `/org/project`.
3. Query docs dengan ID lengkap (ID selalu mulai dengan `/`; `ctx7 docs react "hooks"`
   akan gagal):

```bash
npx ctx7@latest docs /vuejs/core "define props with TypeScript"
```

4. Kutip jawaban hanya dari snippet yang dikembalikan; sebutkan Library ID dan
   versi bila tertera. Kalau snippet tidak menjawab, ulangi query dengan istilah
   API yang lebih spesifik.
5. Opsional: sambungkan ke agen dengan `ctx7 setup --cli` (memasang skill
   `find-docs`) atau `ctx7 setup --mcp`. Untuk deployment internal, set
   `CONTEXT7_BASE_URL` dan `CONTEXT7_API_KEY`; `--base-url` menang bila keduanya ada.

## Edge case

- Node < 22.13: CLI gagal; naikkan Node atau pakai `npx ctx7` versi lama.
- Library tidak ditemukan: coba nama paket alternatif (`next` vs `next.js`);
  jangan mengarang ID — harus dari keluaran `ctx7 library`.
- Jawaban Context7 bisa memuat contoh dari versi lebih baru dari proyek Anda —
  cocokkan dengan `package.json`.
- Rate limit tanpa login: login via `ctx7 login` bila perlu.

## Guardrail

- Jangan menulis API/opsi yang tidak ada di snippet docs yang dikembalikan.
- Jangan menganggap docs sebagai pengganti tes di versi proyek.
- Jangan menempelkan kredensial ke perintah `ctx7`; pakai env.

## Kriteria selesai

- Jawaban teknis menyertakan Library ID dan menunjukkan snippet yang relevan.
- Perintah yang dipakai bisa dijalankan ulang.
- Ketidakcocokan versi (docs vs proyek) disebutkan bila ada.

## Sumber

- https://context7.com/docs/clients/cli
- https://github.com/upstash/context7/blob/master/packages/cli/README.md
- https://github.com/upstash/context7/blob/master/skills/find-docs/SKILL.md
