---
name: diagnosing-bugs
description: "Use when a hard bug or slowdown resists a quick fix."
vendor: ok-skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Diagnosing Bugs

## Pemicu

- Bug sulit, intermiten, atau butuh loop reproduksi yang belum ada.
- Regresi performa setelah perubahan.
- Butuh repro minimal untuk dijadikan tes regresi.

**Bukan untuk:** bug yang penyebabnya sudah jelas dan fix-nya sepele; review diff sebelum commit (`requesting-code-review`); insiden live yang butuh rollback dulu.

## When to Use
Diagnosis loop for hard bugs and performance regressions.

A discipline for hard bugs. Skip phases only when explicitly justified.

When exploring the codebase, read `GLOSSARY.md` (if it exists) to get a clear mental model of the relevant modules, and check ADRs in the area you're touching.


## Redact

This skill has you show commands, outputs and captured artifacts. **Redact every secret first**: write `<REDACTED>` in its place. Build loops against env vars, so the credential stays in the environment rather than in what you show. Captured artifacts carry auth headers: quote only the lines that carry the signal.

If the redacted output is not enough to diagnose the bug, say so and ask the user.

## Phase 2: Reproduce + minimise

Run the loop. Watch it go red as the bug appears.

Confirm:

- [ ] The loop produces the failure mode the **user** described, not a different failure that happens to be nearby. Wrong bug = wrong fix.
- [ ] The failure is reproducible across multiple runs (or, for non-deterministic bugs, reproducible at a high enough rate to debug against).
- [ ] You have captured the exact symptom (error message, wrong output, slow timing) so later phases can verify the fix actually addresses it.

### Minimise

Once it's red, shrink the repro to the **smallest scenario that still goes red**. Cut inputs, callers, config, data, and steps **one at a time**, re-running the loop after each cut, and keep only what's load-bearing for the failure.

Why bother: a minimal repro shrinks the hypothesis space in Phase 3 (fewer moving parts left to suspect) and becomes the clean regression test in Phase 5.

Done when **every remaining element is load-bearing**: removing any one of them makes the loop go green.

Do not proceed until you have reproduced **and** minimised.

## Phase 3: Hypothesise

Generate **3–5 ranked hypotheses** before testing any of them. Single-hypothesis generation anchors on the first plausible idea.

Each hypothesis must be **falsifiable**: state the prediction it makes.

> Format: "If <X> is the cause, then <changing Y> will make the bug disappear / <changing Z> will make it worse."

If you cannot state the prediction, the hypothesis is a vibe: discard or sharpen it.

**Show the ranked list to the user before testing.** They often have domain knowledge that re-ranks instantly ("we just deployed a change to #3"), or know hypotheses they've already ruled out. Cheap checkpoint, big time saver. Don't block on it; proceed with your ranking if the user is AFK.

## Phase 4: Instrument

Each probe must map to a specific prediction from Phase 3. **Change one variable at a time.**

Tool preference:

1. **Debugger / REPL inspection** if the env supports it. One breakpoint beats ten logs.
2. **Targeted logs** at the boundaries that distinguish hypotheses.
3. Never "log everything and grep".

**Tag every debug log** with a unique prefix, e.g. `[DEBUG-a4f2]`. Cleanup at the end becomes a single grep. Untagged logs survive; tagged logs die.

**Perf branch.** For performance regressions, logs are usually wrong. Instead: establish a baseline measurement (timing harness, `performance.now()`, profiler, query plan), then bisect. Measure first, fix second.

## Phase 5: Fix + regression test

Write the regression test **before the fix**, but only if there is a **correct seam** for it.

A correct seam is one where the test exercises the **real bug pattern** as it occurs at the call site. If the only available seam is too shallow (single-caller test when the bug needs multiple callers, unit test that can't replicate the chain that triggered the bug), a regression test there gives false confidence.

**If no correct seam exists, that itself is the finding.** Note it. The codebase architecture is preventing the bug from being locked down. Flag this for the next phase.

If a correct seam exists:

1. Turn the minimised repro into a failing test at that seam.
2. Watch it fail. If you forced the red by mutating code or a fixture, `diff` against a pristine copy to prove the mutation landed before you trust it.
3. Apply the fix.
4. Watch it pass.
5. Re-run the Phase 1 feedback loop against the original (un-minimised) scenario.

## Phase 6: Cleanup

Required before declaring done:

- [ ] Original repro no longer reproduces (re-run the Phase 1 loop)
- [ ] Regression test passes (or absence of seam is documented)
- [ ] All `[DEBUG-...]` instrumentation removed (`grep` the prefix)
- [ ] Throwaway prototypes deleted (or moved to a clearly-marked debug location)
- [ ] The hypothesis that turned out correct is stated in the commit / PR message, so the next debugger learns

## Alur kerja

1. Phase 1 — bangun feedback loop cepat & deterministik (`references/phase-1-build-a-feedback-loop.md`; bug HITL pakai `scripts/hitl-loop.template.sh`).
2. Phase 2 — reproduksi lalu minimalkan; loop harus merah dulu, tiap sisa elemen load-bearing.
3. Phase 3 — tulis 3–5 hipotesis falsifiable lengkap dengan prediksi, tunjukkan ranking ke pengguna.
4. Phase 4 — instrumentasi satu variabel sekali jalan; prefer debugger; tag log `[DEBUG-xxxx]`.
5. Phase 5 — tes regresi di seam yang benar sebelum fix; tanpa seam, catat sebagai temuan.
6. Phase 6 — cleanup: loop hijau, hapus semua `[DEBUG-`, hapus prototipe, tulis hipotesis benar di pesan commit.

## Perintah nyata

```bash
bash scripts/hitl-loop.template.sh
python3 -m pytest -q tests/test_export.py::test_export_csv -x --tb=short
git bisect start HEAD <good-sha> && git bisect run python3 -m pytest -q tests/test_export.py
grep -rn "\[DEBUG-" . --include='*.py'
python3 -m cProfile -s cumtime app.py | head -20
python3 -X faulthandler -m pytest -q --tb=short
```

## Jebakan

- Wrong bug = wrong fix: pastikan failure mode sama dengan yang dilaporkan pengguna.
- Jangan fix sebelum repro minimal; setiap elemen harus load-bearing.
- Satu hipotesis = anchoring; paksa 3–5 sebelum menyentuh kode.
- "Log everything and grep" dilarang; pakai breakpoint/REPL dulu.
- Log tanpa tag unik tidak bisa dibersihkan; grep bersih hanya dengan prefix.
- Tes di seam dangkal memberi false confidence — lebih baik catat tidak ada seam.
- Perf: ukur baseline sebelum menebak; log biasanya bukan alat yang tepat.
- Redact rahasia: tulis `<REDACTED>`, bangun loop dari env var.

## Verifikasi

- Jalankan `scripts/hitl-loop.template.sh` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/phase-1-build-a-feedback-loop.md` — Phase 1: Build a feedback loop

## Sumber

- https://git-scm.com/docs/git-bisect — bisect untuk regresi yang masuk lewat commit
- https://docs.python.org/3/library/pdb.html — breakpoint dan inspeksi REPL
- https://en.wikipedia.org/wiki/Minimal_reproducible_example — prinsip repro minimal
- https://developer.chrome.com/docs/devtools/performance/overview — baseline performa di browser
