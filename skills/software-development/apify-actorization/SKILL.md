---
name: apify-actorization
description: "Use when wrapping an existing project as Actor."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [apify, actors, serverless, crawlee, sdk]
triggers:
  - "convert existing project to Apify Actor"
  - "wrap CLI tool as Actor"
  - "add Apify SDK to project"
dependencies: [node, python3, docker]
metadata:
  hermes:
    category: software-development
---

# Apify actorization

## When to use

- Mengonversi proyek yang ada agar berjalan di platform Apify.
- Menambahkan integrasi Apify SDK ke proyek atau memigrasikan proyek Crawlee ke Apify.
- Membungkus CLI tool/skrip sebagai Actor.

**Bukan untuk:** scraping langsung tanpa Actor, menulis crawler baru dari nol, atau mengelola akun/tagihan Apify.

## Langkah kerja

1. Analisis proyek: bahasa (JS/TS, Python, lain), entry point, input (argumen/env/config), output (file/stdout/API), dan kebutuhan state.
2. Dari root proyek: `apify init <actor-name>` (membuat `.actor/` dan `Dockerfile`). Untuk proyek yang sudah ada, `apify init` menambahkan struktur Actor.
3. Bungkus kode dengan lifecycle SDK:
   - JS/TS: `Actor.init()`, `Actor.getInput()`, `Actor.pushData()`, `await Actor.exit()`.
   - Python: `async with Actor:` lalu `await Actor.get_input()`, `await Actor.push_data(...)`.
   - Bahasa lain: wrapper CLI yang membaca input JSON dan menulis output.
4. Konfigurasi `.actor/input_schema.json` (dan `output_schema.json` bila perlu), `.actor/actor.json` (`actorSpecification: 1`, `name`, `version`, `input`/`output` path).
5. Uji lokal: `apify run --input-file ./test-input.json` atau `apify run --input '{"key":"value"}'`.
6. Deploy: `apify push` setelah login (`apify login`) atau `APIFY_TOKEN` diekspor.

## Contoh

```bash
apify --help
npm install -g apify-cli      # atau: brew install apify-cli
apify info                     # cek username login
apify init my-actor
apify run --input '{"startUrls":[{"url":"https://example.com"}]}'
apify push
```

```json
{
  "actorSpecification": 1,
  "name": "my-actor",
  "version": "0.0",
  "input": "./input_schema.json",
  "dockerfile": "./Dockerfile"
}
```

## Edge case

- Login headless/CI: set `APIFY_TOKEN` (bukan `APIFY_API_TOKEN`); CLI membacanya otomatis.
- Jangan memasang CLI dengan `curl ... | bash` atau `irm ... | iex`; pakai package manager.
- `actor.json` minimal hanya `actorSpecification` dan `name`; `version`/`buildTag`/`environmentVariables` dipakai saat deploy via CLI.
- Aktor dengan input besar: gunakan file input (`--input-file`), bukan argumen shell.
- Standby mode (`usesStandbyMode`) mengubah model eksekusi; jangan aktifkan tanpa kebutuhan HTTP server.
- Token/secret di `environmentVariables` bisa direferensikan (`@mySecret`); jangan commit nilai rahasia.

## Guardrail

- Jangan menjalankan `apify push` sebelum `apify run` lokal terbukti berhasil.
- Jangan menaruh token/rahasia di repo; gunakan secret Apify.
- Jangan mengubah perilaku inti proyek saat membungkus; isolasi di entry point Actor.

## Kriteria selesai

- `apify run` lokal menghasilkan output sesuai skema input yang diberikan.
- `apify push` berhasil dan Actor tampil di konsol dengan versi/build benar.
- `input_schema.json`/`actor.json` valid dan ter-commit.

## Sumber

- https://docs.apify.com/academy/build-and-publish/how-to/actorization — konsep Actor, Docker, input/output JSON, alur actorization.
- https://docs.apify.com/actors/development/actor-definition/actor-json — `.actor/actor.json` lengkap dan minimal.
- https://github.com/apify/agent-skills/blob/main/skills/apify-actorization/SKILL.md — quick start, `apify init/run/push`, `APIFY_TOKEN`.
