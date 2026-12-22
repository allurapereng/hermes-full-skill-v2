---
name: git-pushing
description: 'Use when staging and pushing only intended changes.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [git, commit, push, staging, conventional-commits]
triggers:
  - user bilang commit, push, atau "simpan ke remote"
  - ada perubahan campur dan hanya sebagian yang mau di-commit
  - push ke remote dilakukan agen atas nama user
dependencies:
  - git >= 2.30
  - bash
metadata:
  hermes:
    category: software-development
    tags: [git, commit, push, staging]
---

# Git pushing — hanya yang dimaksud

Commit tidak boleh menyapu perubahan lain. Prinsip: **stage eksplisit → tinjau
diff yang di-stage → commit → push hanya branch yang diminta**.

## When to use

- User eksplisit meminta `commit`, `push`, "commit and push", "simpan ke remote".
- Selesai satu fitur/perbaikan dan perubahan perlu dibagikan.
- Repo punya file yang tidak boleh masuk commit (`.env`, artefak build, data
  privat) sementara working tree kotor.

**Bukan untuk:** review PR orang lain (pakai `github`), menyelesaikan branch
(pakai `finishing-a-development-branch`), atau repo tanpa izin push.

## Langkah kerja

1. Periksa keadaan sebelum menyentuh apa pun:

```bash
git status --porcelain -uall
git branch --show-current
git remote -v
```

2. Stage hanya file yang dimaksud, per path (jangan `git add -A`):

```bash
git add path/ke/file1 path/ke/file2
git diff --cached --stat
git diff --cached          # tinjau isi yang akan masuk commit
```

3. Bila ada sisa yang tidak boleh ikut: `git restore --staged <path>` untuk
   mengeluarkan dari staging. Snapshot `git stash` dulu, lalu jalankan (SOUL N4).
4. Tulis pesan mengikuti Conventional Commits (`feat:`, `fix:`, `docs:`,
   `refactor:`, `test:`, `chore:`), dengan scope dan `BREAKING CHANGE:` bila perlu.
5. Commit hunk yang di-stage, lalu push:

```bash
git commit -m "fix(api): return 409 when slug already exists"
git push -u origin "$(git branch --show-current)"
```

6. Verifikasi hasil: `git log -1 --stat` dan `git status -sb` (pastikan remote
   tidak di belakang atau, kalau di belakang, laporkan).

## Perintah kunci

```bash
bash "<skill-directory>/scripts/smart_commit.sh" "feat: add feature"
bash "<skill-directory>/scripts/smart_commit.sh" "fix: scope change" -- path/to/file
```

Helper ini memerlukan backend ref `files`; repo dengan
`extensions.refStorage=reftable` ditolak sebelum commit karena lock ref tidak
kompatibel. Cek dengan `git config --get extensions.refStorage`; kalau
`reftable`, commit manual dengan langkah di atas.

## Edge case

- `git commit -a` atau `-am` ikut menyapu file yang ter-stage/tracked lain —
  hindari.
- Hook pre-commit mengubah file: stage ulang hasil hook sebelum commit; jangan
  `--no-verify` tanpa izin user.
- Push ditolak karena remote lebih maju: jangan `--force`; laporkan dan minta
  arahan (atau `git pull --rebase` hanya bila user setuju).
- Branch default (`main`/`master`): jangan push langsung kecuali diminta.

## Guardrail

- Tidak pernah `git push --force` atau `--force-with-lease` tanpa persetujuan.
- Tidak pernah commit `.env`, kredensial, token, atau data pribadi.
- Satu commit = satu maksud; jangan gabung refactor besar dengan perbaikan.
- Kalau diff yang di-stage tidak sesuai permintaan, berhenti dan tanya.

## Kriteria selesai

- `git show --stat HEAD` hanya memuat file yang diminta.
- `git status -sb` bersih atau sisanya dilaporkan ke user.
- URL/commit SHA dilaporkan, bukan sekadar "sudah di-push".

## Sumber

- https://git-scm.com/docs/reftable
- https://github.com/conventional-commits/conventionalcommits.org
- https://stackoverflow.com/questions/48414835/prevent-git-from-committing-files-not-staged-for-commit
