---
name: iterate-pr
description: 'Use when a PR has failing checks or review feedback.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [pull-request, ci, review, github, gh-cli]
triggers:
  - "PR gagal CI atau ada komentar review yang harus ditangani"
  - "minta iterasi sampai checks hijau dan thread selesai"
dependencies:
  - gh CLI terautentikasi (`gh auth status`)
  - akses repo (read + write comments)
metadata:
  hermes:
    category: software-development
---

# Iterate PR

Loop menangani PR: ambil status checks + feedback review, perbaiki akar masalah,
verifikasi lokal, balas thread, ulangi sampai hijau.

## When to Use

- `gh pr checks` menunjukkan fail/pending dan perlu diperbaiki sampai lulus.
- Ada review comment/thread yang harus dijawab atau di-resolve.
- Perlu memilah komentar `high`/`medium`/`low`/`bot` sebelum merge.

- Bukan untuk: menulis deskripsi PR baru (`pr-writer`), merge/release (`git-pushing`), atau review kode sebelum PR (`requesting-code-review`).

## Langkah kerja

1. Ambil status checks: `gh pr checks --json name,state,bucket,link,description`. Kode keluar: 0 lulus, 1 gagal, 8 masih pending.
2. Untuk yang gagal, baca `link`/log, lacak dari error ke akar masalah, lalu cek call site lain yang mirip.
3. Ambil feedback review via GraphQL `reviewThreads` (id, path, line, isResolved, komentar).
4. Klasifikasi: `high` (blocker/security/changes requested), `medium`, `low`, `bot`, `resolved`.
5. Perbaiki `high` dan `medium`; untuk `low` tanyakan dulu mana yang diambil.
6. Verifikasi lokal: jalankan tes spesifik yang gagal, lalu linter/type-checker pada file terdampak.
7. Balas thread dengan bukti dan resolve; cek dulu belum ada balasan bot/agen sebelumnya agar tidak dobel.
8. Ulangi `gh pr checks` sampai tidak ada yang fail/pending.

```bash
gh pr checks
gh pr checks --watch --required
gh pr checks --json name,state,bucket,link,description
gh pr view --json number,headRefName,reviewDecision,statusCheckRollup
```

```bash
gh api graphql -F owner="$OWNER" -F repo="$REPO" -F pr=123 -f query='
query($owner:String!,$repo:String!,$pr:Int!){
  repository(owner:$owner,name:$repo){
    pullRequest(number:$pr){
      reviewThreads(first:50){
        nodes{ id isResolved path line
          comments(first:20){ nodes{ author{login} body } } }
      }
    }
  }
}'
```

Balas dan resolve thread:

```bash
gh api graphql -F thread="$THREAD_ID" -f body="Fixed in abc123; test X now passes." -f query='
mutation($thread:ID!,$body:String!){
  addPullRequestReviewThreadReply(input:{pullRequestReviewThreadId:$thread,body:$body}){
    comment{id}
  }
}'
gh api graphql -F thread="$THREAD_ID" -f query='
mutation($thread:ID!){ resolveReviewThread(input:{threadId:$thread}){ thread{isResolved} } }'
```

## Jebakan

- Kode keluar 8 = pending, bukan gagal; `--watch` menghindari polling manual.
- Jangan mengabaikan komentar bot (Codecov, Dependabot) — verifikasi temuannya.
- Jangan membalas dua kali: cek apakah thread sudah punya balasan dari agen (`*- Claude Code*`).
- Jangan hanya memperbaiki satu call site bila akar masalahnya tipe/API yang sama.
- Log yang terpotong bukan bukti penyebab; ambil bagian yang relevan atau jalankan ulang tes.
- Jangan retry flaky test berulang tanpa bukti; catat kegagalan dan penyebabnya.

## Kriteria selesai

- [ ] `gh pr checks` tidak ada fail/pending (atau dijelaskan kenapa).
- [ ] Tes spesifik dan linter untuk file terdampak lulus.
- [ ] Semua thread `high` sudah diperbaiki + dibalas + di-resolve.
- [ ] Tidak ada balasan duplikat.
- [ ] Ringkasan perubahan menyebut file dan bukti tes.

## Rujukan

- references/asli.md

## Sumber

- https://cli.github.com/manual/gh_pr_checks
- https://docs.github.com/en/graphql/reference/pulls
- https://docs.github.com/en/rest/pulls/comments
- https://cli.github.com/manual/gh_pr_view
