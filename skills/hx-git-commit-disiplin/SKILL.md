---
name: hx-git-commit-disiplin
description: 'Use when menulis pesan commit lalu commit/push.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: software-development
tags: [git, commit, conventional-commits, push, hygiene]
triggers: [commit perubahan, pecah commit, pesan conventional commits]
dependencies: [git, grep]
metadata:
  hermes:
    category: software-development
    tags: [git, commit, conventional-commits, push, hygiene]
    related_skills: [github, pr-writer]
---

# Commit disiplin (context → stage selektif → pesan → push aman)

Satu commit = satu alasan yang bisa dijelaskan dalam satu kalimat. Repo yang commit-nya rapi bisa
di-`git bisect`, di-review, dan di-revert; repo dengan commit "update" tidak bisa ketiganya.

## When to use

- Ada perubahan kerja yang harus disimpan, sebelum `git push` atau sebelum buka PR.
- Perubahan mencampur beberapa hal (fitur + format + perbaikan) dan harus dipecah.
- CI/release menuntut pesan bergaya Conventional Commits.

Bukan untuk: melihat riwayat (`git log`), mengembalikan berkas (`git checkout`/`restore`), atau menulis
deskripsi PR — itu `git log`/`pr-writer`.

## Prasyarat

- Berada di dalam work tree (`git rev-parse --is-inside-work-tree`).
- Tahu apakah commit akan dipush ke remote bersama (menentukan besar commit).

## Prosedur

1. Baca keadaan dulu, jangan menyentuh apa pun:
```bash
git rev-parse --is-inside-work-tree
git status --short
git diff --stat
git diff --cached --stat
```
2. Cek rahasia sebelum staging — jangan pernah commit kunci:
```bash
git diff --cached -U0 | grep -nE 'BEGIN [A-Z ]*PRIVATE KEY|ghp_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{30,}' || echo "bersih"
```
3. Stage per tujuan, bukan `git add -A` buta:
```bash
git add -p                      # pilih hunk satu per satu
git add path/ke/berkas.py       # atau per berkas bila utuh
```
4. Pecah bila satu commit memuat >2 tujuan: `git reset` lalu ulangi langkah 3 per tujuan.
5. Tulis pesan Conventional Commits dari perubahan yang benar-benar ada:
```bash
git commit -m "feat(scope): ringkas apa yang berubah" -m "kenapa berubah, bukan cara"
```
   Perubahan yang memutus kompatibilitas: tambahkan `!` setelah tipe/scope (`feat(api)!: ...`) **atau** footer
   `BREAKING CHANGE: <akibat>`; tipe lain di luar `fix`/`feat` boleh, tetapi hanya `fix`/`feat` yang menggerakkan SemVer.
   Untuk kontribusi yang butuh tanda tangan, pakai `git commit -s` (menambah trailer `Signed-off-by`).
6. Periksa hasil sebelum push (bisa dikeringkan dulu dengan `git commit --dry-run`):
```bash
git show --stat --oneline HEAD
git log --oneline -5
```
7. Push dengan pengaman (branch baru memakai upstream eksplisit):
```bash
git push -u origin "$(git branch --show-current)"
```
8. Setelah push, cek CI/release yang terpicu sebelum menyebut selesai:
```bash
git log --oneline origin/HEAD -1
```

## Kriteria selesai

- `git show --stat` menampilkan hanya berkas yang memang dimaksud.
- Pesan mengikuti `tipe(scope): ringkas` dengan tipe dari `feat|fix|refactor|docs|test|chore|perf|build|ci`.
- Tidak ada kredensial di diff yang di-commit (`grep -nE 'PRIVATE KEY|ghp_|AIza'` = kosong).
- Push sukses: `git status -sb` menampilkan `## <branch>...origin/<branch>` tanpa `[ahead N]`.

## Jebakan

- `git add -A` menyeret artefak build, `.env`, dan berkas dummy — cek `git status` setelahnya.
- Pesan "update"/"fix bug" mematikan `git bisect`; selalu sebut apa yang berubah.
- Push ke `main` tanpa pull membuat non-fast-forward; tarik dulu `git pull --rebase`.
- `--amend` pada commit yang sudah dipush aman hanya bila branch belum dipakai orang lain.

## Guardrail

- Tidak pernah `git add -A`/`git add .` tanpa membaca `git status`; rahasia (`.env`, kunci) tidak boleh ikut.
- Tidak `git push --force` ke branch bersama; `--amend` hanya untuk commit yang belum dibagikan.
- Satu commit = satu alasan; perubahan yang tidak diminta (format massal, artefak build) dipisah atau dikembalikan.
- Bila hook menolak, perbaiki penyebabnya; `--no-verify` tidak dipakai tanpa persetujuan pemilik repo.

## Verifikasi

- Jalankan `git show --stat HEAD` dan pastikan daftar berkas cocok dengan niat commit.
- Ulangi cek rahasia pada commit jadi: `git show HEAD | grep -nE 'BEGIN .*PRIVATE KEY|ghp_[A-Za-z0-9]{20,}'`.
- Uji satu kasus salah: stage `.env` sengaja, `git status` harus menunjukkan ia sudah tercatat — bila tidak terlihat, `.gitignore` menelannya.
- Catat perintah dan keluaran nyata (3 baris) sebelum menyebut selesai.

## Rujukan

- `references/pesan-commit.md` — tabel tipe/scope dan contoh buruk vs baik.
- `provenance.md` — sumber (quiver/skills, commit) beserta SHA dan apa yang diubah.

## Sumber diperiksa

- `https://conventionalcommits.org/en/v1.0.0` — format `<type>[scope]: <description>`, `!` dan footer `BREAKING CHANGE:` untuk perubahan besar (dibuka 2026-12-21).
- `https://git-scm.com/docs/git-commit` — opsi `-s` (signoff), `--dry-run`, `--amend`, `--patch` (dibuka 2026-12-21).
