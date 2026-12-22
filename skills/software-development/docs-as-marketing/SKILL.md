---
name: docs-as-marketing
description: 'Use when developer docs must turn readers into API calls.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [documentation, developer-marketing, diataxis, quickstart, api-docs]
triggers:
  - "tulis atau rombak quickstart, API reference, atau developer docs"
  - "docs tidak mengonversi: pembaca berhenti sebelum panggilan API pertama"
dependencies:
  - dokumen/OpenAPI yang mau diaudit
  - node/npx atau lychee (opsional untuk lint)
metadata:
  hermes:
    category: software-development
---

# Docs as Marketing

Dokumentasi adalah permukaan akuisisi developer: ia harus menjawab pertanyaan
pencarian, membawa pembaca ke panggilan API pertama dengan cepat, dan tetap
akurat saat dipakai berulang.

## When to Use

- Menulis atau merombak quickstart, tutorial, how-to, API reference, atau konsep.
- Developer docs ada tetapi konversi rendah (time-to-first-call panjang, drop-off di quickstart).
- Menyusun struktur informasi docs (Getting Started / Guides / API Reference / Resources).

- Bukan untuk: landing page marketing/pricing (`landing-page-generator`), dokumentasi internal repo wiki (`maintain-codex-wiki`), atau review proposal (`investor-outreach`).

## Langkah kerja

1. Tentukan mode halaman dengan Diátaxis: tutorial (belajar), how-to (tugas), reference (akurasi), explanation (pemahaman). Satu halaman satu mode.
2. Tulis quickstart < 5 menit: prasyarat eksplisit, 1 perintah install, konfigurasi minimal, langkah yang menghasilkan output nyata, "What you built", next step.
3. Pindahkan detail ke reference; jangan menaruh marketing copy di reference.
4. Uji setiap contoh copy-paste; ukur dari load ke panggilan sukses pertama.
5. Ukur: time-to-first-API-call, drop-off per langkah quickstart, completion rate.
6. Lint tautan dan validasi OpenAPI sebelum publish.

```bash
# Validasi spec dan tautan
npx @redocly/cli lint openapi.yaml
lychee --offline docs/ || true

# Ukur latensi jawaban endpoint contoh
curl -s -o /dev/null -w "status=%{http_code} total=%{time_total}s\n" \
  https://api.example.com/v1/ping
```

```markdown
# Quickstart

Dapatkan [hasil bermakna] pertama dalam < 5 menit.

## Prasyarat
- Versi [bahasa/tool] tertentu
- Akun / API key (tautan signup)

## Step 1: Install
```bash
npm install example-sdk
```

## Step 2: Configure
```bash
export EXAMPLE_API_KEY="sk_..."
```

## Step 3: Run
```bash
npx example ping
```

## What You Built
[apa yang terjadi dan kenapa penting]

## Next Steps
- [tutorial berikutnya] · [reference] · [support]
```

Struktur informasi minimum:

```
Getting Started/  Quickstart (<5 menit) · Installation · Core Concepts
Guides/           Authentication · Use case tersering · Use case kedua
API Reference/    Overview · Authentication · Endpoints · SDKs
Resources/        Examples · Changelog · Support
```

## Jebakan

- Quickstart yang butuh lebih dari 5 menit atau beberapa layanan → drop-off.
- Contoh yang tidak bisa di-copy-paste (placeholder tersembunyi, versi beda) merusak kepercayaan.
- Mencampur empat mode Diátaxis membuat halaman tidak menjawab pertanyaan spesifik.
- Reference tertinggal dari kode; changelog dan versi harus eksplisit.
- Klaim marketing ("tercepat") di halaman reference menurunkan kredibilitas.
- Mengukur pageview saja, bukan completion/time-to-first-call.

## Kriteria selesai

- [ ] Setiap halaman punya satu mode dan satu pembaca sasaran.
- [ ] Quickstart diuji ulang dan mencapai panggilan sukses pertama < 5 menit.
- [ ] Semua contoh kode jalan tanpa edit manual.
- [ ] `redocly lint` dan link-check lulus.
- [ ] Metrik konversi (time-to-first-call, drop-off) tercatat.

## Rujukan

- references/asli.md

## Sumber

- https://diataxis.fr/
- https://docs.stripe.com/
- https://www.writethedocs.org/guide/
- https://octri.dev/blog/api-docs-first-success
