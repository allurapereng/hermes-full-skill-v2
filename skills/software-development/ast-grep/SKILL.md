---
name: ast-grep
description: "Use when searching or rewriting code by AST shape."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# ast-grep

`ast-grep` (binary also named `sg`) is an **AST-aware search and rewrite tool** across 25 languages. It treats your pattern as code, parses it the same way it parses your project, and matches structurally. It is the right tool whenever your question depends on **code shape** rather than text bytes.

This skill ships a Python wrapper at `scripts/ast_grep_helper.py` and platform install scripts at `install.sh` (POSIX) and `install.ps1` (Windows). The helper adds offline pattern validation, the two-pass write trick, and binary auto-resolution. Use it as your default entry point.

Upstream source: vendored from [code-yeongyu/ast-grep-skill](https://github.com/code-yeongyu/ast-grep-skill) (MIT), as shipped in oh-my-openagent's shared-skills bundle.
## Pemicu (When to Use)

- Perlu cari **bentuk kode**, bukan byte: semua panggilan `foo($X, $Y)`, `try` yang menelan `except`, `if` tanpa `else`.
- Menulis **codemod** lintas berkas (ganti API, migrasi idiom) — ingin hitungan berkas terdampak, bukan tebak-tebak regex.
- Butuh **YAML rule** yang bisa diulang di CI (`sg scan`) dengan `fix:`, atau diuji dengan snapshot (`sg test`).

**Bukan untuk:** cari teks/regex biasa -> grep/rg; analisis runtime atau tipe -> tsc/tes; refactor manual satu berkas -> edit biasa.

## Alur kerja

1. Pastikan biner ada: `python3 scripts/ast_grep_helper.py doctor`; kalau belum, `bash scripts/install.sh` (POSIX) atau `python3 scripts/ast_grep_helper.py install`.
2. Validasi pola secara offline dulu (`validate`) lalu `search` untuk memastikan jumlah match masuk akal sebelum menulis ulang apa pun.
3. Rewrite selalu two-pass: `replace` tanpa `--apply` = dry-run; baca ringkasan jumlah match + berkas + lokasi; baru `--apply`.
4. Setelah `--apply` di repo git, periksa `git diff --stat` lalu `git diff` pada berkas terbesar sebelum commit.
5. Untuk aturan berulang: tulis YAML di `rules/`, jalankan `scan`, tambah `sg test`, set `sgconfig.yml` (`ruleDirs`).
6. Lapor jumlah berkas terdampak + contoh sebelum/sesudah; sebut pola yang sama sekali tidak match.

## Perintah nyata

```bash
bash scripts/install.sh
python3 scripts/ast_grep_helper.py doctor
python3 scripts/ast_grep_helper.py langs
python3 scripts/ast_grep_helper.py search 'console.log($ARG)' --lang javascript .
python3 scripts/ast_grep_helper.py replace 'console.log($ARG)' '' --lang javascript .
python3 scripts/ast_grep_helper.py replace 'console.log($ARG)' '' --lang javascript . --apply
python3 scripts/ast_grep_helper.py scan --config sgconfig.yml
python3 scripts/ast_grep_helper.py test
python3 scripts/ast_grep_helper.py new rule my-rule --lang python
git diff --stat
```

## Jebakan

- **`sg` di Debian/Ubuntu adalah milik shadow-utils** (`Usage: sg group [...]`), bukan ast-grep. `which sg` menipu; cek `sg --version`. Pakai biner `ast-grep`, helper (auto-resolve + cache di `bin/`), atau set `OMO_AST_GREP_SG_PATH`.
- Di mesin ini `doctor` melaporkan **ast-grep binary: NOT FOUND** — jangan menjanjikan `sg run` jalan sebelum `install.sh` berhasil.
- Pola yang tidak bisa diparse sebagai bahasa target menghasilkan **0 match tanpa error**; cek `--lang` dan bentuk sintaksnya.
- Meta-variabel salah: `$A` = satu node, `$$$ARGS` = nol atau lebih node; `$A` di posisi daftar tidak menangkap sisa argumen.
- Rewrite tanpa dry-run = blast radius tak terukur; helper sengaja default dry-run, jangan dilewati dengan `--apply` langsung.
- Menjalankan `sg` global di direktori besar tanpa path bisa menyentuh build/vendor; batasi path dan tambah `--globs`.


---

## Always run dry-run first when rewriting

A bad pattern silently rewrites the wrong thing. The helper's `replace` defaults to dry-run for this reason. The flow is:

1. Search to confirm matches: `helper search '<pattern>' --lang X .`
2. Dry-run rewrite: `helper replace '<pattern>' '<rewrite>' --lang X .` (no `--apply`)
3. Inspect the dry-run summary: number of matches, files affected, the per-location preview.
4. If wrong: refine pattern, go back to step 1.
5. If right: `helper replace '<pattern>' '<rewrite>' --lang X . --apply`.

Never apply a rewrite that you have not first dry-run. After an `--apply` in a git repo, review with `git diff --stat` before committing.

---

## When to use YAML rules vs inline `-p` patterns

**Use inline `-p`** when:
- One-off ad-hoc query.
- The pattern is simple (no constraints, no fix template).
- You're exploring.

**Use YAML rules** (file under `rules/`, run via `sg scan`) when:
- The pattern is reused (lint rule, codemod that runs in CI).
- You need `constraints`, `transform`, complex `inside`/`has`, or composite logic.
- You want auto-fix (`fix:` field).
- You want to test the rule (snapshot tests via `sg test`).

The full YAML rule schema is in `references/yaml-rules.md`. Project setup (`sgconfig.yml`, `ruleDirs`, `utilDirs`) is in `references/sgconfig.md`.

---


## Output discipline

- `sg run --json=compact` produces an array of match objects: `{ file, range: {start, end}, text, replacement?, lines, language, ... }`.
- Without `--json`, `sg` produces human-readable colored output suitable for terminals.
- The helper's default output is human-readable (file:line:column + match preview). Pass `--json-out` for raw JSON.
- The helper's `replace` always summarizes: number of matches, number of files, per-location preview.

When summarizing for the user, **always include the count of files affected**, not just the count of matches. Users care about blast radius.

---

## Required reading (in order of priority)

1. `references/patterns.md` — meta-variables, naming rules, strictness levels. Read when you're unsure why a pattern doesn't match.
2. `references/pitfalls.md` — the failure-mode field guide. Read when 0 matches surprises you.
3. `references/recipes.md` — copy-paste patterns by language. Read first when you start a new task.
4. `references/cli.md` — `sg run`, `sg scan`, `sg test`, `sg new`, `sg lsp`. Read when the helper isn't enough.
5. `references/yaml-rules.md` — YAML rule schema. Read when you outgrow inline patterns.
6. `references/sgconfig.md` — project-level configuration. Read when you set up `sg scan` for a real project.
7. `references/install.md` — per-OS install methods. Read only if `install.sh` / `install.ps1` fail.

---

## Detail references
- `references/the-helper-script-scripts-ast-grep-helper-py.md` — The helper script — `scripts/ast_grep_helper.py`

> Skrip pemasang ada di `scripts/install.sh`.

## Verifikasi

- Jalankan `scripts/ast_grep_helper.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan lanjutan

- `references/three-things-the-agent-must-internalize.md`
- `references/when-to-use-this-skill.md`
- `references/invariants-do-not-break.md`
- `references/direct-sg-use-when-the-helper-isn-t-enough.md`
- `references/when-sg-returns-0-matches-but-you-know-the-c.md`
- `references/decision-tree-what-to-use-when.md`

## Sumber

- https://ast-grep.github.io/guide/quick-start.html — pola, `sg run`, meta-variabel
- https://ast-grep.github.io/reference/yaml.html — skema rule YAML, `fix`, `constraints`
- https://ast-grep.github.io/reference/cli.html — `sg run/scan/test/new` dan flag
- https://github.com/ast-grep/ast-grep — rilis biner dan catatan versi
