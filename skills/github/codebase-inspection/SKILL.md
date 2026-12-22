---
name: codebase-inspection
description: 'Use when counting LOC and language mix with pygount.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: github
---

# Codebase Inspection with pygount

Analyze repositories for lines of code, language breakdown, file counts, and code-vs-comment ratios using `pygount`.

## When to Use

- Pengguna bertanya **LOC (lines of code)** sebuah repo, komposisi bahasa, atau ukuran codebase ("how big is this repo").
- Butuh rasio **code vs comment** per bahasa atau daftar file terbesar untuk audit/estimasi.
- Ingin output JSON yang bisa diproses untuk laporan ukuran repo.
- Membandingkan ukuran beberapa repo/kategori dalam satu tabel.
- Bukan untuk: analisis kompleksitas/security (pakai `skill-sentinel` atau tool SAST), hitung baris Git history (`git log --stat`), atau analisis spesifik AST (pakai `ast-grep`).

## Alur kerja

1. Pastikan `pygount` terpasang dan versi tercetak.
2. Masuk ke root repo; pilih daftar `--folders-to-skip` sesuai jenis proyek.
3. Jalankan `--format=summary` untuk gambaran bahasa; jangan memindai `.git`/`node_modules`/`venv`.
4. Bila butuh bahasa tertentu, pakai `--suffix=py,yaml,yml`; bila butuh per file, pakai format default + sort.
5. Untuk pipeline, pakai `--format=json` dan baca field yang relevan; jangan mem-parse tabel summary.
6. Laporkan angka + daftar folder yang dikecualikan agar hasil bisa direproduksi.

## Prerequisites

```bash
pip install --break-system-packages pygount 2>/dev/null || pip install pygount
pygount --version
```

## 1. Basic Summary (Most Common)

Get a full language breakdown with file counts, code lines, and comment lines:

```bash
cd /path/to/repo
pygount --format=summary \
  --folders-to-skip=".git,node_modules,venv,.venv,__pycache__,.cache,dist,build,.next,.tox,.eggs,*.egg-info" \
  .
```

**IMPORTANT:** Always use `--folders-to-skip` to exclude dependency/build directories, otherwise pygount will crawl them and take a very long time or hang.

## 2. Common Folder Exclusions

Adjust based on the project type:

```bash
# Python projects
--folders-to-skip=".git,venv,.venv,__pycache__,.cache,dist,build,.tox,.eggs,.mypy_cache"

# JavaScript/TypeScript projects
--folders-to-skip=".git,node_modules,dist,build,.next,.cache,.turbo,coverage"

# General catch-all
--folders-to-skip=".git,node_modules,venv,.venv,__pycache__,.cache,dist,build,.next,.tox,vendor,third_party"
```

## 3. Filter by Specific Language

```bash
# Only count Python files
pygount --suffix=py --format=summary .

# Only count Python and YAML
pygount --suffix=py,yaml,yml --format=summary .
```

## 4. Detailed File-by-File Output

```bash
# Default format shows per-file breakdown
pygount --folders-to-skip=".git,node_modules,venv" .

# Sort by code lines (pipe through sort)
pygount --folders-to-skip=".git,node_modules,venv" . | sort -t$'\t' -k1 -nr | head -20
```

## 5. Output Formats

```bash
# Summary table (default recommendation)
pygount --format=summary .

# JSON output for programmatic use
pygount --format=json .

# Pipe-friendly: Language, file count, code, docs, empty, string
pygount --format=summary . 2>/dev/null
```

## 6. Interpreting Results

The summary table columns:
- **Language** — detected programming language
- **Files** — number of files of that language
- **Code** — lines of actual code (executable/declarative)
- **Comment** — lines that are comments or documentation
- **%** — percentage of total

Special pseudo-languages:
- `__empty__` — empty files
- `__binary__` — binary files (images, compiled, etc.)
- `__generated__` — auto-generated files (detected heuristically)
- `__duplicate__` — files with identical content
- `__unknown__` — unrecognized file types

## Perintah nyata (verifikasi cepat)

```bash
# Cek jumlah file sumber vs yang dihitung (harus masuk akal)
find . -type f -name '*.py' -not -path './.git/*' -not -path './venv/*' | wc -l
pygount --suffix=py --format=summary .

# Simpan JSON lalu ambil total per bahasa dengan python
pygount --format=json --folders-to-skip=".git,node_modules,venv" . > /tmp/loc.json
python3 - <<'PY'
import json
d = json.load(open("/tmp/loc.json"))
print(type(d).__name__, len(d) if isinstance(d, (list, dict)) else "?")
PY
```

## Pitfalls

1. **Always exclude .git, node_modules, venv** — without `--folders-to-skip`, pygount will crawl everything and may take minutes or hang on large dependency trees.
2. **Markdown shows 0 code lines** — pygount classifies all Markdown content as comments, not code. This is expected behavior.
3. **JSON files show low code counts** — pygount may count JSON lines conservatively. For accurate JSON line counts, use `wc -l` directly.
4. **Large monorepos** — for very large repos, consider using `--suffix` to target specific languages rather than scanning everything.
5. **Glob di daftar skip** — pola seperti `*.egg-info` harus dikutip agar shell tidak mengekspansinya sebelum pygount melihatnya.
6. **Jangan membandingkan dua repo tanpa daftar skip yang sama** — angka tidak sebanding.

## Detail references
- `references/merged-software-development-codebase-inspection.md` — isi dari kategori `software-development/codebase-inspection` yang digabung

## Verifikasi

- `pygount --version` exit 0; summary 2× berturut-turut memberi angka sama untuk repo yang sama.
- Bandingkan jumlah file satu bahasa dengan `find ... | wc -l`; selisih harus bisa dijelaskan (binary/generated/empty).
- Uji dengan `--suffix=tidakada`; harus menampilkan nol, bukan angka karangan.
- Klaim selesai hanya setelah keluaran nyata diperiksa.

## Sumber

- https://pypi.org/project/pygount/ — versi terbaru, dependensi, dan deskripsi paket.
- https://github.com/roskakori/pygount — panduan opsi, format output, dan perilaku klasifikasi.
- https://pygments.org/ — lexer yang dipakai pygount untuk mendeteksi bahasa.
