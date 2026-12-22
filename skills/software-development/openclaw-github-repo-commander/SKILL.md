---
name: openclaw-github-repo-commander
description: Use when auditing or cleaning a GitHub repo in 7 stages.
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [github, audit, repo-cleanup, secrets, competitors, workflow]
triggers:
  - "user says clean up my repo, audit this library, optimize my GitHub project"
  - "run /super-workflow or /openclaw-github-repo-commander on a repo URL"
  - "compare the project with similar repos on GitHub, or review a PR with structured analysis"
dependencies: [git, gh, bash]
metadata:
  hermes:
    category: software-development
    tags: [github, audit, workflow]
    related_skills: [github, code-review-and-quality]
---

# Openclaw github repo commander

Structured 7-stage super workflow for comprehensive GitHub repository management:
repository auditing, cleanup, competitor benchmarking, and optimization — turning
a messy repo into a clean, well-documented, production-ready project.

## When to use

- Auditing a repository for **secrets, junk files, or low-quality content**.
- User says **"clean up my repo"**, **"optimize my GitHub project"**, **"audit this library"**.
- Reviewing or creating **pull requests** with structured analysis.
- **Comparing the project against competitors** on GitHub.
- Running `/super-workflow` or `/openclaw-github-repo-commander` on a repo URL.
- Reviewing pending reviewer requests in `pr_todo.json` before merge.

Bukan untuk: review baris-per-baris satu diff (pakai `code-review-and-quality`); operasi `gh` rutin PR/issue biasa (pakai `github`); audit keamanan mendalam kode aplikasi (pakai `security-audit`).

## Alur

1. **Stage 1: Intake** — repo URL/path, bahasa, tujuan (audit / cleanup / benchmark), batas izin.
2. **Stage 2: Execution** — `bash scripts/repo-audit.sh <repo-path>` (read-only): hardcoded secrets (`ghp_`, `sk-`, `AKIA`), tracked `node_modules/` atau build artifact, empty dir, file >1 MB, `.gitignore` coverage, broken internal README links. Script mencetak baris `PASS`/`WARN`, exit 1 bila ada WARN, exit 2 bila path tidak ada.
3. **Stage 3: Reflection** — kelompokkan temuan per kategori (secret, junk, docs, hygiene) dan prioritas.
4. **Stage 4: Competitor Analysis** — bandingkan struktur/README/docs dengan 3–5 repo sejenis (jangan skip).
5. **Stage 5: Synthesis** — rencana perubahan dalam urutan aman: secret → `.gitignore` → junk → docs → CI.
6. **Stage 6: Iteration** — terapkan HANYA setelah konfirmasi eksplisit user; commit semantik (`chore:`, `fix:`, `docs:`).
7. **Stage 7: Validation** — jalankan ulang audit + test/build + cek link, baru push.

Hitungan cepat tanpa script:

```bash
# tracked junk
git ls-files | grep -E '(^|/)(node_modules|dist|build|\.next)/' | wc -l
# file > 1 MB yang ter-track
git ls-files -z | xargs -0 -I{} du -k "{}" 2>/dev/null | awk '$1>1024' | sort -n
# pola secret (exclude .github/workflows agar tidak false positive)
grep -rInE '(ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})' . \
  --exclude-dir=.git --exclude-dir=node_modules --exclude-dir=.github/workflows
```

## Perintah kunci

```bash
bash scripts/repo-audit.sh .
echo "exit=$?"
```

```bash
/openclaw-github-repo-commander https://github.com/owner/my-repo
```

```bash
# konteks repo + PR yang menunggu reviewer
gh repo view owner/repo --json name,description,defaultBranchRef,stargazerCount
gh pr list --state open --json number,title,isDraft,reviewDecision
cat pr_todo.json 2>/dev/null | python3 -m json.tool | head -40
```

```bash
git status --short && git add -A && git commit -m "chore: remove tracked build artifacts" && git push
```

## Jebakan

- **Stage 4 dilewati** → blind spot; benchmark 3–5 repo sejenis itu bagian dari nilai workflow.
- **`.github/workflows/` dikecualikan** dari scan secret untuk menghindari false positive; secret di workflow tetap harus dicek manual.
- **`git rm --cached`** untuk file yang sudah ter-track; menambah `.gitignore` saja tidak menghapus dari indeks.
- **Audit dijalankan di repo dengan symlink / path aneh** → `repo-audit.sh` menolak komponen symlink; pakai path kanonik.
- **`node_modules` atau `.env` ter-commit** → bukan sekadar sampah, ini kebocoran; rotasi kredensial dulu.
- **Script read-only**: tidak pernah delete/rewrite/stage/commit/push. Jangan andalkan ia membersihkan apa pun.
- **`gh` memakai auth user yang ada** — skill tidak menyimpan kredensial; tanpa `gh auth status` hijau, mode PR gagal.

## Rujukan

- references/asli.md — 7 stage + contoh (full audit, quick cleanup, benchmarking)
- scripts/repo-audit.sh — audit read-only (PASS/WARN)

## Guardrail

- Tidak ada modifikasi file tanpa konfirmasi user di Stage 6.
- Tidak ada commit/push di luar perubahan yang disetujui; Stage 7 wajib sebelum push.
- Jangan menuliskan nilai secret ke laporan — tampilkan pola + path + baris saja.
- Keluaran audit bukan pengganti test/validasi environment; sebutkan batasnya.

## Kriteria selesai

- [ ] `bash scripts/repo-audit.sh <repo>` dijalankan dan exit code dilaporkan (0/1/2).
- [ ] Temuan dikelompokkan per kategori dengan jumlah nyata.
- [ ] Stage 4 menghasilkan minimal 3 repo pembanding dan 3 gap konkret.
- [ ] Perubahan disetujui user, commit semantik, Stage 7 lulus sebelum push.
- [ ] `pr_todo.json` (bila ada) dibaca dan item pending disebut.

## Sumber

- https://github.com/sickn33/agentic-awesome-skills/blob/main/skills/openclaw-github-repo-commander/SKILL.md
- https://docs.openclaw.ai/clawhub/security-audits
- https://cli.github.com/manual/gh_repo_view
