---
name: mise-configurator
description: "Use when writing mise.toml for tool versions."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [mise, tool-versions, ci, devcontainer, runtime]
triggers:
  - "create or update mise.toml"
  - "migrate .tool-versions or asdf to mise"
  - "pin node python go versions in CI with mise"
dependencies: [mise]
metadata:
  hermes:
    category: software-development
---

# Mise configurator

## When to use

- Membuat atau memperbarui `mise.toml` untuk proyek Node.js, Python, Go, Rust, Java, Bun, Terraform, atau campuran.
- Menstandarkan versi runtime di tim/monorepo dan menyamakan dev dengan CI.
- Migrasi dari `.tool-versions`, `asdf`, `nvm`, atau `pyenv`.

**Bukan untuk:** memasang paket sistem (apt/brew), mengatur container image (Dockerfile), atau menggantikan lockfile bahasa (pnpm-lock, poetry.lock).

## Langkah kerja

1. Deteksi konteks proyek: `package.json`, `pnpm-lock.yaml`, `pyproject.toml`, `requirements.txt`, `go.mod`, `Cargo.toml`, `.tool-versions`, `Dockerfile`, workflow CI. Catat versi yang sudah dipatok.
2. Tulis `mise.toml` di root dengan `[tools]` (versi konkret), opsional `[env]` dan `[tasks.<nama>]`. Jangan memakai `latest` di konfigurasi produksi bersama.
3. Tambahkan bootstrap: `mise trust` lalu `mise install`; cek hasil dengan `mise ls --current` dan `mise config`.
4. Buat lockfile untuk CI: `mise lock --platform linux-x64,linux-arm64,macos-arm64`, lalu CI memakai `mise install --locked`.
5. Integrasikan CI: `jdx/mise-action@v5` (default memasang alat dari `mise.toml`, menambah shim ke PATH, mengekspor env) atau `mise generate github-action --task ci --write` untuk workflow task.
6. Jalankan task dengan `mise run <task>` atau `mise exec -- <cmd>`; di CI tidak perlu aktivasi shell.

## Contoh

```toml
[tools]
node = "22.11.0"
pnpm = "9.15.0"

[env]
NODE_ENV = "development"

[tasks.ci]
run = "pnpm install --frozen-lockfile && pnpm test"
```

```yaml
# .github/workflows/test.yml
steps:
  - uses: actions/checkout@v4
  - uses: jdx/mise-action@v5
  - run: mise run ci
```

```toml
# Python
[tools]
python = "3.12.7"
poetry = "1.8.4"
```

## Edge case

- Urutan pembacaan: `/etc/mise` → `~/.config/mise` → setiap induk direktori hingga direktori kerja → `config.override.toml`; `mise.local.toml` dan berkas lebih dalam menimpa yang di atas.
- Tool cache yang dipulihkan dianggap tepercaya apa adanya; `mise.lock` tidak memverifikasi isi cache. Verifikasi ulang bila integritas penting.
- `mise trust` diperlukan untuk konfigurasi proyek yang belum tepercaya; jangan melewatinya di CI tanpa alasan.
- `--locked` gagal jika suatu tool tidak punya entri lockfile — tambahkan platform runner yang dipakai.
- `mise-action` memberi token GitHub saat instalasi tetapi tidak mengekspornya ke step berikutnya.
- Token untuk PR upgrade otomatis: `GITHUB_TOKEN` tidak memicu workflow pada PR; pakai GitHub App token/PAT.

## Guardrail

- Jangan menaruh kredensial di `mise.toml`; gunakan `[env]` dengan referensi atau secret CI.
- Jangan memaksakan satu versi patch tanpa persetujuan proyek; ikuti versi yang sudah ada lebih dulu.
- Jangan membuat lockfile platform yang tidak dipakai runner.

## Kriteria selesai

- `mise install` (atau `mise install --locked`) sukses dan `mise ls --current` menunjukkan versi yang dimaksud.
- `mise run <task>` berjalan lokal dan di CI dengan konfigurasi yang sama.
- `mise lock` tersimpan dan mencakup platform runner.

## Sumber

- https://mise.jdx.dev/configuration.html — `[tools]`, `[env]`, `[tasks]`, urutan penggabungan config.
- https://github.com/jdx/mise/blob/main/docs/continuous-integration.md — `mise lock`, `--locked`, `jdx/mise-action@v5`.
- https://mise.jdx.dev/cli/generate/github-action.html — `mise generate github-action` dan flag `--task`, `--write`, `--upgrade-pr`.
