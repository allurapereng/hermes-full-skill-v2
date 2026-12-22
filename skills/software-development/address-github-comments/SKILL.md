---
name: address-github-comments
description: 'Use when replying to and resolving PR review comments.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [github, gh-cli, code-review, pull-requests, graphql]
triggers:
  - PR punya review comments yang harus ditangani
  - diminta membalas atau me-resolve thread review
  - CI checks perlu dicek sebelum membalas review
dependencies:
  - gh >= 2.40 (terautentikasi)
  - git
metadata:
  hermes:
    category: software-development
    tags: [github, gh-cli, pull-requests, review]
---

# Address github comments — tutup loop review PR

## When to use

- Ada review comment atau issue comment di PR yang perlu diperbaiki dan dibalas.
- User minta "address komentar review" atau "resolve thread".
- Perlu memastikan CI hijau sebelum menyatakan komentar sudah ditangani.

**Bukan untuk:** menulis review baru atas PR orang lain (pakai `github`),
review pre-commit atas perubahan sendiri (pakai `requesting-code-review`).

## Langkah kerja

1. Cek autentikasi dan identitas PR:

```bash
gh auth status
gh pr view --json number,title,headRefName,reviewDecision,statusCheckRollup
gh pr view --comments
```

2. Ambil komentar review beserta ID thread-nya:

```bash
gh api repos/{owner}/{repo}/pulls/{number}/comments   --paginate --jq '.[] | {id, path, line, body, in_reply_to_id}'
```

Untuk thread dan status resolved, GraphQL lebih informatif:

```bash
gh api graphql -f query='
query($owner:String!,$repo:String!,$n:Int!){
  repository(owner:$owner,name:$repo){
    pullRequest(number:$n){
      reviewThreads(first:100){ nodes { id isResolved path
        comments(first:20){ nodes { databaseId body author{login} } } } }
    } } }' -F owner=OWNER -F repo=REPO -F n=123
```

3. Kelompokkan: (a) harus diperbaiki, (b) sudah terjawab, (c) di luar scope atau
   bertentangan. Untuk (c) tanya user sebelum mengubah scope.
4. Perbaiki di kode, commit, push, lalu balas tiap komentar dengan bukti
   (commit SHA + check yang dijalankan):

```bash
gh api -X POST repos/{owner}/{repo}/pulls/{number}/comments/{comment_id}/replies   -f body="Addressed in <sha>; verified with <perintah + hasil>."
```

Balasan hanya ke komentar top-level (`in_reply_to_id` kosong); BALAS-ke-balasan
tidak didukung endpoint ini.

5. Resolve thread lewat GraphQL setelah balasan terkirim:

```bash
gh api graphql -f query='
mutation($id:ID!){ resolveReviewThread(input:{threadId:$id}){ thread { isResolved } } }'   -F id=PRRT_kwDO...
```

6. Cek CI dan status review:

```bash
gh pr checks --watch          # exit 8 = masih pending
gh pr view --json reviewDecision,mergeStateStatus
```

## Edge case

- `gh pr checks` exit code 8 berarti pending, bukan gagal; jangan dilaporkan gagal.
- Komentar basi (baris sudah berubah): konfirmasi ke author sebelum resolve.
- Review "changes requested": minta re-review setelah push, jangan resolve thread
  milik reviewer secara paksa.
- Rate limit sekunder saat membalas cepat — beri jeda antar-balasan.

## Guardrail

- Jangan membalas dengan "done" tanpa SHA atau bukti verifikasi.
- Jangan resolve thread yang belum benar-benar diperbaiki.
- Jangan mengubah kode di luar scope komentar tanpa persetujuan.
- Jangan memalsukan hasil CI; tempel output nyata.

## Kriteria selesai

- Setiap komentar punya balasan berisi SHA + bukti, atau alasan jelas kenapa
  tidak dikerjakan.
- Thread yang sudah diperbaiki berstatus resolved.
- `gh pr checks` menunjukkan tidak ada check yang gagal.

## Sumber

- https://docs.github.com/rest/pulls/comments
- https://cli.github.com/manual/gh_pr_checks
- https://github.com/cli/cli/issues/12419
