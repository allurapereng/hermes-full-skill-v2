---
name: notion
description: "Use when Notion API or ntn CLI handles pages and data."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: productivity
---

# Notion

## Pemicu

- Permintaan baca/tulis halaman Notion, search, atau query database/data source.
- Butuh markdown satu halaman Notion untuk diringkas atau diproses agen (`/markdown`).
- Upload berkas ke Notion, atau bangun sync/webhook/agent tool yang di-host Notion Workers.

**Bukan untuk:** catatan Obsidian (`obsidian`); import CSV manual ke Notion (`notion-manual-import`); basis data Airtable (`airtable`); Notion sebagai sumber data selain halaman/database.

## When to Use
Notion API + ntn CLI: pages, databases, markdown, Workers.

Talk to Notion two ways. Same integration token works for both — pick by what's available.

◆ **`ntn` CLI** — Notion's official CLI. Shorter syntax, one-line file uploads, required for Workers. macOS + Linux only as of May 2026 (Windows support "coming soon"). **Default when installed.**
◆ **HTTP + curl** — works everywhere including Windows. **Default fallback** when `ntn` isn't installed.


## Setup

### 1. Get an integration token (required for both paths)

1. Create an integration at https://notion.so/my-integrations
2. Copy the API key (starts with `ntn_` or `secret_`)
3. Store in `${HERMES_HOME:-~/.hermes}/.env`:
   ```
   NOTION_API_KEY=ntn_your_key_here
   ```
4. **Share target pages/databases with the integration** in Notion: page menu `...` → `Connect to` → your integration name. Without this, the API returns 404 for that page even though it exists.

### 2. Install `ntn` (preferred path on macOS / Linux)

```bash
# Recommended
curl -fsSL https://ntn.dev | bash

# Or via npm (needs Node 22+, npm 10+)
npm install --global ntn

ntn --version    # verify
```

**Skip `ntn login` — use the integration token instead.** This works headlessly, no browser needed:
```bash
export NOTION_API_TOKEN=$NOTION_API_KEY      # ntn reads NOTION_API_TOKEN
export NOTION_KEYRING=0                       # don't try to use the OS keychain
```

Add those exports to your shell profile (or to `${HERMES_HOME:-~/.hermes}/.env`) so every session inherits them.

### 3. Choose path at runtime

```bash
if command -v ntn >/dev/null 2>&1; then
  # use ntn
else
  # fall back to curl
fi
```

Windows users: skip step 2 entirely until native `ntn` ships — Path B works fine. If you want CLI ergonomics now, install `ntn` inside WSL2.

## API Basics

`Notion-Version: 2025-09-03` is required on all HTTP requests. `ntn` handles this for you. In this version, what users call "databases" are called **data sources** in the API.

## Property Types

Common property formats for database items:

- **Title:** `{"title": [{"text": {"content": "..."}}]}`
- **Rich text:** `{"rich_text": [{"text": {"content": "..."}}]}`
- **Select:** `{"select": {"name": "Option"}}`
- **Multi-select:** `{"multi_select": [{"name": "A"}, {"name": "B"}]}`
- **Date:** `{"date": {"start": "2026-01-15", "end": "2026-01-16"}}`
- **Checkbox:** `{"checkbox": true}`
- **Number:** `{"number": 42}`
- **URL:** `{"url": "https://..."}`
- **Email:** `{"email": "user@example.com"}`
- **Relation:** `{"relation": [{"id": "page_id"}]}`

## API Version 2025-09-03 — Databases vs Data Sources

- **Databases became data sources.** Use `/data_sources/` endpoints for queries and retrieval.
- **Two IDs per database:** `database_id` and `data_source_id`.
  - `database_id` when creating pages: `parent: {"database_id": "..."}`
  - `data_source_id` when querying: `POST /v1/data_sources/{id}/query`
- Search returns databases as `"object": "data_source"` with the `data_source_id` field.

## Notion-Flavored Markdown (used by `/markdown` endpoints)

Standard CommonMark plus XML-like tags for Notion-specific blocks. Use **tabs** for indentation.

**Blocks beyond CommonMark:**
```
<callout icon="🎯" color="blue_bg">
	Ship the MVP by **Friday**.
</callout>

<details color="gray">
<summary>Toggle title</summary>
	Children indented one tab
</details>

<columns>
	<column>Left side</column>
	<column>Right side</column>
</columns>

<table_of_contents color="gray"/>
```

**Inline:**
- Mentions: `<mention-user url="..."/>`, `<mention-page url="...">Title</mention-page>`, `<mention-date start="2026-05-15"/>`
- Underline: `<span underline="true">text</span>`
- Color: `<span color="blue">text</span>` or block-level `{color="blue"}` on the first line
- Math: inline `$x^2$`, block `$$ ... $$`
- Citations: `[^https://example.com]`

