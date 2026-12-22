---
name: research-hub
description: "Use when operating Zotero, Obsidian and NotebookLM."
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [research, research-hub, zotero, obsidian, notebooklm, cli, mcp]
triggers: ["research-hub", "find papers and organize my literature review", "ingest sources into Obsidian notes", "upload sources to NotebookLM", "research vault maintenance"]
dependencies: [research-hub]
metadata:
  hermes:
    category: research
---

# research-hub

Workspace riset lokal Stage 1–2 yang bisa dioperasikan agen: menghubungkan
**host-native AI discovery & reading** (Claude Code, Codex, Gemini CLI) dengan
**Zotero**, **Obsidian**, dan **NotebookLM** lewat CLI, MCP, REST, dan dashboard.
Tetap berguna bila user hanya punya dua dari tiga alat; riset native-only tidak
butuh Hub, `doctor`, akun integrasi, atau dashboard. Kebijakan bahasa: jawab dalam
bahasa user, tetapi catatan/metadata riset ditulis dalam bahasa Inggris kecuali
user minta lain.

## When to use

- User minta mencari makalah, menelan sumber, atau mengatur literature review.
- User ingin membuat catatan riset Obsidian dari pustaka Zotero.
- User ingin upload sumber ke NotebookLM atau membuat brief AI.
- "research-hub" disebut; butuh klaster/registry atau pemeliharaan vault riset.
- Setup/integrasi MCP untuk Claude Code, Cursor, Codex, Antigravity, atau Claude Desktop.

**Bukan untuk:** audit pustaka Zotero read-only (`zotero-library-curator`);
merancang pertanyaan riset (`research-design-helper`); meringkas satu makalah
(`paper-summarize`); menulis manuskrip (`academic-writing-skills`); edit catatan
harian Obsidian non-riset (`obsidian`); memilih delegate multi-agen
(`research-hub-multi-ai`).

## Langkah kerja

1. **Pilih jalur sesuai milik user:**

   | User punya | Jalur |
   |---|---|
   | Zotero + Obsidian + NotebookLM | `research-hub auto "topic"` |
   | Zotero + Obsidian | cari/tambah/backfill paper, tulis catatan Markdown, `--no-nlm` |
   | Obsidian + NotebookLM | `import-folder`, dashboard, bundle/upload/generate |
   | Zotero + NotebookLM | seleksi paper dari Zotero + operasi NotebookLM |
   | Belum ada akun | `research-hub open --demo` |

2. **Mulai dari perintah aman.** `open --demo` membuat `~/research-hub-workspace`
   berisi proyek contoh offline; data sampel bukan hasil riset user.
   ```bash
   research-hub open --demo
   research-hub setup
   research-hub auto "topic" --no-nlm
   research-hub doctor --autofix
   ```
   File lokal tanpa Zotero:
   ```bash
   research-hub setup --persona analyst
   research-hub import-folder ./papers --cluster my-local-review
   ```
3. **Integrasi host.** MCP: `research-hub install --mcp --platform <host>` (host:
   `claude-desktop`, `claude-code`, `cursor`, `antigravity`, `codex`; tambah
   `--dry-run` untuk melihat konfigurasi). Manual:
   `{"mcpServers":{"research-hub":{"command":"research-hub-mcp","args":["--root","/path/workspace"]}}}`.
   `research-hub serve` adalah server HTTP lama; `research-hub-mcp` jalur MCP resmi.
4. **Pilih track Stage 1 bila user belum menyebut.** Tanyakan Track A / B / C dan
   kategori dokumen sebelum discovery luas (pilihan mengubah jalur pencarian, rentang
   waktu, dan penanganan karya tanpa DOI/ISBN):
   - **Track A — Classic & Bedrock (`classic-bedrock`)**: teori fondasional, buku/
     monograf, review penentu lapangan; backward citation chasing; tanpa penalti
     kebaruan.
   - **Track B — Frontier & Recent (`frontier-recent`)**: karya empiris/metodologis
     terbaru, preprint, benchmark; forward citation chasing + jalur kontrarian.
   - **Track C — Dual-Track Canon + Frontier (`balanced-dual`)**: kuota terpisah untuk
     A dan B agar preprint cepat tidak menenggelamkan klasik.

   Di CLI, ranking ini tersedia sebagai `research-hub search --rank-by classic`
   (tanpa penalti kebaruan) dan `--rank-by dual` (interleaving klasik + frontier).
