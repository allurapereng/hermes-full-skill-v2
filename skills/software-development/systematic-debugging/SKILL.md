---
name: systematic-debugging
description: 'Use when 4-phase root-cause debugging of any bug.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [debugging, root-cause, bisect, regression-test, tdd]
triggers:
  - "bug, test gagal, build gagal, atau perf aneh"
  - "sudah mencoba 2+ fix dan masih gagal"
  - "tekanan waktu bikin godaan menambal gejala"
dependencies:
  - "git (bisect), test runner proyek, debugger bahasa"
metadata:
  hermes:
    category: software-development
---

# Systematic Debugging

## Overview

Random fixes waste time and create new bugs. Quick patches mask underlying issues.

**Core principle:** ALWAYS find root cause before attempting fixes. Symptom fixes are failure.

**Violating the letter of this process is violating the spirit of debugging.**

## The Iron Law

```
NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST
```

If you haven't completed Phase 1, you cannot propose fixes.

## The Feedback Loop Rule

The feedback loop is the debugging work. Before reading code to build a theory, create or identify a **tight** command that can go red on the user's exact symptom and green when the bug is fixed. A tight loop is fast, deterministic, agent-runnable, and specific enough to catch this bug — not merely "doesn't crash".

When a clean repro is hard, spend disproportionate effort building the loop. Guessing without a red-capable loop is the failure mode this skill exists to prevent.

## When to Use

Use for ANY technical issue:
- Test failures
- Bugs in production
- Unexpected behavior
- Performance problems
- Build failures
- Integration issues

**Use this ESPECIALLY when:**
- Under time pressure (emergencies make guessing tempting)
- "Just one quick fix" seems obvious
- You've already tried multiple fixes
- Previous fix didn't work
- You don't fully understand the issue

**Don't skip when:**
- Issue seems simple (simple bugs have root causes too)
- You're in a hurry (rushing guarantees rework)
- Someone wants it fixed NOW (systematic is faster than thrashing)

- Bukan untuk: code review statis atau audit keamanan tanpa menjalankan kode (pakai `code-review`/`security-audit`), menulis fitur baru tanpa bug (pakai `plan`), atau tuning performa tanpa repro yang bisa diukur (pakai profiler).

## Alur kerja

1. Bangun feedback loop yang **tight**: satu perintah deterministik yang merah pada gejala dan hijau saat fix. Contoh `pytest -x -q tests/test_x.py::test_case`, `npm test -- --run path`, atau script repro kecil.
2. Phase 1 — root cause: baca error lengkap, reproduksi, `git diff`, `git log -p -5`, telusuri aliran data sampai titik gagal.
3. Phase 2 — pattern: cari contoh yang bekerja di repo yang sama; bandingkan perbedaan tepatnya.
4. Phase 3 — hipotesis: satu variabel per percobaan; ubah minimal, jalankan loop, catat merah/hijau.
5. Phase 4 — implementasi: tulis test regresi yang gagal dulu, perbaiki root cause, jalankan test jadi hijau, lalu full suite.
6. Kalau bug muncul di rentang commit: `git bisect start && git bisect bad && git bisect good <sha>` lalu `git bisect run pytest -x -q tests/test_x.py::test_case`.
7. Kalau 3+ perbaikan gagal, hentikan menambal: pertanyakan arsitektur/desain (Phase 4 step 5).

## The Four Phases

You MUST complete each phase before proceeding to the next.

---

## Red Flags — STOP and Follow Process

If you catch yourself thinking:
- "Quick fix for now, investigate later"
- "Just try changing X and see if it works"
- "Add multiple changes, run tests"
- "Skip the test, I'll manually verify"
- "It's probably X, let me fix that"
- "I don't fully understand but this might work"
- "Pattern says X but I'll adapt it differently"
- "Here are the main problems: [lists fixes without investigation]"
- Proposing solutions before tracing data flow
- **"One more fix attempt" (when already tried 2+)**
- **Each fix reveals a new problem in a different place**

**ALL of these mean: STOP. Return to Phase 1.**

**If 3+ fixes failed:** Question the architecture (Phase 4 step 5).

## Quick Reference

| Phase | Key Activities | Success Criteria |
|-------|---------------|------------------|
| **1. Root Cause** | Read errors, reproduce, check changes, gather evidence, trace data flow | Understand WHAT and WHY |
| **2. Pattern** | Find working examples, compare, identify differences | Know what's different |
| **3. Hypothesis** | Form theory, test minimally, one variable at a time | Confirmed or new hypothesis |
| **4. Implementation** | Create regression test, fix root cause, verify | Bug resolved, all tests pass |

## Real-World Impact

From debugging sessions:
- Systematic approach: 15-30 minutes to fix
- Random fixes approach: 2-3 hours of thrashing
- First-time fix rate: 95% vs 40%
- New bugs introduced: Near zero vs common

**No shortcuts. No guessing. Systematic always wins.**

## Detail references
- `references/phase-1-root-cause-investigation.md` — Phase 1: Root Cause Investigation

## Jebakan

- "Quick fix dulu, investigasi nanti" adalah red flag; ini yang skill ini cegah.
- Beberapa perubahan sekaligus: kalau hijau, tidak tahu mana yang memperbaiki.
- Melewati test regresi: bug yang sama datang lagi.
- Flaky test dianggap bukti; jalankan berulang dan isolasi.
- "Probably X" tanpa trace data flow adalah tebakan.
- Loop yang tidak bisa merah berarti loop terlalu longgar; perbaiki repro dulu.
- Bug hilang setelah restart belum tentu fixed (state/cache/urutan startup).
- Menambah `try/except` atau retry menutupi gejala dan mengubah failure mode.
- Loop merah ≠ penyebab benar; pastikan loop gagal karena bug yang sama, bukan lingkungan.

## Verifikasi
- Loop harus terbukti merah sebelum fix dan hijau sesudahnya; simpan output keduanya.
- Uji negatif: kembalikan fix sementara (stash/revert) dan pastikan test kembali merah.
- Jalankan full suite, bukan hanya test baru; 2× untuk menangkap flaky.
- Bandingkan `git diff` akhir: hanya perubahan yang diperlukan untuk root cause.
- Untuk bisect, `git bisect run` harus berhenti di satu commit; verifikasi commit itu memang memperkenalkan bug.

## Sumber
- https://github.com/obra/superpowers/tree/main/skills/systematic-debugging
- https://docs.python.org/3/library/pdb.html
- https://git-scm.com/docs/git-bisect
- https://jvns.ca/blog/2019/06/23/a-few-debugging-resources/

## Rujukan lanjutan
- `references/phase-1-root-cause-investigation.md`
- `references/phase-2-pattern-analysis.md`
- `references/phase-3-hypothesis-and-testing.md`
- `references/phase-4-implementation.md`
- `references/common-rationalizations.md`
- `references/hermes-agent-integration.md`