**Colors:** `gray brown orange yellow green blue purple pink red`, plus `*_bg` variants for backgrounds.

Headings 5/6 collapse to H4. Multiple `>` lines render as separate quote blocks — use `<br>` inside a single `>` for multi-line quotes.

## Choosing the Right Path

| Task | mac / Linux | Windows |
|---|---|---|
| Read/write pages, search, query databases | `ntn api ...` | curl |
| Read a page for an agent to summarize | `ntn api v1/pages/{id}/markdown` | curl `/markdown` endpoint |
| Upload a file | `ntn files create < file` | 3-step HTTP flow |
| One-off API exploration | `ntn api ...` | curl |
| Build a sync / webhook / agent tool hosted by Notion | `ntn workers ...` | WSL2 + `ntn workers ...` |

## Notes

- Page/database IDs are UUIDs (with or without dashes — both accepted).
- Rate limit: ~3 requests/second average. The CLI doesn't bypass this.
- The API cannot set database **view** filters — that's UI-only.
- Use `"is_inline": true` when creating data sources to embed them in a page.
- Always pass `-s` to curl to suppress progress bars (cleaner agent output).
- Pipe JSON through `jq` when reading: `... | jq '.results[0].properties'`.
- Notion also ships an MCP server now (`Notion MCP`, ~91% more token-efficient on DB ops than the previous version) — wire it via Hermes' MCP support if you want streaming Notion access from inside a session, but the paths above are enough for most one-shot tasks.

## Detail references
- `references/path-b-http-curl-cross-platform-default-on-w.md` — Path B — HTTP + curl (cross-platform, default on Windows)
- `references/notion-workers-advanced-requires-ntn.md` — Notion Workers (advanced, requires `ntn`)
- `references/path-a-ntn-cli-preferred-macos-linux.md` — Path A — `ntn` CLI (preferred, macOS / Linux)
- `references/block-types.md` — berkas pendukung skill ini

## Alur kerja

1. Pastikan `NOTION_API_KEY` ada dan halaman/database target sudah di-share ke integration (kalau tidak: 404).
2. Pilih jalur: `ntn` bila terpasang (mac/Linux), curl + header `Notion-Version: 2025-09-03` sebagai fallback.
3. Search untuk mendapatkan `data_source_id` (bukan `database_id`) sebelum query.
4. Query data source / baca blok; untuk ringkasan pakai endpoint `/markdown`.
5. Tulis halaman: `parent` pakai `database_id` untuk data source, properti sesuai tipe.
6. Verifikasi dengan GET ulang halaman/blok; cek status HTTP dan jumlah hasil, bukan mengandaikan sukses.

## Perintah nyata

```bash
export NOTION_API_TOKEN=$NOTION_API_KEY NOTION_KEYRING=0
ntn --version
ntn api v1/search --body '{"filter":{"value":"data_source","object":"database"}}' \
  | jq -r '.results[] | [.id, .title[0].plain_text] | @tsv'
ntn api v1/data_sources/<DATA_SOURCE_ID>/query --body '{"page_size":5}' | jq -r '.results[].id'
ntn api v1/pages/<PAGE_ID>/markdown | head -40
curl -s -X POST https://api.notion.com/v1/search \
  -H "Authorization: Bearer $NOTION_API_KEY" -H "Notion-Version: 2025-09-03" \
  -H "Content-Type: application/json" \
  -d '{"filter":{"value":"data_source","object":"database"}}' | jq -r '.results[].id'
```

## Jebakan

Daftar lengkap ada di bagian Notes dan `references/`; yang paling sering kena:

- 404 padahal halaman ada: halaman belum di-Connect ke integration (menu `...` -> `Connect to`).
- `database_id` untuk membuat halaman, `data_source_id` untuk query; tertukar = 404/400.
- Versi API wajib (`2025-09-03`); search mengembalikan database sebagai `"object": "data_source"`.
- Rate limit ~3 req/detik; CLI tidak menaikkannya. Batching/backoff sendiri.
- Markdown Notion memakai TAB untuk indentasi, bukan spasi; heading 5/6 runtuh jadi H4.
- Beberapa baris `>` jadi kutip terpisah; pakai `<br>` di dalam satu `>`.
- Filter view database tidak bisa di-set lewat API (UI-only).
- `--cover-image`-style flag yang diabaikan diam-diam bukan bukti fitur jalan: cek respons.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://developers.notion.com/reference/intro — autentikasi, versi API, bentuk request
- https://developers.notion.com/docs/working-with-databases — database vs data source
- https://developers.notion.com/workers — Notion Workers (butuh `ntn`)
- https://ntn.dev — CLI resmi Notion (`ntn`)
