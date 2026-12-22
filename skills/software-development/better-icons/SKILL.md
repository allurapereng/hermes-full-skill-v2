---
name: better-icons
description: "Use when finding or downloading icons from Iconify."
vendor: ok-skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- icons
- iconify
- svg
- cli
triggers:
- cari icon untuk UI/docs
- unduh SVG atau JSON icon
- pasang MCP better-icons
dependencies:
- better-icons CLI atau npx
- akses api.iconify.design
metadata:
  hermes:
    category: software-development
---

# Better Icons

## When to Use

Gunakan skill ini saat butuh icon untuk proyek (web, docs, aplikasi).

- Mencari icon berdasarkan kata kunci di 200+ koleksi Iconify, dengan prefix tertentu atau tanpa.
- Mengambil satu atau banyak icon sebagai SVG, dengan `--color`/`--size`, atau sebagai JSON.
- Menyiapkan MCP server/agent tools (`search_icons`, `get_icon`, `sync_icon`) atau memindai icon yang sudah ada di proyek.

- Bukan untuk: menggambar icon/maskot kustom dari nol (pakai tool desain/vektor), membuat logo brand berlisensi, atau memilih ilustrasi raster (pakai pencarian gambar). Jangan memakai skill ini untuk menyalin aset berlisensi restriktif tanpa memeriksa lisensi koleksi.

## Alur kerja

1. Pastikan CLI tersedia: `better-icons --help` atau pakai `npx better-icons`/`bunx better-icons`.
2. Cari dengan kata kunci; batasi `--prefix lucide|mdi|tabler|...` bila ingin gaya konsisten, dan pakai `--json` bila hasil akan diparse.
3. Pilih id `prefix:name` dari hasil `search`; jangan mengarang nama.
4. Ambil SVG ke file: `better-icons get lucide:home > icon.svg`, atau batch `search <q> -d <dir>`.
5. Untuk banyak icon sekaligus gunakan JSON (`--json`) dan loop di shell/python; untuk agen pasang MCP lewat `better-icons setup`.
6. Verifikasi: file berisi `<svg`, ukuran/`viewBox` masuk akal, jumlah file sama dengan hasil yang diminta.

## Installation

Before using any `better-icons` commands, ensure the tool is available in the environment.

**Option 1 — Install globally (recommended, matches all examples below):**

```bash
# Using npm
npm install -g better-icons

# Using Bun (faster)
bun add -g better-icons
```

**Option 2 — Run without installing (prefix every command with `npx` or `bunx`):**

```bash
# Using npx (npm)
npx better-icons search arrow --limit 10
npx better-icons get lucide:home > icon.svg

# Using bunx (Bun — faster)
bunx better-icons search arrow --limit 10
bunx better-icons get lucide:home > icon.svg
```

> **For AI agents:** Prefer the global install so that `better-icons` is on `$PATH` and the commands below work as-is. Run the install step once during environment setup, then use the commands without `npx`/`bunx`.

## CLI

```bash
# Search icons
better-icons search <query> [--prefix <prefix>] [--limit <n>] [--json]

# Search and download all found icons as SVG files
better-icons search <query> -d [dir] [--color <color>] [--size <px>]

# Get icon SVG (outputs to stdout)
better-icons get <icon-id> [--color <color>] [--size <px>] [--json]

# Setup MCP server for AI agents
better-icons setup [-a cursor,claude-code] [-s global|project]
```

## Examples

```bash
better-icons search arrow --limit 10
better-icons search home --json | jq '.icons[0]'
better-icons get lucide:home > icon.svg
better-icons get mdi:home --color '#333' --json

# Batch download all search results
better-icons search arrow -d              # saves to ./icons/
better-icons search check -d ./my-icons   # saves to ./my-icons/
better-icons search star -d -c '#000' -s 24 --limit 64
```

## Icon ID Format

`prefix:name` - e.g., `lucide:home`, `mdi:arrow-right`, `heroicons:check`

## Popular Collections

`lucide`, `mdi`, `heroicons`, `tabler`, `ph`, `ri`, `solar`, `iconamoon`

---

## MCP Tools (for AI agents)

| Tool | Description |
|------|-------------|
| `search_icons` | Search across all libraries |
| `get_icon` | Get single icon SVG |
| `get_icons` | Batch retrieve multiple icons |
| `list_collections` | Browse available icon sets |
| `recommend_icons` | Smart recommendations for use cases |
| `find_similar_icons` | Find variations across collections |
| `sync_icon` | Add icon to project file |
| `scan_project_icons` | List icons in project |

## TypeScript Interfaces

```typescript
interface SearchIcons {
  query: string
  limit?: number        // 1-999, default 32
  prefix?: string       // e.g., 'mdi', 'lucide'
  category?: string     // e.g., 'General', 'Emoji'
}

interface GetIcon {
  icon_id: string       // 'prefix:name' format
  color?: string        // e.g., '#ff0000', 'currentColor'
  size?: number         // pixels
}

interface GetIcons {
  icon_ids: string[]    // max 20
  color?: string
  size?: number
}

interface RecommendIcons {
  use_case: string      // e.g., 'navigation menu'
  style?: 'solid' | 'outline' | 'any'
  limit?: number        // default 10
}

interface SyncIcon {
  icons_file: string    // absolute path
  framework: 'react' | 'vue' | 'svelte' | 'solid' | 'svg'
  icon_id: string
  component_name?: string
}
```

## API

All icons from `https://api.iconify.design`

## Jebakan

- `get` menulis SVG ke stdout; tanpa redirect ke file, keluaran akan membanjiri terminal.
- Format id selalu `prefix:name` (mis. `lucide:home`), bukan nama polos; nama berbeda antar koleksi (`home` vs `home-outline`).
- `--limit` default 32, maksimum 999; `-d` tanpa direktori menulis ke `./icons/`.
- `--color` menerima hex/`currentColor`; nilai tak valid bisa menghasilkan SVG tanpa warna.
- Sebagian koleksi punya lisensi berbeda (Apache/MIT/CC); cek lisensi sebelum dipakai di produk.
- Butuh jaringan ke `api.iconify.design`; di lingkungan offline, siapkan cache/aset lokal.
- Jangan menjalankan `npm install -g` berulang di setiap sesi; cek `command -v better-icons` dulu.

## Guardrail

- Jangan mengklaim lisensi icon tanpa memeriksanya; catat koleksi dan lisensi bila dipakai di produk publik.
- Jangan menimpa file icon yang sudah ada tanpa memeriksa isinya; tulis ke direktori terpisah bila ragu.
- Jangan mengirim query berisi data sensitif ke API publik Iconify.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.

## Kriteria selesai

- Id icon berasal dari hasil `search` dan koleksinya dicatat.
- File SVG valid (ada `<svg` dan `viewBox`); jumlah file sesuai permintaan.
- Warna/ukuran yang diminta muncul di atribut SVG.
- Lisensi koleksi diketahui bila icon akan dikirim ke produk.

## Sumber

- https://github.com/better-auth/better-icons
- https://iconify.design/docs/api/
- https://api.iconify.design/
- https://www.npmjs.com/package/better-icons
