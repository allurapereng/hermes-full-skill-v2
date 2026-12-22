---
name: gitnexus-explorer
description: "Use when exploring a codebase as a knowledge graph."
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [research, codebase, knowledge-graph, gitnexus, visualization, mcp]
triggers: ["visualize this codebase architecture", "knowledge graph of this repo", "share an interactive code explorer", "gitnexus serve"]
dependencies: [node, git, cloudflared]
metadata:
  hermes:
    category: research
---

# GitNexus Explorer

Index repo menjadi knowledge graph lalu sajikan web UI interaktif untuk simbol, call
chain, klaster, dan alur eksekusi. Bisa di-tunnel via Cloudflare untuk akses jarak jauh.

## When to use

- User ingin menjelajah arsitektur codebase secara visual.
- User minta knowledge graph / dependency graph sebuah repo.
- User ingin membagikan explorer interaktif ke orang lain.
- Butuh MCP server graph untuk editor/agen (`gitnexus mcp --http`).

**Bukan untuk:** digest teks untuk prompt (`code-digest`); pencarian cepat satu simbol
(`search_files`/grep); repo tanpa `.git`; repo raksasa (30k+ berkas) untuk visualisasi.

## Langkah kerja

1. Cek prasyarat: Node.js v18+, `git`, `cloudflared` (tunnel).
2. **Index**: `npx gitnexus analyze <path>` (tambahkan `--skip-agents-md` agar tidak
   membuat `CLAUDE.md`; `--embeddings` opsional untuk semantic search).
3. **Status**: `gitnexus status`; daftar repo: `gitnexus list`.
4. **Sajikan**: `gitnexus serve` (HTTP lokal multi-repo untuk web UI), atau
   `gitnexus mcp --http` untuk banyak klien MCP (stdio = satu server per klien).
5. **Tunnel** (bila perlu): production build + `scripts/proxy.mjs`; cloudflared
   **wajib** `--config /dev/null` bila ada `~/.cloudflared/config.yml`.
6. Bagikan URL + token; jelaskan batas ukuran browser.

## Contoh

```bash
npx gitnexus analyze /path/repo --skip-agents-md
gitnexus serve
gitnexus mcp --http
gitnexus status
```

## Edge case

- **`--config /dev/null`** diperlukan cloudflared bila user punya named tunnel;
  tanpa itu catch-all ingress mengembalikan 404.
- **Vite dev server** memblokir host non-localhost (`allowedHosts`) → pakai production
  build + Node proxy.
- **`.claude/` dan `CLAUDE.md`** dibuat `npx gitnexus analyze`; web UI tidak. Pakai
  `--skip-agents-md`, lalu `rm -rf .claude/` bila tidak perlu integrasi Claude Code.
- **Memori browser**: 5k+ berkas lambat, 30k+ bisa crash tab; CLI/MCP tetap jalan di
  skala berapa pun.
- **`--embeddings`** makan beberapa menit di repo besar; lewati untuk eksplorasi cepat.
- **Banyak repo**: `gitnexus serve` melayani SEMUA repo terindeks; index beberapa lalu
  pilih di UI.

## Guardrail

- JANGAN commit `.claude/`/`CLAUDE.md` hasil analyze ke repo user.
- JANGAN membuka tunnel publik tanpa persetujuan user dan token akses.
- JANGAN menganggap graph sebagai kebenaran mutlak; verifikasi simbol di kode.
- JANGAN menjalankan `gitnexus clean` tanpa konfirmasi (menghapus indeks).

## Kriteria selesai

- `gitnexus status` menunjukkan indeks; `serve`/`mcp` berjalan dan URL/port dilaporkan.
- Repo yang diindeks disebut; peringatan ukuran disampaikan bila relevan.
- Tidak ada berkas integrasi Claude yang tertinggal tanpa izin.

## Sumber

- https://github.com/abhigyanpatwari/GitNexus/blob/main/docs/cli-reference.md
- https://github.com/abhigyanpatwari/GitNexus/blob/main/docs/deployment.md
- https://github.com/abhigyanpatwari/GitNexus/blob/main/docs/editor-setup.md
