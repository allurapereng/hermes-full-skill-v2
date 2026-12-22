---
name: codegraph-mcp
description: 'Use when navigating a codebase via CodeGraph MCP.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [tools, mcp, codegraph, code-intelligence]
triggers:
  - codegraph
  - codegraph init
  - symbol search
  - call path
dependencies:
  - codegraph-cli
  - mcp
metadata:
  hermes:
    category: tools
---

# CodeGraph MCP — peta simbol & call path

CodeGraph membangun graf simbol (fungsi, kelas, import, panggilan) dari repo lalu
mengeksposnya sebagai MCP tool dan CLI. Agen bisa bertanya "siapa memanggil X",
"apa yang terdampak perubahan ini", atau "kode relevan untuk task ini" tanpa membaca
puluhan file satu per satu.

## When to use

- Repo besar dan butuh orientasi cepat: cari definisi, pemanggil, kallee, import cycle.
- Akan mengubah satu simbol dan perlu tahu file tes/consumer yang terdampak (`affected`, `impact`).
- Butuh konteks terkurasi untuk sebuah task, bukan dump isi repo.
- MCP server codegraph sudah terpasang di Hermes dan ingin dipakai lewat tool.

Bukan untuk: repo satu file kecil (baca langsung lebih cepat), mencari teks mentah di
dalam string/komentar (pakai `search_files`/`rg`), atau analisis runtime/performa.

## Langkah kerja

1. Pasang CLI (bila belum): `codegraph install` (interaktif) atau jalankan binary yang
   tersedia di `/opt/codegraph` pada VPS ini; cek `codegraph version`.
2. Inisialisasi proyek: `codegraph init /path/repo` (atau di direktori aktif: `codegraph init .`).
3. Perbarui setelah perubahan: `codegraph sync .` (inkremental) atau `codegraph index .` (bangun ulang).
4. Cek status: `codegraph status . --json`; pastikan file terindeks masuk akal.
5. Query lewat CLI saat debugging:
   ```bash
   codegraph query "parse_config" --kind function --limit 10
   codegraph explore "bagaimana config dimuat"
   codegraph callers parse_config --limit 20
   codegraph impact parse_config --depth 2
   codegraph affected src/config.py
   ```
6. Untuk agen, pakai MCP: daftarkan server di config Hermes
   (`mcp_servers.codegraph: {command: /usr/local/bin/codegraph, args: [mcp]}`), lalu
   panggil tool `codegraph_explore` / `codegraph_node` / `codegraph_context`.
7. Baca output; konfirmasi file:baris dengan `read_file` sebelum mengubah kode.

## Contoh

```bash
# orientasi repo baru
codegraph init . && codegraph status . --json | jq '{files, nodes, edges}'
# sebelum refactor: siapa yang terdampak
codegraph callers load_config
codegraph affected src/config.py
# konteks untuk task
codegraph context "tambah rate limit di endpoint /v1/chat"
```

## Edge case

- **Index pertama lambat** (~40 dtk untuk repo besar): jangan jalankan berulang; tunggu `status`.
- **Lock file tertinggal** (proses mati saat indexing): `codegraph unlock .` lalu `sync`.
- **Hasil kosong padahal simbol ada**: file belum terindeks (cek `.gitignore`/exclude) atau
  query salah kind; coba `codegraph files` dan `query` tanpa `--kind`.
- **Monorepo dengan symlink/vendor**: index bisa membengkak; buang folder generated dari
  config ignore, lalu `index --force`.
- **MCP tool tidak muncul**: server gagal start — jalankan `codegraph mcp` manual untuk
  melihat error; cek path absolute binary dan bahwa `init` sudah dilakukan di repo itu.
- **Daemon ganda**: `codegraph daemon` untuk melihat/menghentikan; satu daemon per repo cukup.
- **Hasil `explore` terlalu besar**: kurangi dengan `--max-nodes`/`--no-code` pada `context`.

## Guardrail

- Jangan menganggap graf sebagai kebenaran mutlak untuk kode dinamis (reflection, eval,
  dependency injection) — verifikasi dengan membaca file.
- Jangan commit indeks/database codegraph ke repo; masukkan ke `.gitignore`.
- Jangan indexing seluruh home directory; batasi ke repo target (biaya waktu & disk).
- Jangan pakai hasil `affected` sebagai satu-satunya dasar "aman di-merge"; tetap jalankan tes.

## Kriteria selesai

- [ ] `codegraph status` menunjukkan repo terindeks dan jumlah file wajar.
- [ ] Query simbol mengembalikan file:baris yang cocok dengan `read_file`.
- [ ] `callers`/`affected` untuk simbol target sudah diperiksa sebelum perubahan.
- [ ] MCP server merespons (bila dipakai) dan tool mengembalikan output, bukan error.

## Sumber

- https://colbymchenry.github.io/codegraph/getting-started/introduction/
- https://colbymchenry.github.io/codegraph/reference/cli/
- https://colbymchenry.github.io/codegraph/reference/mcp-server/
- https://github.com/colbymchenry/codegraph/
