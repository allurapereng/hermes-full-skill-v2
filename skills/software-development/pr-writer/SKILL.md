---
name: pr-writer
description: 'Use when writing a pull request description.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [github, pull-request, gh-cli, sentry, review]
triggers:
  - membuka pull request dan butuh deskripsi yang jelas
  - menjelaskan what/why/alternatives/context untuk reviewer
  - menulis PR dengan gh pr create atau mengedit PR yang ada
dependencies:
  - git
  - GitHub CLI (gh) terautentikasi
  - repo dengan default branch dan diff yang sudah di-commit
metadata:
  hermes:
    category: software-development
    tags: [github, pull-request, gh-cli, sentry, review]
---

# PR writer — deskripsi pull request yang direview orang

Format Sentry yang dipakai di sini: setiap deskripsi PR **wajib** menjawab
**What** (apa yang berubah), **Why** (motivasi), **Alternatives** (pendekatan
lain yang dipertimbangkan), **Context** (hal yang tidak kelihatan dari kode).
Yang **tidak** dimasukkan: seksi "Test plan", daftar checkbox langkah uji, dan
ringkasan diff yang mengulang. Deskripsi kosong, hanya template, atau isian
AI tanpa isi dianggap gagal oleh bot kualitas CI; label `trivial` hanya untuk
perubahan sepele (typo, format).

## When to use

- Akan membuka PR dan perlu deskripsi terstruktur dari diff yang sudah
  di-commit di branch.
- Ingin menangkap what/why dan konteks untuk reviewer, bukan mengulang diff.
- Memakai `gh pr create` / `gh pr edit` dan ingin alur yang konsisten.
- Perlu memutuskan draft, label, dan kata kunci penutup issue.

**Bukan untuk:** menjelaskan perubahan yang belum di-commit (rapikan commit
dulu); menulis changelog rilis (itu tugas rilis); menggantikan review kode;
PR yang tidak punya tujuan tunggal — pecah dulu.

## Langkah kerja

1. Pastikan branch bersih dan diff sudah lengkap:

```bash
git status --porcelain          # harus kosong
BASE=$(gh repo view --json defaultBranchRef --jq '.defaultBranchRef.name')
git log "$BASE"..HEAD --oneline
git diff --stat "$BASE"...HEAD
```

   Jika branch belum sinkron, rebase/merge ke `$BASE` dulu.

2. Tulis badan PR ke file (hindari kutip shell yang rumit):

```markdown
### Description

What: ...
Why: ...
Alternatives: ... (atau "tidak ada")
Context: ...

### Issues

* Fixes #1234
* Refs LINEAR-ABC-123
```

   - **Closing words** (menutup issue saat merge): `close`, `closes`, `fixed`,
     `fixes`, `resolve(s)`, `complete(s)`.
   - **Non-closing**: `ref`, `refs`, `references`, `part of`, `related to`,
     `towards`.
   - Untuk perubahan user-facing (`feat`, `fix`, `perf`, breaking), tambahkan
     entri `CHANGELOG.md` di bawah `## Unreleased`.
   - PR yang dibuat AI: tambahkan `🤖 Generated with [Claude Code](https://claude.com/claude-code)`
     di deskripsi dan `Co-Authored-By: Claude <noreply@anthropic.com>` di footer
     commit — bukan di badan PR.

3. Buat PR sebagai draft lebih dulu (kebijakan Sentry mewajibkan draft):

```bash
gh pr create --draft --base "$BASE" \
  --title "feat(scope): ringkas perubahan" \
  --body-file pr-body.md
```

   Flag berguna lain: `-b/--body`, `-F/--body-file -` (stdin), `--fill`
   (judul/badan dari commit; `--title`/`--body` menimpanya), `-B/--base`,
   `--head <user>:<branch>` (lewati push/fork), `--attach file.png#alt`,
   `--dry-run`, `--no-maintainer-edit`. Path di `--body-file` relatif ke
   direktori file itu.

4. Setelah CI hijau dan deskripsi lengkap, lepas draft:

```bash
gh pr ready
gh pr view --json body,title,isDraft
```

5. Mengedit PR yang sudah ada:

```bash
gh pr edit --body-file pr-body.md
gh pr edit --title "fix(scope): ..."
```

6. Review sendiri dulu: baca diff untuk perubahan tak sengaja, cek build/tes
   sudah jalan, dan tandai file yang perlu perhatian khusus.

## Contoh

Judul mengikuti Conventional Commits: `feat(api): tambah filter tanggal`,
`fix(auth): tolak token kedaluwarsa`, `refactor(db): pisahkan query builder`.

Badan bug fix yang baik: "What: perbaiki race pada refresh token. Why: dua
tab bisa menulis token yang sama. Alternatives: mutex — ditolak karena
menahan request. Context: lihat komentar di `session.ts` baris 40."

## Edge case

- Branch belum di-push: `gh pr create` akan menawarkan push/fork; pakai
  `--head` untuk melewatinya.
- `--fill` menghasilkan badan dari pesan commit — kualitasnya bergantung
  pada commit; tetap tinjau sebelum merge.
- Body dari stdin: `gh pr create --body-file -` (sering dipakai di pipeline).
- Attachment: maksimal 50 file; alt text ditulis `path#alt`; video tidak punya
  alt. Jika sebagian gagal diunggah, PR tetap dibuat dan exit non-zero.
- PR terlalu besar: pecah per fitur/fix; PR kecil lebih cepat dan aman.
- Perubahan pada dependensi, autentikasi, izin, atau workflow wajib menyorot
  risiko keamanan untuk reviewer.
- Repo dengan bot kualitas: deskripsi template-only bisa ditolak; gunakan
  label `trivial` hanya bila benar-benar sepele.

## Guardrail

- Jangan mengklaim tes lulus tanpa menjalankannya; jangan menyalin "Test
  plan" yang tidak dijalankan.
- Jangan mencampur beberapa fitur/fix dalam satu PR.
- Jangan menandai ready-for-review sebelum CI hijau dan deskripsi lengkap.
- Jangan membuang perubahan orang lain saat rebase; periksa `git reflog` bila
  ragu.
- Jangan menutup issue yang tidak benar-benar selesai (gunakan `refs`, bukan
  `fixes`).

## Kriteria selesai

- Deskripsi memuat What, Why, Alternatives, Context; tanpa seksi Test plan
  atau checkbox.
- Issue tertaut dengan kata kunci yang tepat; changelog diperbarui bila
  perlu.
- PR dibuat sebagai draft, berhasil menjadi ready, dan `gh pr view` menunjukkan
  isi yang benar.
- Diff sudah di-review sendiri; file berisiko ditandai.

## Sumber

- https://develop.sentry.dev/sdk/getting-started/templates/pr-template — template PR Sentry, aturan deskripsi
- https://cli.github.com/manual/gh_pr_create — flag `gh pr create`
- https://docs.github.com/en/pull-requests/concepts/helping-others-review-your-changes — praktik PR kecil & konteks
