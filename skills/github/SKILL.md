---
name: github
description: "GitHub via gh CLI: PRs, issues, reviews, repos, auth."
version: 2.1.0
author: Ben Barclay (benbarclay), Hermes Agent
license: MIT
platforms: [linux, macos, windows]
tags: [github, gh, git, pull-requests, issues, code-review, repos, auth, ci]
triggers:
  - membuka, meninjau, atau merge pull request lewat gh CLI
  - membuat dan triase issue GitHub, memberi label, menugaskan
  - memperbaiki auth gh, token, atau SSH di mesin baru
  - mengelola repo, fork, remote, dan release
dependencies:
  - gh CLI >= 2.x dan git
  - kredensial GH_TOKEN atau sesi gh auth login
  - akses jaringan ke github.com atau host enterprise
metadata:
  hermes:
    category: software-development
    tags: [github, gh, git, pull-requests, issues, code-review, repos, auth, ci]
    related_skills: [codebase-inspection, requesting-code-review, git-pushing]
---
# GitHub

## When to Use
GitHub via gh CLI: PRs, issues, reviews, repos, auth.

Work GitHub end to end with the `gh` CLI (REST fallback where noted): auth,
issues, the PR lifecycle, issue-to-PR delivery, code review, and repo
management. This skill consolidates six former skills; each workflow lives
complete in its reference file — ALWAYS read the matching reference before
starting that workflow, the body below only routes.

- Pull request harus dibuka/ditinjau/di-merge, termasuk menunggu CI dan membaca komentar review.
- Issue perlu dibuat, ditriase, dilabeli, atau diubah statusnya.
- `gh auth status` gagal, token kedaluwarsa, atau setup mesin baru.
- Repo perlu di-clone/fork, remote diatur, release dibuat, atau API endpoint dipanggil lewat `gh api`.

**Bukan untuk:** commit/push lokal murni tanpa operasi GitHub (pakai `git-pushing`);
review kualitas kode sebelum merge (pakai `requesting-code-review` atau
`code-review-and-quality`); menghitung LOC/bahasa repo (pakai `codebase-inspection`).

## Routing

| Task | Read first |
|---|---|
| Auth broken / new machine / token or SSH setup / gh login | `references/auth.md` |
| Create, triage, label, assign, close issues | `references/issues.md` |
| Branch, commit, open PR, watch CI, merge | `references/pr-workflow.md` |
| Carry an ISSUE to a verified PR (full delivery loop) | `references/issue-to-pr.md` |
| Review someone's PR: diffs, inline comments, verdict | `references/code-review.md` |
| Clone/create/fork repos, remotes, releases | `references/repo-management.md` |

Supporting assets: `scripts/gh-env.sh` + `scripts/git-credential-token.py`
(auth helpers), `templates/` (PR bodies, bug report, feature request),
`references/ci-troubleshooting.md`, `references/conventional-commits.md`,
`references/github-api-cheatsheet.md`, `references/review-output-template.md`.

## Langkah kerja

1. Preflight sekali per sesi: `gh auth status`. Bila gagal, buka `references/auth.md` sebelum perintah lain.
2. Petakan tugas ke tabel Routing, lalu baca file referensinya utuh. Jangan menjalankan alur dari ingatan.
3. Cari duplikat sebelum membuat apa pun: `gh pr list --search`, `gh issue list --search`.
4. Eksekusi dengan porcelain `gh`; turun ke `gh api` hanya untuk endpoint yang tidak ada di porcelain.
5. Verifikasi keadaan remote dengan pembacaan `gh` baru: `gh pr view --json state,mergedAt`, `gh pr checks`, `gh issue view`.
6. Laporkan URL/hasil persis, bukan ringkasan tanpa bukti.

## Contoh

```bash
gh auth status
gh issue list --state open --search "login timeout" --limit 20
gh pr create --title "fix: handle empty config" --body-file body.md --base main
gh pr view 123 --comments --json state,mergeable,statusCheckRollup
gh pr checks 123
gh api repos/{owner}/{repo}/pulls/123/comments
gh pr merge 123 --squash --delete-branch
```

## Edge case

- **`gh` belum terpasang**: pasang lewat paket distro/brew, lalu `gh auth login`; jangan menebak token.
- **CI/headless**: set `GH_TOKEN` (atau `GH_ENTERPRISE_TOKEN` untuk host enterprise); di Actions pakai `GH_TOKEN: ${{ github.token }}`.
- **Fine-grained PAT**: beri lewat `GH_TOKEN`, bukan `--with-token`, karena scope-nya dapat berperilaku membingungkan.
- **Host enterprise**: `gh auth login --hostname <host>`; periksa `gh auth status` per host.
- **Branch belum ter-push**: `gh pr create` menawarkan push/fork; pakai `--head <user>:<branch>` untuk melewati prompt.
- **PR draft/stack**: `--draft`; `--fill` mengisi dari commit, tetapi `--title`/`--body` menimpa hasil isian.
- **Rate limit/403**: cek `gh api rate_limit`, tunggu reset; jangan mengulang buta.
- **Review comment vs issue comment**: komentar diff memakai endpoint `pulls/{n}/comments`; komentar umum memakai `issues/{n}/comments`.

## Guardrail

- Jangan pernah melaporkan CI hijau tanpa `gh pr checks`; jangan mengklaim merge tanpa `state,mergedAt` segar.
- Jangan membuat issue/PR sebelum sweep duplikat.
- Jangan memakai `--admin`/force merge untuk melewati proteksi branch tanpa persetujuan pemilik repo.
- Jangan menempel token, log mentah, atau body PR yang memuat rahasia ke keluaran.

## Kriteria selesai

- Aksi remote terverifikasi oleh pembacaan `gh` setelahnya (URL, state, checks, komentar).
- Referensi alur yang dipakai disebut; langkahnya diikuti, bukan diringkas dari ingatan.
- Tidak ada duplikat issue/PR baru; keluaran berisi identifier nyata.

## Sumber

- https://cli.github.com/manual/gh_pr_create
- https://cli.github.com/manual/gh_auth_login
- https://docs.github.com/en/rest/pulls/comments

## Referensi lokal

Lihat tabel Routing di atas; semua file ada di `references/` kecuali helper di `scripts/`.
