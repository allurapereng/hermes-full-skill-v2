---
name: markstream-install
description: 'Use when adding streaming Markdown to an existing web app.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [markdown, streaming, vue, react, svelte, angular, ssr]
triggers: ["markstream", "streaming markdown renderer", "render markdown token stream", "markstream-vue", "markstream-react"]
dependencies: []
metadata:
  hermes:
    category: software-development
---

# Markstream install — renderer Markdown streaming

Markstream keluarga renderer Markdown streaming (token LLM via SSE/WebSocket, Markdown tak lengkap,
Mermaid, KaTeX, blok kode). Skill ini memilih paket framework yang benar, memasang dependensi minimum,
menata CSS, dan menjaga batas SSR.

## When to use

- Aplikasi chat AI/dokumen perlu merender Markdown yang datang bertahap (token stream, SSE, WebSocket).
- Proyek Vue/Nuxt, React/Next.js, Svelte 5, Angular, atau Vue 2 butuh paket Markstream yang sesuai.
- Gaya Markstream hilang, paket framework salah, atau SSR gagal mengevaluasi peer browser-only.
- Mengganti renderer Markdown lain (react-markdown, markdown-it, marked) dengan Markstream.

- Bukan untuk: merender Markdown statis sekali jadi (cukup markdown-it/marked + sanitizer);
  memilih desain chat UI (`frontend-patterns`); menulis parser Markdown sendiri (`stream-markdown-parser`
  bila hanya butuh AST tanpa UI).

## Peta paket (pilih satu sesuai framework)

| Framework | Paket | Catatan |
|---|---|---|
| Vue 3 / Nuxt / VitePress | `markstream-vue` | stabil, paling matang |
| React / Next.js / Remix | `markstream-react` | beta; `markstream-react/next` (SSR-first), `markstream-react/server` |
| Svelte 5 | `markstream-svelte` | hanya Svelte 5 |
| Angular standalone | `markstream-angular` | alpha, Angular 20+ |
| Vue 2.6 / 2.7 | `markstream-vue2` | 2.6 perlu `@vue/composition-api`; 2.7 tidak |
| Parser saja | `stream-markdown-parser` | tanpa UI |

## Aturan inti

1. Satu paket framework saja; jangan pasang `markstream-vue` hanya karena nama repo.
2. Peer opsional hanya bila fiturnya dipakai (highlight, Monaco, Mermaid, D2, KaTeX).
3. CSS: reset aplikasi dulu, Markstream belakangan; impor CSS paket secara eksplisit.
4. Tailwind/UnoCSS → taruh stylesheet di `layer(components)`.
5. Konten dinamis → `content`; AST milik host/worker → `nodes` + `final`.
6. Next.js live stream → komponen `'use client'`; SSR-first → `markstream-react/next`.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.

## Langkah kerja

1. Inspeksi `package.json`, lockfile, SSR ya/tidak, reset/Tailwind/UnoCSS, fitur opsional yang diminta.
2. Pasang paket + peer minimal dengan package manager proyek (kunci: `npm install` / `pnpm add`).
3. Impor CSS dengan urutan benar; tambah CSS KaTeX bila math aktif.
4. Tambah renderer minimal (`<MarkdownRender content={...} />`), lalu `final` untuk status selesai.
5. Tangani batas framework: Nuxt client-only, Next `'use client'`/`/next`/`/server`.
6. Validasi: build + satu konten statis + satu update bertahap; cek SSR tidak mengevaluasi peer browser.

## Perintah nyata

```bash
# pilih SATU sesuai framework
npm install markstream-vue
npm install markstream-react
npm install markstream-svelte
npm install markstream-angular
npm install markstream-vue2
# peer opsional hanya bila dipakai
npm install katex mermaid
```

```css
/* urutan: reset/host dulu, lalu Markstream */
@import 'markstream-vue/index.css';
/* Tailwind/UnoCSS */
@import 'markstream-vue/index.css' layer(components);
@import 'katex/dist/katex.min.css';
```

```bash
# cek paket & build
grep -n "markstream" package.json
npm run build
```

## Jebakan

- **Vue 2.6 tanpa `@vue/composition-api`** → error runtime; 2.7 justru tidak boleh memasang plugin itu.
- **Webpack 4 / Vue CLI 4 tidak paham exports map** → impor `'markstream-vue2/dist/index.css'`.
- **Vue 3 mode**: `mode="chat"` untuk chat AI, `"docs"` untuk dokumen kaya, `"minimal"` untuk permukaan ringan.
- **SSR** mengevaluasi peer browser-only (Mermaid/Monaco/highlight) → bungkus client-only di Nuxt, pakai
  `markstream-react/server` untuk render server murni.
- **CSS hilang** karena urutan/reset menimpa, atau karena mengandalkan impor komponen; impor eksplisit.
- **`nodes` tanpa `final`** → status parsial tidak pernah ditutup; atau memakai `nodes` padahal `content` cukup.
- **Dua paket framework terpasang** → bundle membengkak dan tipe bentrok.

## Verifikasi

- `npm run build` exit 0; `grep markstream package.json` menunjukkan satu paket framework.
- Render konten statis (heading, list, code, tabel) + satu update parsial; keduanya tampil.
- Halaman SSR tidak melempar error `window is not defined` / peer browser.
- Jalankan ulang build 2×; hasil sama. Klaim selesai hanya setelah output build diperiksa.

## Sumber

- https://markstream.simonhe.me/frameworks
- https://markstream.simonhe.me/quick-start
- https://github.com/Simon-He95/markstream-vue
- https://www.npmjs.com/package/markstream-vue
