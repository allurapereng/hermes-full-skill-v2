---
name: subagent-driven-development
description: 'Use when executing a plan via fresh subagents.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [subagents, delegation, code-review, plan, fan-out]
triggers: [delegate_task per task, subagent driven plan, implementer reviewer loop, fan-out task]
dependencies: [delegate_task]
metadata:
  hermes:
    category: software-development
    tags: [subagents, delegation, code-review, plan, fan-out]
    related_skills: [plan, subagent-orchestrator, agent-acceptance-gate, requesting-code-review]
---

# Subagent-Driven Development

## Overview

Execute implementation plans by dispatching fresh subagents per task with systematic two-stage review.

**Core principle:** Fresh subagent per task + two-stage review (spec then quality) = high quality, fast iteration.

## When to Use

Use this skill when:
- You have an implementation plan (from the `plan` skill or user requirements)
- Tasks are mostly independent
- Quality and spec compliance are important
- You want automated review between tasks

Also trigger when:
- Plan sudah ditulis di `.hermes/plans/*.md` dan tinggal dieksekusi bertahap dengan konteks bersih per task.
- Tugas menyentuh beberapa file terpisah dan bisa dijalankan paralel (fan-out) tanpa saling menimpa.
- Sebuah klaim "selesai" dari agen anak perlu diverifikasi sebelum dilaporkan ke user.

Bukan untuk: tugas di luar cakupan skill ini; pakai skill domain yang lebih tepat.
Bukan untuk: satu task kecil yang selesai <2 menit atau sudah jelas langkahnya (`code-polish`), atau debugging iteratif satu bug (`systematic-debugging`).

**vs. manual execution:**
- Fresh context per task (no confusion from accumulated state)
- Automated review process catches issues early
- Consistent quality checks across all tasks
- Subagents can ask questions before starting work

## Task Granularity

**Each task = 2-5 minutes of focused work.**

**Too big:**
- "Implement user authentication system"

**Right size:**
- "Create User model with email and password fields"
- "Add password hashing function"
- "Create login endpoint"
- "Add JWT token generation"
- "Create registration endpoint"

## Alur kerja

1. **Siapkan rencana** — setiap task punya: file yang boleh disentuh, kriteria terima, perintah verifikasi, batas waktu. Simpan di `.hermes/plans/<nama>.md`.
2. **Dispatch implementer** — `delegate_task` dengan konteks lengkap **inline** (jangan suruh subagent membaca file rencana).
3. **Spec review** — subagent reviewer kedua menilai hanya terhadap kriteria task: PASS atau daftar celah.
4. **Quality review** — hanya setelah spec PASS; reviewer ketiga menilai kode (kebenaran, keterbacaan, error handling, tes).
5. **Loop** — reviewer menemukan isu → implementer (atau subagent baru) memperbaiki → review ulang. Jangan lanjut sebelum PASS.
6. **Task berikutnya** — baru mulai bila kedua review tertutup.

```python
# pola dispatch: konteks penuh, tanpa menyuruh membaca rencana
delegate_task(
    goal="Create User model with email and password fields",
    context="""
Repo: /root/app
Task 3 of 7. File yang boleh disentuh: app/models/user.py, tests/test_user.py
Kriteria terima: model punya email unik + password_hash; test lulus.
Perintah verifikasi: pytest tests/test_user.py -q
Ikatan: jangan ubah migrations; jangan sentuh file lain.
Lapor: file diubah, keluaran pytest verbatim, pertanyaan bila ada.
""",
)
```

```bash
# verifikasi cepat klaim anak sebelum dilaporkan (fail closed)
cd /root/app && pytest tests/test_user.py -q; echo "exit=$?"
git -C /root/app status --short
```

## Red Flags — Never Do These