5. **Jaga data user**: previu dampak cascade sebelum menghapus klaster; jangan menimpa
   catatan vault tanpa permintaan eksplisit; verifikasi dengan `research-hub doctor`
   dan keluaran nyata perintah.

## Contoh

```bash
research-hub doctor
research-hub clusters list
research-hub auto "single-cell perturbation" --no-nlm
research-hub zotero backfill --tags --notes       # pratinjau; --apply setelah backup
research-hub summarize --cluster my-review        # pratinjau; --apply untuk menulis
research-hub install --mcp --platform claude-code --dry-run
```

```text
[research-hub] workspace: ~/research-hub-workspace (3 clusters)
  doctor: zotero ok · obsidian vault ok · notebooklm belum dikonfigurasi
  next: research-hub auto "topic" --no-nlm
```

## Edge case

- **Setup/runtime tidak jelas** → `research-hub doctor` dulu, jangan menebak flag.
- **NotebookLM belum dikonfigurasi** → pakai `--no-nlm`; jangan memaksa browser
  automation.
- **Bahan lokal (PDF/DOCX/MD/TXT/URL)** → `import-folder`, bukan Zotero.
- **Literatur DOI/arXiv berat** → jalur Zotero + `zotero backfill`.
- **Hapus klaster** → previu cascade impact dulu; minta persetujuan eksplisit.
- **Dua dari tiga alat** → pakai tabel jalur; tidak semua komponen wajib ada.
- **`research-hub` CLI tidak terpasang** → skill/MCP saja tidak memasang Python CLI
  (`pip install research-hub-pipeline`, saat ini 1.15.0); berhenti dan jelaskan.
- **Riset native-only** → tidak perlu `doctor`, akun, atau dashboard; `research-hub
  open --demo` hanya demo inspeksi.

## Guardrail

- JANGAN menghapus klaster/note tanpa previu dan persetujuan.
- JANGAN menimpa catatan vault milik user.
- JANGAN menelan seluruh disk/menjalankan `auto` pada topik luas tanpa batas biaya.
- JANGAN mengarang DOI, sitasi, receipt, atau metadata; pisahkan lead belum terverifikasi
  dari klaim yang sudah dinilai sumbernya.
- JANGAN mencetak kredensial Zotero/NotebookLM.

## Kriteria selesai

- `research-hub doctor` sehat; klaster/paper yang diproses disebut.
- Perubahan pada vault dapat dijelaskan dan tidak menimpa data user tanpa izin.
- Perintah yang dijalankan dan keluarannya dilaporkan, bukan hanya niat.

## Detail references

- `references/research-protocol.md` — kontrak discovery sebelum pencarian substantif.
- `references/source-claim-audit.md` — audit klaim sebelum sintesis.
- `references/agent-preflight-protocol.md`, `references/runtime-contract-do-this-first.md`.
- `references/core-workflows.md`, `references/cli-workflows.md`,
  `references/stage-taxonomy-crosswalk.md`, `references/native-discovery-export.md`.
- `scripts/render_native_reader.py` — render sumber untuk pembacaan native.

## Sumber

- https://github.com/WenyuChiou/research-hub/blob/master/SKILL.md — deskripsi kanonik,
  tabel jalur, `open --demo`, `install --mcp`, MCP `research-hub-mcp`.
- https://github.com/WenyuChiou/research-hub/blob/master/docs/cli-reference.md —
  `dashboard`, `open --demo`, `serve`, `research-hub-mcp --root`, `install --mcp`.
- https://pypi.org/project/research-hub-pipeline/ — versi 1.15.0 (2026-12-20).
- https://github.com/WenyuChiou/research-hub/blob/master/CHANGELOG.md — `search
  --rank-by classic` (zero recency penalty) dan `--rank-by dual`.
