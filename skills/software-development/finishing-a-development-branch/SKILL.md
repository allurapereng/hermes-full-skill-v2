---
name: finishing-a-development-branch
description: 'Use when closing a dev branch: merge, PR or cleanup.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [git, worktree, pull-request, merge, cleanup]
triggers:
  - fitur selesai dan branch harus di-merge, di-PR, atau dibersihkan
  - pekerjaan berasal dari git worktree yang harus dilepas
  - test harus dipastikan hijau sebelum menutup branch
dependencies:
  - git >= 2.30
  - gh CLI (opsional, untuk opsi PR)
metadata:
  hermes:
    category: software-development
    tags: [git, worktree, pull-request, merge]
---

# Finishing a development branch

Tutup satu unit kerja dengan rapi: pastikan test hijau, pilih cara integrasi,
lalu bersihkan worktree tanpa menghapus file yang belum pernah di-commit.

## When to use

- Fitur/perbaikan selesai dan branch perlu di-merge, di-PR, atau ditinggalkan.
- Bekerja di `git worktree` (mis. dari agen paralel) dan worktree perlu dilepas.
- User bertanya "lanjutkan branch ini" atau "bersihkan branch".

**Bukan untuk:** commit harian (pakai `git-pushing`), review kode (pakai
`requesting-code-review`), atau branch yang masih punya test gagal.

## Langkah kerja

1. **Verifikasi test dulu.** Jalankan suite proyek; kalau gagal, berhenti dan
   laporkan kegagalannya. Jangan menawarkan merge sebelum hijau.
2. **Deteksi lingkungan** sebelum berpindah direktori:

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" && pwd -P)
WORKTREE_PATH=$(git rev-parse --show-toplevel)
git status --porcelain -uall
```

`--git-common-dir` menunjuk `.git` milik repo utama meskipun dipanggil dari
worktree tertaut.
3. **Tentukan base branch** (`git symbolic-ref refs/remotes/origin/HEAD` atau
   `git merge-base HEAD origin/main`) dan tampilkan ringkasan commit:
   `git log --oneline <base>..HEAD`.
4. **Tawarkan pilihan** — merge lokal, push + PR, atau biarkan apa adanya.
   Jangan memilih sendiri opsi destruktif.
5. **Eksekusi** pilihan:
   - Merge lokal: `git switch <base> && git merge --no-ff <branch> && git branch -d <branch>`
   - PR: `git push -u origin <branch> && gh pr create --fill` (atau `--draft` bila
     belum siap review).
   - Biarkan: laporkan worktree path dan branch.
6. **Bersihkan worktree** hanya setelah pekerjaan di-merge/ter-PR dan tidak ada
   file belum di-commit:

```bash
git worktree list --porcelain
git -C "$GIT_COMMON/.." worktree remove "$WORKTREE_PATH"   # atau: git worktree remove <path>
git -C "$GIT_COMMON/.." worktree prune
```

`git worktree remove` menolak worktree kotor; jangan langsung `--force`.

## Edge case

- File yang **belum pernah di-commit** (`??`) bukan milik branch — jangan hapus;
  pindahkan atau laporkan ke user.
- `git worktree remove` gagal karena perubahan ter-track: commit dulu atau
  `git stash -u` atas izin user.
- Branch sudah di-merge lewat PR (squash): `git branch -d` menolak; cek dengan
  `git branch --merged` dan hapus hanya atas izin.
- Worktree dibuat agen lain: cek `git worktree list` agar tidak menghapus
  pekerjaan aktif.
- Setelah `cd` ke worktree lain, `GIT_DIR` bisa berubah — sudah di-capture di
  langkah 2.

## Guardrail

- Tidak pernah `git worktree remove --force` atau `git branch -D` tanpa izin.
- Tidak pernah menghapus untracked file user.
- Jangan merge/push ke default branch tanpa persetujuan.
- Laporkan perintah yang dijalankan dan SHA hasilnya.

## Kriteria selesai

- Test hijau (atau kegagalan dilaporkan dan branch tidak ditutup).
- Branch ter-merge/ter-PR/tertinggal sesuai pilihan user, dengan SHA atau URL.
- `git worktree list` tidak lagi memuat worktree yang dilepas.

## Sumber

- https://www.gitworktree.org/tutorial/remove
- https://cli.github.com/manual/gh_pr_create
- https://stackoverflow.com/questions/68753999/how-to-find-the-main-worktree-from-any-worktree
