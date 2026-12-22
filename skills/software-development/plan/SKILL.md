---
name: plan
description: "Use when the user wants a plan instead of execution."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [plan, plan-mode, markdown, subagent, implementation]
metadata:
  hermes:
    category: software-development
---

# Plan Mode

## When to Use

- User meminta rencana, bukan eksekusi ("plan this", "buat rencananya dulu", `/plan`, "jangan coding dulu").
- Tugas multi-langkah/perubahan besar butuh rincian sebelum implementasi, atau akan didelegasikan ke subagent.
- User ingin keputusan teknis terdokumentasi di `.hermes/plans/` sebelum menyentuh kode.
- **Bukan untuk:** langsung mengimplementasikan fitur (keluar dari plan mode lalu kerjakan); menulis rencana
  proyek bisnis/roadmap (pakai `product-manager-toolkit`); merencanakan perjalanan (pakai `travel-planning`);
  mengeksekusi sudah otomatis saat user minta "langsung kerjakan" tanpa kata plan.

## Core behavior

For this turn, you are planning only.

- Do not implement code.
- Do not edit project files except the plan markdown file.
- Do not run mutating terminal commands, commit, push, or perform external actions.
- You may inspect the repo or other context with read-only commands/tools when needed.
- Your deliverable is a markdown plan saved inside the active workspace under `.hermes/plans/`.

## Alur kerja

1. **Tangkap tugas** — dari instruksi eksplisit atau `/plan`; bila tidak ada instruksi, infer dari konteks percakapan.
2. **Inspeksi read-only** — baca berkas, struktur repo, test yang ada; jangan menjalankan perintah yang mengubah state.
3. **Susun rencana** — Goal, konteks/asumsi, pendekatan, langkah bernomor, berkas yang berubah, tes/validasi,
   risiko/tradeoff/pertanyaan terbuka. Untuk tugas kode: path persis, target tes, langkah verifikasi.
4. **Simpan** — `write_file` ke `.hermes/plans/YYYY-MM-DD_HHMMSS-<slug>.md` (relatif terhadap workspace aktif;
   backend-aware untuk local/docker/ssh/modal/daytona). Bila runtime memberi path target spesifik, pakai itu.
5. **Balas singkat** — sebut apa yang direncanakan + path tersimpan. Jangan menyisipkan seluruh isi rencana ke chat.
6. **Tawarkan eksekusi** — `subagent-driven-development` (satu `delegate_task` per tugas, review spec lalu kualitas).

## Output requirements

Write a markdown plan that is concrete and actionable. Include, when relevant:
- Goal
- Current context / assumptions
- Proposed approach
- Step-by-step plan
- Files likely to change
- Tests / validation
- Risks, tradeoffs, and open questions

If the task is code-related, include exact file paths, likely test targets, and verification steps.
Struktur header wajib (lihat `references/plan-document-structure.md`):

```markdown
# [Feature Name] Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** [one sentence]
**Architecture:** [2-3 sentences]
**Tech Stack:** [key technologies]
```

Setiap task: `### Task N: [name]`, Objective, Files (Create/Modify/Test dengan path persis), langkah dengan
kode lengkap dan perintah + expected output.

## Perintah nyata

```bash
# stempel waktu untuk nama berkas (UTC)
date -u +%Y-%m-%d_%H%M%S

# lihat rencana yang sudah ada
ls -lt .hermes/plans/ | head
```

```text
write_file(
  path=".hermes/plans/2026-12-21_063000-add-auth.md",
  content="# Add auth Implementation Plan\n..."
)
```

Setelah menyimpan, balas: `Plan saved to .hermes/plans/<file>.md` + ringkasan 3-5 baris + pertanyaan eksekusi.

## Interaction style

- If the request is clear enough, write the plan directly.
- If no explicit instruction accompanies `/plan`, infer the task from the current conversation context.
- If it is genuinely underspecified, ask a brief clarifying question instead of guessing.
- After saving the plan, reply briefly with what you planned and the saved path.

## Writing the Plan Well

The rest of this skill is the craft of authoring a *good* implementation plan — the content that goes inside the markdown file above.

### When a Full Implementation Plan Helps

**Always use before:**
- Implementing multi-step features
- Breaking down complex requirements
- Delegating to subagents via subagent-driven-development

**Don't skip when:**
- Feature seems simple (assumptions cause bugs)
- You plan to implement it yourself (future you needs guidance)
- Working alone (documentation matters)

### Common Mistakes

**Vague Tasks** — Bad: "Add authentication". Good: "Create User model with email and password_hash fields".

**Incomplete Code** — Bad: "Step 1: Add validation function". Good: step itu diikuti kode fungsi lengkap.

**Missing Verification** — Bad: "Step 3: Test it works". Good: "Run `pytest tests/test_auth.py -v`, expected: 3 passed".

**Missing File Paths** — Bad: "Create the model file". Good: "Create: `src/models/user.py`".

## Execution Handoff

After saving the plan, offer the execution approach:

**"Plan complete and saved. Ready to execute using subagent-driven-development — I'll dispatch a fresh subagent per task with two-stage review (spec compliance then code quality). Shall I proceed?"**

When executing, use the `subagent-driven-development` skill:
- Fresh `delegate_task` per task with full context
- Spec compliance review after each task
- Code quality review after spec passes
- Proceed only when both reviews approve

## Jebakan

- Di plan mode jangan menjalankan perintah mutating (commit, push, install, edit selain berkas rencana) — termasuk
  "cuma coba build".
- Jangan menaruh rencana di root repo atau `docs/`; lokasinya `.hermes/plans/`.
- Jangan memakai path absolut yang mengabaikan backend; path relatif `.hermes/plans/...` membuat rencana ikut
  workspace di semua backend.
- Rencana tanpa path berkas persis, kode lengkap, dan expected output bukan rencana yang bisa dieksekusi.
- Jangan lanjut eksekusi sebelum user menjawab tawaran handoff.
- Jangan mengulang isi rencana penuh di jawaban chat; tunjukkan path.

## Remember

```
Bite-sized tasks (2-5 min each)
Exact file paths
Complete code (copy-pasteable)
Exact commands with expected output
Verification steps
DRY, YAGNI, TDD
Frequent commits
```

**A good plan makes implementation obvious.**

## Verifikasi

- Berkas rencana ada di `.hermes/plans/` dengan nama `YYYY-MM-DD_HHMMSS-<slug>.md`; `ls -lt` menampilkannya.
- Rencana memuat Goal, langkah, path berkas, dan perintah verifikasi konkret (bukan "test it works").
- Tidak ada berkas proyek lain yang berubah (cek `git status --short` — hanya `.hermes/plans/` yang untracked).
- Klaim selesai hanya setelah berkas dan path-nya diperiksa.

## Sumber

- https://github.com/obra/superpowers/blob/main/skills/writing-plans/SKILL.md
- https://hermes-agent.nousresearch.com/docs/user-guide/skills/bundled/software-development/software-development-plan
- https://hermes-agent.nousresearch.com/docs/plugins/plan-mode
- https://github.com/NousResearch/hermes-agent/blob/main/agent/plan_prompt.py

## Rujukan lanjutan

- `references/writing-process.md`
- `references/plan-document-structure.md`
- `references/principles.md`
- `references/bite-sized-task-granularity.md`
- `references/overview.md`
