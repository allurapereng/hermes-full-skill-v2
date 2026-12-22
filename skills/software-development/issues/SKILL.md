---
name: issues
description: 'Use when creating, listing or triaging GitHub issues.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [github, gh-cli, issues, triage, automation]
triggers:
  - membuat issue baru dari bug report atau temuan
  - menjelajah/menyaring issue repo dengan gh
  - menghubungkan issue ke pull request
dependencies:
  - gh >= 2.40 (terautentikasi)
  - jq (opsional)
metadata:
  hermes:
    category: software-development
    tags: [github, gh-cli, issues, triage]
---

# issues — kelola GitHub issue dari terminal

## When to use

- User melaporkan bug/fitur dan minta dibuatkan issue di repo tertentu.
- Perlu daftar issue terbuka dengan filter (label, assignee, milestone) untuk
  triage atau laporan status.
- Perlu menautkan issue ke PR atau menutupnya setelah fix.

**Bukan untuk:** pull request (pakai `github`), komentar review (pakai
`address-github-comments`), atau repo tanpa izin tulis.

## Langkah kerja

1. Pastikan auth dan repo target:

```bash
gh auth status
gh repo view --json nameWithOwner,defaultBranchRef
```

2. Cek duplikat sebelum membuat issue:

```bash
gh issue list --state all --search "kata kunci" --limit 20
gh issue list --state open --label bug --json number,title,labels,assignees
```

3. Buat issue dengan body dari file (hindari escaping kutip):

```bash
gh issue create --title "fix: parser crash on empty PDF"   --body-file /tmp/issue-body.md --label bug --assignee @me
```

`--attach './screenshot.png#alt text'` melampirkan media; dengan `--body-file`,
path relatif di body mengacu ke direktori file body.
4. Triase: tambah label/assignee/milestone, komentari temuan:

```bash
gh issue edit 123 --add-label "needs-triage" --add-assignee @me
gh issue comment 123 --body "Reproduced on v1.4.2; stack trace attached."
```

5. Tutup setelah fix ter-merge. Penutupan otomatis terjadi bila PR body memuat
   `Closes #123` (juga `Fixes #123`/`Resolves #123`); kalau tidak, Tutup manual:
   `gh issue close 123 --comment "Fixed in <sha>"`.
6. Verifikasi hasil: `gh issue view 123 --json state,labels,url`.

## Edge case

- `gh issue create` butuh scope `repo`; untuk Projects, `gh auth refresh -s project`.
- Body panjang: pakai `--body-file -` untuk membaca stdin.
- Issue di repo lain: sebutkan `--repo owner/name` secara eksplisit.
- Label belum ada: `gh label create` dulu, atau issue gagal dengan error jelas.
- `--search` memakai sintaks GitHub search; tanda kutip untuk frasa.

## Guardrail

- Jangan membuat issue duplikat; cari dulu dengan `--search`.
- Jangan menempelkan kredensial/log mentah berisi data pribadi ke issue publik.
- Jangan menutup issue orang lain tanpa alasan yang bisa diverifikasi.
- Konfirmasi ke user sebelum membuat issue di repo publik.

## Kriteria selesai

- Issue/komentar ada dan URL-nya dilaporkan.
- State, label, assignee sesuai permintaan (diverifikasi dengan `gh issue view`).
- Tidak ada duplikat yang tertinggal.

## Sumber

- https://cli.github.com/manual/gh_issue_create
- https://cli.github.com/manual/gh_issue_list
- https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue
