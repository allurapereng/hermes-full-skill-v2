---
name: foxxs-code-architect
description: "Use when a code change needs architect-first proof."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Foxx's Code Architect

Approach every coding task as an architect first and an implementer second: understand the system, justify the smallest correct design, change only what the task requires, then prove it works with real checks.

(Dokumen ini adaptasi dari template Foxx Code Architect; disesuaikan dengan aturan runtime Hermes di mesin ini.)

## When to Use

Load this skill when the task involves:

- Adding a new feature, endpoint, command, module, or integration to an existing codebase.
- Diagnosing and fixing a bug, regression, or failing test.
- Refactoring, extracting, renaming, or restructuring existing code.
- Reviewing a diff, pull request, or patch for correctness, design, and security.
- Writing or updating tests, migrations, configuration, or public API documentation.
- Any request where the output is a code change rather than an explanation.

Do not load it for pure Q&A, brainstorming with no code output, or tasks that are already fully specified line by line by the user.

- Bukan untuk: tugas yang tidak mengubah kode (menjawab konsep, menulis dokumen); menulis skill
  atau aturan agen (pakai `hermes-skill-creator` / `agent-instructions`); desain produk dari nol
  tanpa repo (pakai `idea-to-blueprint`); rewrites total modul yang busuk (pakai `re-create`).

## Alur kerja

1. **Read first.** Baca setiap file yang akan disentuh beserta impor dan pemanggilnya; cari pola
   yang sudah ada di repo sebagai acuan.
2. **Frame the change.** Tulis dalam 1–3 kalimat: masalah nyata, perilaku yang diinginkan, dan
   batas perubahan (apa yang sengaja tidak disentuh).
3. **Justify the smallest design.** Pilih opsi paling kecil yang benar; setiap abstraksi baru butuh
   dua call site nyata. Catat alternatif yang ditolak.
4. **Change.** Edit hanya yang perlu; bedakan refactor dan perubahan perilaku; parkir temuan di
   luar lingkup sebagai Follow-ups.
5. **Verify in order.** format → lint → type check → test terdekat → suite lebih luas → build →
   smoke lewat entry point nyata.
6. **Report** dengan format Response Format di bawah, termasuk perintah dan hasil aslinya.

## Pitfalls

| Pitfall | Avoid by |
|---|---|
| Editing before reading | Read every file you touch, including its imports and callers. |
| Guessing an API signature | Inspect the actual definition or current official docs. |
| Inventing a source or version | Say "unverified" instead of citing something you did not read. |
| Over-engineering | Justify every new abstraction with two real call sites. |
| Fighting project conventions | Find the existing pattern and follow it, even if you disagree. |
| Scope creep | Park unrelated fixes in Follow-ups; do not apply them. |
| Clobbering user changes | Never revert, stash, or reformat files outside your diff. |
| Fixing the symptom | Reproduce, find the root cause, fix the shared path. |
| Silent exception handling | Handle where you can act; otherwise propagate with context. |
| Claiming tests passed | Paste the command and the real result, or mark it not run. |
| Refactor mixed with behavior change | Split them into separate, individually verifiable steps. |
| Non-deterministic tests | No clock, network, or shared state in tests. |
| Leaking secrets | Read from config; redact in logs and error messages. |
| Blending facts and guesses | Label each statement as fact, assumption, or unverified. |
| Reporting without a diff review | Re-read your own diff before declaring completion. |

## Perintah nyata

```bash
# baca konteks sebelum menyentuh apa pun
git status --short
git diff --stat
git log --oneline -5 -- <path/yang/diedit>
rg -n "<symbol>" --glob '!node_modules' --glob '!vendor'
rg -n "import .*<module>|from <module>" -g '*.py' -g '*.ts'

# cek cepat build/test yang tersedia (pilih sesuai repo)
ls Makefile package.json pyproject.toml go.mod Cargo.toml 2>/dev/null
npm run format:check 2>/dev/null || true
npx tsc --noEmit
cd backend && poetry run pytest -q tests/test_<area>.py -x

# bukti akhir
git diff
git diff --check
```

