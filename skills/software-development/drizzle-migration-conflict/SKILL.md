---
name: drizzle-migration-conflict
description: "Use when repairing conflicting Drizzle migration files."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- drizzle
- migrations
- git-conflict
- ci
triggers:
- konflik _journal.json/snapshot.json setelah merge/rebase
- drizzle-kit check gagal
- desain kebijakan CI migrasi
dependencies:
- drizzle-kit
- git
- python3
metadata:
  hermes:
    category: software-development
---

# Drizzle migration conflict

## When to Use

Gunakan skill ini saat artefak migrasi Drizzle bentrok atau gagal check.

- File migrasi, `meta/_journal.json`, atau `snapshot.json` konflik setelah `git pull`, merge, rebase, atau update PR.
- `drizzle-kit check` melaporkan migrasi non-komutatif atau konflik folder migrasi.
- Tim butuh alur perbaikan yang aman setelah perubahan schema source sudah selesai digabung.
- Merancang kebijakan CI/merge queue agar konflik migrasi tidak berulang.

- Bukan untuk: migrasi SQL tulisan tangan yang tidak dihasilkan Drizzle, memperbaiki data korup di database, memilih ORM, atau menjalankan `drizzle-kit migrate`/`push` ke database sebagai "perbaikan"; skill ini tidak menulis ke DB.

## Alur kerja

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
2. Jalankan `git status --short` dan `git ls-files -u`; tentukan ini merge atau rebase dan arti `ours`/`theirs`. Bila ambigu, tanya pengguna.
3. Petakan repo: `rg --files -g 'drizzle.config.*' ...`; tentukan struktur migrasi (legacy `meta/_journal.json` atau folder-based) dan lokasi skill helper.
4. Jalankan helper read-only: `python3 <skill-dir>/scripts/check_drizzle_migrations.py --root .`; baca exit code (0 bersih, 1 ada temuan, 2 tidak ada direktori migrasi).
5. Laporkan temuan dan rekomendasi; minta izin sebelum mengubah file.
6. **Repair**: selesaikan schema source dulu, buang hanya artefak generated yang bentrok, regenerasi dengan `npx drizzle-kit generate`, lalu `npx drizzle-kit check`.
7. **CI hardening**: usulkan aturan merge queue/CI; jangan menjalankan perintah migrasi terhadap DB.
8. Verifikasi: `drizzle-kit check` exit 0 dan `git diff` hanya memuat file generated yang diharapkan.

## Perintah kunci

```bash
git status --short
git rev-parse --show-toplevel
git rev-parse --abbrev-ref HEAD
git ls-files -u
rg --files -g 'drizzle.config.*' -g 'package.json' -g 'pnpm-lock.yaml' -g 'yarn.lock' -g 'package-lock.json'
python3 <skill-dir>/scripts/check_drizzle_migrations.py --root .

# hanya setelah user menyetujui mode Repair:
npx drizzle-kit generate
npx drizzle-kit check
```

## Mode kerja dan lokasi helper

- **Diagnose** - The user has a conflict or failed `drizzle-kit check` and wants to understand it.
- **Repair** - The user explicitly asks to fix or regenerate migration files.
- **CI hardening** - The user wants to prevent future conflicts in PRs or merge queues.
- **Explain** - The user wants a conceptual answer or a team playbook.
- The target repository's vendored copy: `<repo-root>/skills/drizzle-migration-conflict`.
- The Claude Code skills directory: `~/.claude/skills/drizzle-migration-conflict`.
- Any other install location reported by the user's environment.
- Safety rules
- Mode selection
- Repository discovery
- Helper limitations
- Migration structure decision

## Aturan kerja

- Start in read-only diagnosis mode unless the user explicitly asks to fix files.
- Do not run `drizzle-kit migrate`, `drizzle-kit push`, database seed scripts, or any command that
- Treat `drizzle-kit check`, project typechecks, and tests as command execution that may load project
- Do not delete migration files, rewrite `_journal.json`, or run `git checkout --ours`,
- Do not recommend `drizzle-kit push` as the production solution for migration conflicts; it skips
- Treat `--ignore-conflicts` as an exception for a known false positive, not as the normal fix.
- Preserve schema source code changes unless the user explicitly asks to discard them. Conflict
- If `ours` and `theirs` could mean different branches depending on merge direction, ask the user to
- Read `references/sources.md` when the answer depends on current Drizzle behavior, official
- Read `references/conflict-resolution.md` before recommending a repair flow.
- Read `references/ci-policy.md` before proposing CI, merge queue, or team workflow changes.
- Read `references/report-template.md` before writing a diagnostic report.
- **Diagnose** - read-only only. Run `git status`, `git ls-files -u`, the helper script, and file
- **Repair** - adds file writes and `drizzle-kit generate`/`check` execution, each gated by the
- **CI hardening** - adds proposing or editing CI/workflow files. Do not run migration commands
- **Explain** - conceptual only. No commands against the repo beyond optional read-only inspection.

## Rujukan

- references/asli.md
- references/ci-policy.md
- references/conflict-resolution.md
- references/report-template.md
- references/sources.md
- scripts/check_drizzle_migrations.py

## Jebakan

- Jangan pernah mencetak isi `drizzle.config.*`/`.env` yang memuat kredensial; redaksi nilai sensitif.
- Jangan menjalankan `drizzle-kit migrate`, `push`, seed, atau perintah lain yang menyentuh database.
- `drizzle-kit check` dan typecheck bisa memuat kode project; perlakukan sebagai eksekusi yang punya efek samping.
- Jangan menghapus file migrasi, menulis ulang `_journal.json`, atau memakai `git checkout --ours/--theirs` secara membabi buta.
- `drizzle-kit push` bukan solusi produksi: ia melewati histori migrasi.
- `--ignore-conflicts` hanya untuk false positive yang diketahui, bukan perbaikan normal.
- Struktur campuran (legacy + folder-based) tidak boleh diperbaiki sebelum target struktur jelas.
- Konflik pada `_journal.json` bisa berarti prefix index bentrok; regenerate dari schema yang sudah digabung, bukan menambal journal.
- Helper menolak `--root` di luar direktori kerja (`Path escapes allowed directory`); jalankan dari root repo atau `cd` ke target lalu `--root .`. Tanpa direktori migrasi ia keluar 2, bukan 1.

## Guardrail

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan menyentuh database atau menjalankan migrasi.
- Jangan membuang perubahan schema source; itu milik pengguna.
- Jangan menghapus migrasi yang sudah diterapkan di lingkungan mana pun tanpa bukti dan persetujuan.
- Bila `ours`/`theirs` ambigu (merge vs rebase), berhenti dan tanya.

## Kriteria selesai

- `python3 scripts/check_drizzle_migrations.py --root .` keluar 0 (atau temuan dijelaskan bila mode Diagnose).
- `npx drizzle-kit check` keluar 0 setelah repair.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Tidak ada perintah yang menyentuh database dijalankan.
- Untuk mode Explain/CI, tidak ada file repo yang diubah.

## Sumber

- https://orm.drizzle.team/docs/migrations
- https://notes.drizzle.run/articles/migrations-v1
- https://github.com/drizzle-team/drizzle-orm/issues/5774
- `references/sources.md`, `references/conflict-resolution.md`
