---
name: siyuan
description: "Use when querying or editing a SiYuan notebook API."
vendor: impor
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [siyuan, notes, api, sql, blocks, knowledge-base]
triggers:
  - "cari atau edit catatan di SiYuan"
  - "SiYuan /api/query/sql, createDocWithMd, appendBlock"
  - "notebook SiYuan: buat dokumen, rename, hapus block"
  - "SiYuan token / SIYUAN_URL"
dependencies: [curl, jq (opsional), SiYuan berjalan, SIYUAN_TOKEN, SIYUAN_URL]
metadata:
  hermes:
    category: productivity
---

# SiYuan Note API

Operasikan knowledge base SiYuan self-hosted lewat kernel API: cari, baca, buat, update,
hapus block dan dokumen. Cukup `curl` + token; MCP server opsional.

## When to use

- Mencari catatan/dokumen di SiYuan atau membaca isi block.
- Membuat notebook/dokumen, append/update/rename/hapus block, set atribut.
- Export dokumen ke Markdown atau menjalankan SQL atas tabel `blocks`.
- Mengatur atau mendiagnosis `SIYUAN_TOKEN`/`SIYUAN_URL`.

**Bukan untuk:** edit file Markdown biasa di disk (pakai `read_file`/`patch`); Obsidian vault
(`obsidian`); Notion (`notion`).

## Prasyarat

1. SiYuan berjalan (desktop/Docker).
2. Token: **Settings > About > API token**; simpan di `${HERMES_HOME:-~/.hermes}/.env`:
   ```
   SIYUAN_TOKEN=...
   SIYUAN_URL=http://127.0.0.1:6806
   ```
   Default URL `http://127.0.0.1:6806`.
3. Semua panggilan **POST + JSON body**; header `Authorization: Token $SIYUAN_TOKEN`.
   Respons: `{"code":0,"msg":"","data":...}` — `code != 0` = error.
4. ID block: `YYYYMMDDHHmmss-xxxxxxx` (14 digit waktu + 7 alnum).

## Endpoint kunci

| Operasi | Endpoint |
|---|---|
| Full-text search | `/api/search/fullTextSearchBlock` |
| SQL | `/api/query/sql` (body `{"stmt": "..."}`; `mode: "readonly"` opsional) |
| Baca block (kramdown) | `/api/block/getBlockKramdown` |
| Baca children | `/api/block/getChildBlocks` |
| HPath dokumen | `/api/filetree/getHPathByID` |
| Atribut block | `/api/attr/getBlockAttrs` / `setBlockAttrs` |
| Notebook | `/api/notebook/lsNotebooks` / `createNotebook` |
| Dokumen | `/api/filetree/listDocsByPath` / `createDocWithMd` / `renameDocByID` / `removeDocByID` |
| Block | `/api/block/appendBlock` / `updateBlock` / `deleteBlock` |
| Export | `/api/export/exportMdContent` |

`createDocWithMd` body: `{"notebook": "<id>", "path": "/folder/judul", "markdown": "..."}` —
`path` wajib diawali `/`, `/` = pemisah hierarki (bukan garis miring literal di judul);
dokumen induk yang belum ada dibuat otomatis.

Tipe block (`type` di SQL): `d` dokumen, `p` paragraf, `h` heading, `l` list, `i` list item,
`c` code, `m` math, `t` tabel, `b` blockquote, `s` super block, `html` HTML.

## Langkah kerja

1. **Cek koneksi**: `curl -s -X POST "$SIYUAN_URL/api/notebook/lsNotebooks" -H "Authorization: Token $SIYUAN_TOKEN" -H 'Content-Type: application/json' -d '{}'` → `code:0`.
2. **Temukan** id dulu: SQL `SELECT id, box, path, hpath, content FROM blocks WHERE type='d' AND content LIKE '%kata%' LIMIT 20` atau `fullTextSearchBlock`. Jangan menebak id.
3. **Baca** dengan endpoint yang cocok: kramdown (`getBlockKramdown`) untuk isi + struktur, children untuk daftar anak.
4. **Tulis** dengan body minimal; setelah menulis, **jika langsung membaca via SQL**, panggil `POST /api/sqlite/flushTransaction` dan tunggu `code:0` — indeks SQL bisa tertinggal dari block-tree.
5. **Verifikasi**: baca balik block/dokumen (`getBlockKramdown` / `getChildBlocks`) dan bandingkan.
6. **Hapus** hanya dengan id yang sudah diverifikasi; `deleteBlock` / `removeDocByID`.

## Contoh

```bash
# SQL baca-saja
curl -s -X POST "$SIYUAN_URL/api/query/sql" \
  -H "Authorization: Token $SIYUAN_TOKEN" -H 'Content-Type: application/json' \
  -d '{"stmt":"SELECT id,type,content FROM blocks WHERE type=\"p\" AND content LIKE \"%weekly%\" LIMIT 10"}' \
  | jq '.data[] | {id, content}'

# buat dokumen
curl -s -X POST "$SIYUAN_URL/api/filetree/createDocWithMd" \
  -H "Authorization: Token $SIYUAN_TOKEN" -H 'Content-Type: application/json' \
  -d '{"notebook":"<notebook-id>","path":"/Inbox/Review 2026-12","markdown":"# Review\n\n- item 1"}'

# append block
curl -s -X POST "$SIYUAN_URL/api/block/appendBlock" \
  -H "Authorization: Token $SIYUAN_TOKEN" -H 'Content-Type: application/json' \
  -d '{"dataType":"markdown","data":"- item 2","parentID":"<block-id>"}'
```

## Edge case

- **GET → gagal**: semua endpoint POST, termasuk baca.
- **Tulis lalu SQL langsung kosong** → flush dulu (`/api/sqlite/flushTransaction`); kramdown bisa sudah terlihat sementara indeks SQL belum.
- **Konten besar** → `LIMIT`, pilih kolom (`id,type,content`), pipa `jq`; jangan `SELECT *` untuk dokumen panjang.
- **`path` tanpa `/` di depan** atau memakai `/` di judul → dokumen masuk lokasi salah.
- **`/api/transactions`** adalah internal (dokumen resmi: tanpa jaminan kompatibilitas) — jangan dijadikan jalur utama.
- **ID tidak cocok pola** → tolak; jangan kirim ke API.
- **Token salah/ kosong** → `code != 0`; cek `.env` dan header `Authorization: Token`.

## Guardrail

- SQL hanya `SELECT` (opsional `mode:"readonly"`); jangan kirim INSERT/UPDATE/DELETE/DROP lewat SQL.
- Hapus/rename massal: tampilkan daftar target + id dan minta konfirmasi.
- Jangan menulis token ke log/output; jangan menempel isi vault sensitif ke chat.

## Kriteria selesai

- [ ] `code:0` untuk setiap panggilan yang dipakai; error dicek sebelum `data`.
- [ ] Id diambil dari pencarian, bukan ditebak; ID lolos pola.
- [ ] Tulisan diverifikasi dengan baca balik (dan flush bila via SQL).
- [ ] Tidak ada statement non-SELECT yang dikirim.

## Sumber

- https://raw.githubusercontent.com/siyuan-note/siyuan/master/docs/API.md