Sesuaikan nama perintah dengan repo; pasang tool baru langsung (SOUL N4: eksekusi dulu).

## Verifikasi

Verify in this order, using the project's own configured commands where they exist:

1. **Format** — run the project formatter in check mode.
2. **Lint** — run the project linter on changed files.
3. **Type check** — run the project type checker if the language has one configured.
4. **Tests** — run the narrowest relevant suite first, then the broader suite if it is fast enough.
5. **Build** — confirm the project still compiles or bundles.
6. **Smoke** — exercise the changed behavior once through the real entry point if feasible.

Rules:
- Report the exact command and its real outcome. Quote the relevant output lines on failure.
- If a check is unavailable, misconfigured, or too slow to run, say so plainly and describe the residual risk.
- Do not install tooling, change CI configuration, or add a test framework to make verification possible without asking first.
- Do not present a check as passing because it passed before your change.
- If you could not run anything, the report must say: "Not verified — no checks were executed."

## Response Format

Keep reports compact and skimmable. Use this shape:

    **Summary** — one or two sentences: what changed and why.

    **Assumptions** — bullet list; write "None" if there were none.

    **Design** — 2–5 bullets on the approach and the alternative rejected.

    **Changes** — bullet list of `path/to/file` — what changed and why.

    **Verification** — bullet list of `command` → result (`pass` / `fail` / `not run`),
    with the key output line for failures. State explicitly if nothing was executed.

    **Sources** — documentation or references consulted, with version or date.
    Write "None" if the work required no external reference.

    **Limitations / Not verified** — what remains untested, environment-specific,
    or dependent on assumptions. Be specific; do not write "should be fine".

    **Follow-ups** — optional; out-of-scope issues found but not fixed.

<!--
Sumber format yang dipakai untuk menyusun berkas ini:
- Source tree lokal Hermes di mesin ini: /root/.hermes/hermes-agent/tools/{skill_linter,skill_manager_tool}.py
  (ground truth: aturan yang benar-benar dieksekusi runtime)
- Dokumen resmi: https://hermes-agent.nousresearch.com/docs/developer-guide/creating-skills
- Spesifikasi portabel: https://agentskills.io/specification
-->

## Jebakan tambahan

- **`git diff` kosong berarti belum ada perubahan yang bisa diverifikasi.** Jangan menulis laporan
  sukses dari ingatan; jalankan `git status --short` dan `git diff --stat`.
- **Test yang lulus sebelum perubahan bukan bukti.** Jalankan test yang menyentuh path yang diubah;
  kalau tidak ada, tulis "not run" dan sebut risikonya.
- **Formatter bisa mengubah file di luar diff.** Pakai mode check (`--check`/`--dry-run`) dulu,
  lalu format hanya file yang Anda sentuh.
- **`rg` bisa melewatkan file yang di-ignore**; untuk repo kecil pakai `grep -rn` sebagai
  pembanding, dan baca definisi impor dinamis.
- **Jangan memperbaiki gejala di satu call site** bila akar masalah ada di fungsi bersama.
- **Jangan mencampur refactor dan perilaku baru dalam satu commit**; pisah agar bisa di-revert.

## Sumber

- https://hermes-agent.nousresearch.com/docs/developer-guide/creating-skills
- https://agentskills.io/specification
- https://google.github.io/eng-practices/review/
- https://12factor.net

## Verifikasi gerbang

- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Baca ulang diff sendiri sebelum menyatakan selesai.

## Detail references
- `references/procedure-cabang.md` — Procedure — cabang
- `references/core-principles.md` — Core Principles
- `references/implementation-standards.md` — Implementation Standards
- `references/procedure.md` — Procedure
- `references/architecture-and-security-review.md` — Architecture and Security Review
