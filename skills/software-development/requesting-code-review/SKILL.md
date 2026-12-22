---
name: requesting-code-review
description: "Use when verifying a diff before commit or push."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Pre-Commit Code Verification

Automated verification pipeline before code lands. Static scans, baseline-aware
quality gates, an independent reviewer subagent, and an auto-fix loop.

**Core principle:** No agent should verify its own work. Fresh context finds what you miss.

## Pemicu (When to Use)

- User bilang "commit", "push", "ship", "done", "verify", atau "review before merge" setelah ada perubahan.
- Setelah fitur/bugfix selesai, atau setelah 2+ berkas diubah di repo git.
- Setelah tiap task di `subagent-driven-development` (two-stage review).

**Bukan untuk:** docs-only, tweak config, diff kosong, atau user bilang lewati verifikasi; review PR orang lain di GitHub -> `github`.

## Alur kerja

1. Ambil diff: `git status --short` lalu `git diff --cached` (fallback `git diff`, lalu `git diff HEAD~1 HEAD`). Diff kosong = tidak ada yang diverifikasi, lapor apa adanya.
2. Daftar berkas berubah + ukuran: `git diff --cached --name-only` dan hitung karakter; >15.000 karakter pecah per berkas.
3. Scan statis: `semgrep --config auto`, `bandit` untuk Python, grep pola rahasia (api_key/secret/token).
4. Baseline test + lint: jalankan suite/linter yang sudah ada SEBELUM review agar regresi bisa dibandingkan.
5. Self-review checklist (rahasia, validasi input, SQL berparameter, path traversal, error handling, debug print, kode mati).
6. Kirim ke reviewer subagen berkonteks segar; minta verdict JSON (pass/fail + temuan + file:line).
7. Gabungkan hasil; gagal -> auto-fix maks 2 siklus, lalu commit hanya bila lolos dengan prefix `[verified]`.

## Perintah nyata

```bash
git status --short
git diff --cached --stat
git diff --cached | wc -c
git diff --cached --name-only
git diff --cached | grep -nEi '(api_key|secret|token|password)[[:space:]]*[:=]'
semgrep --config auto --error --quiet $(git diff --cached --name-only --diff-filter=ACM | grep -E '\.(py|js|ts|go)$')
bandit -q -r $(git diff --cached --name-only --diff-filter=ACM | grep '\.py$')
python3 -m pytest -q --tb=short
ruff check . && git diff --cached | grep -c '^+'
```

## Step 1 — Get the diff

```bash
git diff --cached
```

If empty, try `git diff` then `git diff HEAD~1 HEAD`.

If `git diff --cached` is empty but `git diff` shows changes, tell the user to
`git add <files>` first. If still empty, run `git status` — nothing to verify.

If the diff exceeds 15,000 characters, split by file:
```bash
git diff --name-only
git diff HEAD -- specific_file.py
```

## Step 4 — Self-review checklist

Quick scan before dispatching the reviewer:

- [ ] No hardcoded secrets, API keys, or credentials
- [ ] Input validation on user-provided data
- [ ] SQL queries use parameterized statements
- [ ] File operations validate paths (no traversal)
- [ ] External calls have error handling (try/catch)
- [ ] No debug print/console.log left behind
- [ ] No commented-out code
- [ ] New code has tests (if test suite exists)

## Step 6 — Evaluate results

Combine results from Steps 2, 3, and 5.

**All passed:** Proceed to Step 8 (commit).

**Any failures:** Report what failed, then proceed to Step 7 (auto-fix).

```
VERIFICATION FAILED

Security issues: [list from static scan + reviewer]
Logic errors: [list from reviewer]
Regressions: [new test failures vs baseline]
New lint errors: [details]
Suggestions (non-blocking): [list]
```

## Step 8 — Commit

If verification passed:

```bash
git add -A && git commit -m "[verified] <description>"
```

The `[verified]` prefix indicates an independent reviewer approved this change.

## Reference: Common Patterns to Flag

### Python
```python
# Bad: SQL injection
cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")
# Good: parameterized
cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))

# Bad: shell injection
os.system(f"ls {user_input}")
# Good: safe subprocess
subprocess.run(["ls", user_input], check=True)
```

### JavaScript
```javascript
// Bad: XSS
element.innerHTML = userInput;
// Good: safe
element.textContent = userInput;
```

## Integration with Other Skills

**subagent-driven-development:** Run this after EACH task as the quality gate.
The two-stage review (spec compliance + code quality) uses this pipeline.

**test-driven-development:** This pipeline verifies TDD discipline was followed —
tests exist, tests pass, no regressions.

**plan:** Validates implementation matches the plan requirements.

## Pitfalls


- Diff kosong -> `git status`; kalau memang bersih, bilang tidak ada yang diverifikasi (jangan mengarang lulus).
- Bukan repo git -> lewati pipeline, lapor terus terang.
- Diff >15.000 karakter -> pecah per berkas, satu review per berkas, jangan kirim potongan buta.
- Reviewer mengembalikan non-JSON -> ulang sekali dengan prompt lebih ketat; tetap gagal dianggap FAIL.
- Linter/semgrep tidak terpasang -> lewati langkah itu tanpa gagal, catat di laporan.
- False positive dari reviewer -> sebut niat kodenya di prompt perbaikan, jangan langsung patch.
- Auto-fix memunculkan temuan baru -> hitung sebagai kegagalan baru; siklus berlanjut, jangan commit.
- **Empty diff** — check `git status`, tell user nothing to verify
- **Not a git repo** — skip and tell user
- **Large diff (>15k chars)** — split by file, review each separately
- **delegate_task returns non-JSON** — retry once with stricter prompt, then treat as FAIL
- **False positives** — if reviewer flags something intentional, note it in fix prompt
- **No test framework found** — skip regression check, reviewer verdict still runs
- **Lint tools not installed** — skip that check silently, don't fail
- **Auto-fix introduces new issues** — counts as a new failure, cycle continues

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/step-5-independent-reviewer-subagent.md` — Step 5 — Independent reviewer subagent

## Rujukan lanjutan

- `references/step-3-baseline-tests-and-linting.md`
- `references/step-7-auto-fix-loop.md`
- `references/step-2-static-security-scan.md`

## Sumber

- https://git-scm.com/docs/git-diff — semantik `--cached`, `--name-only`, patch staging
- https://owasp.org/www-project-top-ten/ — kategori risiko yang dicari di scan statis
- https://semgrep.dev/docs/ — aturan `--config auto` dan mode `--error`
- https://docs.github.com/en/pull-requests/collaborating-with-pull-requests — batas review PR vs commit lokal
