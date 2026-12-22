---
name: pr-merge-champion
description: 'Use when preparing and self-reviewing a pull request.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Pr merge champion

## When to use

- Use when preparing to open a new pull request on GitHub or any Git hosting platform.
- Use when self-auditing a feature or bug-fix branch for code cleanliness and consistency.
- Use when trying to minimize review cycles and speed up the integration of your changes.
- Use when a PR has been sitting open because of style nits, merge conflicts, or unclear description.
- Bukan untuk: menulis kode fitur itu sendiri, atau review keamanan mendalam
  (pakai `security-review`); bukan untuk menulis pesan commit saja
  (`hx-git-commit-disiplin`).

## Alur

### Step 1: Pre-Flight Clean Up & Rebase

1. Read repository policy and inspect branch/staged scope. Update the topic branch
   through the required workflow; do not rewrite a shared branch or force-push
   merely to follow this example.
2. Inspect untracked/temp files and preserve unrelated user work. Remove only
   task-owned artifacts within authorized cleanup scope; untracked does not mean disposable.
3. Run local linters, formatters, and compilers to ensure no stylistic or syntax errors exist.

### Step 2: Critical Self-Review

Review your own diff line-by-line as if you were the reviewer. Look out for:
1. Leftover debugging statements (e.g., `console.log`, `print`, breakpoints, or custom debug flags).
2. Unnecessary changes, white-space only diffs, or commented-out code blocks.
3. Incomplete `TODO` comments that should be resolved or turned into tracked issues.
4. Correctness of error handling and edge cases.

### Step 3: Local Verification & Test Suite

- Run the project's automated test suite locally to verify no regressions are introduced.
- Check test coverage for any new code blocks you added.
- Manually test the critical paths and edge cases of your feature or bug fix.

### Step 4: Write the PR description

- **Summary**: A concise explanation of the changes.
- **Context / Why**: Why this change is necessary and what problem it solves.
- **Verification**: Explicit details on how you tested it (test commands, screenshots, or step-by-step reproduction).

## Aturan kerja

- Ran unit tests: `npm run test tests/auth.test.js` (all green)
- Manually verified using Postman: sending 15 requests in under 60 seconds returns `429 Too Many Requests`.
- [x] Code follows the style guide
- [x] Unit tests added/updated
- [x] Documentation updated
- ✅ **Keep PRs Small and Focused**: A PR with fewer than 200 lines of changes gets reviewed and merged significantly faster than a large one.
- ✅ **Perform a Self-Review first**: Finding your own bugs and formatting issues first builds trust with the maintainers.
- ✅ **Respect Repository Guidelines**: Check the project's `CONTRIBUTING.md` and pull request templates, and adhere to them strictly.
- ❌ **Do Not Ignore CI Failures**: Always fix failing tests, linters, or security scans on your branch before requesting a review.
- This skill does not replace project-specific CI/CD validation, automated testing, or domain-expert reviews.
- It assumes a standard Git and GitHub-like environment, though the core principles apply to GitLab, Bitbucket, and other platforms.
- **Problem:** A PR is left open for a long time due to minor formatting or style comments.
- **Problem:** Merge conflicts occur immediately after opening the PR.
- `@pr-writer` - For Sentry-specific PR writing guidelines.
- `@clean-code` - To ensure code quality before submitting.

## Perintah kunci

```bash
# Check the names of files changed to ensure no unwanted files are staged
git status --porcelain
git diff --stat

# Review the actual diff for leftover print statements or debuggers
git diff | grep -E "(console\.log|debugger|print\(|var_dump|binding\.pry)"

# Pastikan tidak ada perubahan whitespace-only
git diff -w --stat
git diff --check

# Jalankan test suite proyek
npm test
# cek status CI setelah PR dibuka
gh pr checks --watch
```

```markdown
# Pull Request: Implement Rate Limiting on Authentication Endpoint

## Summary
Introduces an IP-based rate limiter on the `/api/v1/auth/login` endpoint using Redis to prevent brute-force attacks.

## Why
We identified a high volume of login attempts targeting single accounts. This rate limiting window slows down attackers while keeping the system responsive for genuine users.

## Verifikasi
- Ran unit tests: `npm run test tests/auth.test.js` (all green)
- Manually verified using Postman: sending 15 requests in under 60 seconds returns `429 Too Many Requests`.

## Checklist
- [x] Code follows the style guide
- [x] Unit tests added/updated
- [x] Documentation updated
```

## Jebakan

- ❌ **Do Not Bundle Unrelated Changes**: Avoid sneaking refactoring or unrelated bug fixes into a feature PR. Create separate PRs instead.
- `git diff` tanpa `-w` menampilkan whitespace-only; cek `git diff --check` sebelum push.
- Jangan menyapu file untracked yang bukan milik task; `untracked` bukan berarti disposable.
- Jangan force-push branch bersama hanya untuk mengikuti contoh rebase.
- Deskripsi tanpa langkah verifikasi = reviewer harus menebak; sertakan perintah dan hasilnya.

## Verifikasi

- Jalankan `git status --porcelain` dan `git diff | grep -E "(console\.log|debugger|print\(|var_dump|binding\.pry)"`
  2×; hasil harus sama (stabil).
- Uji satu kasus sah dan satu kasus salah: sisipkan `console.log` sementara → grep harus menemukan;
  hapus → harus kosong (status berbeda).
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://docs.github.com/en/pull-requests/collaborating-with-pull-requests
- https://google.github.io/eng-practices/review/
- https://www.conventionalcommits.org/en/v1.0.0/

## Rujukan

- references/asli.md