- Start implementation without a plan
- Skip reviews (spec compliance OR code quality)
- Proceed with unfixed critical/important issues
- Dispatch multiple implementation subagents for tasks that touch the same files
- Make subagent read the plan file (provide full text in context instead)
- Skip scene-setting context (subagent needs to understand where the task fits)
- Ignore subagent questions (answer before letting them proceed)
- Accept "close enough" on spec compliance
- Skip review loops (reviewer found issues → implementer fixes → review again)
- Let implementer self-review replace actual review (both are needed)
- **Start code quality review before spec compliance is PASS** (wrong order)
- Move to next task while either review has open issues

## Handling Issues

### If Subagent Asks Questions

- Answer clearly and completely
- Provide additional context if needed
- Don't rush them into implementation

### If Reviewer Finds Issues

- Implementer subagent (or a new one) fixes them
- Reviewer reviews again
- Repeat until approved
- Don't skip the re-review

### If Subagent Fails a Task

- Dispatch a new fix subagent with specific instructions about what went wrong
- Don't try to fix manually in the controller session (context pollution)

## Efficiency Notes

**Why fresh subagent per task:**
- Prevents context pollution from accumulated state
- Each subagent gets clean, focused context
- No confusion from prior tasks' code or reasoning

**Why two-stage review:**
- Spec review catches under/over-building early
- Quality review ensures the implementation is well-built
- Catches issues before they compound across tasks

**Cost trade-off:**
- More subagent invocations (implementer + 2 reviewers per task)
- But catches issues early (cheaper than debugging compounded problems later)

## Jebakan

- **Dua implementer menulis file yang sama** → konflik dan kehilangan perubahan. Kelompokkan task per file; task yang berbagi file harus satu gelombang sekuensial.
- **Subagent membaca rencana sendiri** → ia membaca versi yang mungkin sudah berubah dan melewatkan konteks. Tempel teks rencana ke `context`.
- **Verifikasi dilaporkan dari mulut anak** → selalu jalankan ulang perintah verifikasi di induk; klaim tanpa keluaran = gagal tertutup.
- **Spec review dimulai dari kode** → reviewer cenderung menyetujui apa yang dilihat. Beri kriteria tertulis tanpa ringkasan implementasi.
- **Reviewer yang sama untuk spec dan quality** → kelelahan konteks dan bias. Pisah jadi dua panggilan.
- **Task terlalu besar** → subagent kehabisan konteks, setengah jalan. Pecah sampai 2-5 menit per task.
- **Percaya "already passing" test** → jalankan test pada commit sebelum task untuk memastikan baseline hijau; kalau merah dari awal, perbaiki baseline dulu.
- **Child berhenti tanpa lapor** → jangan isi sendiri; dispatch fix subagent dengan instruksi spesifik atau laporkan BLOCKED.

## Remember

```
Fresh subagent per task
Two-stage review every time
Spec compliance FIRST
Code quality SECOND
Never skip reviews
Catch issues early
```

**Quality is not an accident. It's the result of systematic process.**

## Detail references

- `references/the-process.md` — The Process
- `references/parallel-fan-out-plafon-gelombang-re-dispatc.md` — Parallel fan-out: plafon gelombang, re-dispatch, dan higiene proses
- `references/verify-child-claims-before-reporting-fail-cl.md` — Verify child claims before reporting (fail closed)
- `references/document-fan-out-writing-a-multi-file-refere.md` — Document fan-out (writing a multi-file reference set)
- `references/example-workflow.md`
- `references/parallel-audit-lanes-research-not-implementa.md`
- `references/further-reading-load-when-relevant.md`
- `references/integration-with-other-skills.md`

## Verifikasi

- Satu task baru dianggap selesai bila spec review PASS **dan** quality review PASS, keduanya tercatat.
- Jalankan perintah verifikasi task di induk; `exit=0` harus berasal dari assertion yang benar, bukan test kosong.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://www.anthropic.com/engineering/building-effective-agents — pola orchestrator-workers, kapan memakai subagent, dan biaya konteks/koordinasi.
- https://docs.anthropic.com/en/docs/claude-code/sub-agents — isolasi konteks per subagent dan batas wewenangnya.
- https://hermes-agent.nousresearch.com/docs — referensi `delegate_task` dan batas eksekusi Hermes.
