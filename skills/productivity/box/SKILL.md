---
name: box
description: "Use when working with Box files, folders, and sharing."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: productivity
tags: [box, cloud-storage, cli, collaboration, box-ai]
triggers:
  - "upload this file to Box"
  - "search Box for a document"
  - "share a Box folder"
dependencies: [box]
---

# Box

Box sebagai filesystem cloud: unggah, versi, pindah, cari, metadata, kolaborasi, dan Box AI.
Jalankan lewat `terminal` dengan Box CLI; saat CLI kurang satu operasi, pakai `box request`.

## When to use

- Mengunggah/mengunduh/mengelola file dan folder Box, atau menautkan item untuk dibagikan.
- Mencari isi Box, metadata, atau bertanya tentang dokumen di Box.
- Memproses folder Box dalam jumlah besar tanpa mengunduh semuanya.
- Membuat integrasi/aplikasi Box (SDK, webhook, Events API).

Bukan untuk: penyimpanan lokal, Google Drive, atau SharePoint. Untuk berkas kerja agen biasa,
pakai filesystem lokal.

## Langkah kerja

1. **Cek identitas & auth**: `box users:get --json` (atau `box whoami`); pastikan actor benar
   sebelum mendiagnosis file "hilang".
2. **Inventaris dulu**: `box folders:items <id> --limit 100 --json --fields type,id,name`;
   prefer ID daripada path. Cari: `box search "<query>" --type file --json`.
3. **Operasi**: unggah `box files:upload <path> --parent-id <id>`, buat folder
   `box folders:create <name> --parent-id <id>`, versi baru `box files:upload --file-id <id>`.
4. **Butuh endpoint lain**: `box request /path -X GET --query "k=v" --json` (flag: `-X`, `--query`,
   `--body`, `-H`, `--as-user`, `--fields`, `--json`, `--bulk-file-path`).
5. **Batch**: pakai `--bulk-file-path` CSV/JSON atau `box request`; mutasi berurutan (serial),
   jangan paralel agar progres jelas.
6. **Verifikasi**: baca balik item (ID, name, parent, size) dan bandingkan; untuk batch laporkan
   folder sumber/tujuan + pengecualian.
7. **Lapor**: tiap item dengan ID + link `https://app.box.com/file/<ID>` /
   `/folder/<ID>` / `/hubs/<ID>`.

## Contoh

```bash
box users:get --json | jq '.id, .login'
box folders:items 0 --limit 50 --json --fields type,id,name
box files:upload ./laporan.pdf --parent-id 123456789 --json
box request /folders/123456789/items --query "limit=5" --json

# shared link: hanya setelah konfirmasi user
box shared-links:create file 987654321 --access open --json
```

## Edge case

- **429**: Box memakai `Retry-After`; backoff eksponensial, jangan hammer. Batas umum ~1.000
  panggilan/menit per user; endpoint tertentu berbeda; ada juga batas lisensi bulanan.
- **File "tidak ada"**: cek actor (`--as-user`), cek parent, cek trash; jangan langsung buat ulang.
- **`box request` dengan body**: `--body '{"..."}'` atau `--body @file.json`; escape kutip dengan benar.
- **Shared link**: `can_edit` hanya untuk file dan bisa dilarang admin; link "open" mengubah akses.
- **Box AI**: jawaban bergantung izin aktor; file yang tidak terlihat actor tidak akan terbaca.
- **Nama file duplikat**: Box mengizinkan nama sama di satu folder — bedakan dengan ID.

## Guardrail

- Minta konfirmasi sebelum delete, ubah collaboration/shared link/izin, ganti identitas, atau
  mutasi batch besar; sebutkan id, nama, dan dampak.
- Jangan membuat shared link hanya untuk navigation.
- Jangan menaruh secret/token di chat, output, source control, atau log.
- Jangan memakai path bila ID tersedia; path bisa ambigu.

## Kriteria selesai

- [ ] Actor terverifikasi sebelum perubahan.
- [ ] Mutasi dibaca balik dan cocok (ID, nama, parent).
- [ ] Batch: link sumber/tujuan + daftar pengecualian dilaporkan.
- [ ] Shared link/izin hanya dibuat setelah konfirmasi.

## Sumber

- https://raw.githubusercontent.com/box/boxcli/HEAD/docs/request.md — flag `box request` (`--query`, `--body`, `-H`, `--as-user`, `--bulk-file-path`).
- https://developer.box.com/guides/api-calls/permissions-and-errors/rate-limits — batas per user (~1.000/menit), QoS, lisensi.
- https://developer.box.com/guides/shared-links/permissions — `can_preview`, `can_download`, `can_edit`.

## Referensi

- `references/cli-guide.md`, `references/rest-api.md`, `references/content-workflows.md`, `references/search-and-ai.md`
- `references/bulk-operations.md`, `references/hubs.md`, `references/webhooks-and-events.md`
- `references/troubleshooting.md`, `references/sdk-development.md`, `references/oauth-setup.md`
