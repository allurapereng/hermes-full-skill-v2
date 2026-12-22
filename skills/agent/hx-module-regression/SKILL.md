---
name: module-regression
description: 'Use when auditing cross-module regression ledgers.'
vendor: impor-ecc
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# module-regression

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/module-regression/SKILL.md` (sumber asli).

# Module Regression Ledger

## When to Activate

- The repository has at least three interdependent modules, or a previous change to A has broken B.
- A change modifies a module's externally observable behavior and must prove both that module and downstream consumers still work.
- The project already has executable tests or reconciliation commands that should be organized by dependency.

## Anti-Patterns

- Creating a regression ledger for a small repository with no cross-module dependencies.
- Guessing dependencies manually or treating one scan as permanent truth.
- Replacing executable acceptance-command exit codes with model review.

## Related Skills

- `test-collaboration`: TEST-IDs, test assets, and defect-regression evidence.
- `ai-regression-testing`: executable regression tests derived from important defects.
- `contract-first`: cross-service or cross-client contract verification.
- `change-impact`: pre- and post-implementation blast-radius analysis.

## Problem

In large projects, modules depend on one another. People and agents often verify only the changed module while downstream consumers fail silently. The defect appears days later when an aggregate, export, or external behavior is wrong.

The remedy is a **regression ledger** (`REGRESSION.md`) plus a deterministic audit: after any relevant change, run the changed module and all affected downstream consumers. Delivery requires every command to pass.

## Three Required Fields per Module

```markdown
## Module 03 — Shop Data Cleaning
Downstream consumers: 05-aggregation, 07-final-export
Dependency evidence: `<repository dependency graph or reproducible scan command>`
Regression acceptance command: `pytest tests/test_03.py && python scripts/reconcile.py --module 03`
Propagation rule: external behavior change → run 05 and 07; internal-only change with a green module check → downstream may be exempted
```

1. **Downstream consumers** — derive them from the repository's dependency graph, build tooling, or a reproducible import/call scan, and record the command or tool. Extraction differs by ecosystem; this skill does not pretend a universal scanner can parse every language. Mark edges `unverified` when they cannot be established mechanically. An affected unverified edge blocks an all-green verdict until a human confirms its scope or the related module is included in the run.
2. **Regression acceptance command** — the ledger's core asset. Each module needs an executable command that proves it still works: tests, reconciliation scripts, or golden-sample diffs. Without it, the audit collapses into “the model looked and found no problem.”
3. **Propagation rule** — state which downstream modules must run after a change and when an exemption is justified.

## Connection to TESTS.md

`REGRESSION.md` does not maintain business rules or test gaps. It references stable TEST-IDs from the test-registry artifact:

```markdown
Related test points: TEST-ORDER-001, TEST-REFUND-003
```

- What rules must be protected, their coverage state, and the evidence location belong to `test-collaboration` and the test registry.
- Which modules and commands must rerun after a change belong to this skill and the regression ledger.
- The current session plans the ledger commands. Once authorized by the user or existing task scope, the trusted host executes them and returns exit codes. This skill adds no dedicated agent or slash command.

## Ledger Discipline

- Prefer **reconciliation-style** acceptance commands over assertion-only checks. External facts such as golden samples, upstream totals, and accounting relationships are harder to weaken accidentally than mocks or loose assertions.
- Refresh downstream lists only from reproducible evidence. When dependencies change, rerun the recorded repository tool or scan; do not hand-edit an edge without evidence.
- Keep the ledger at the repository root or under `docs/`, and link it from the project's instruction/map artifact so it does not become an orphan.

## Audit Flow

Invoke `module-regression` through the host's skill entry point, such as `$module-regression` in Codex. The current session plans and reports the audit. Repository commands run through the trusted host runner within existing user authorization; ask only when a command needs new permissions or touches production data.

## When to Use — kapan dipakai

- Repo punya minimal tiga modul yang saling bergantung, atau perubahan A pernah merusak B.
- Perubahan mengubah perilaku eksternal modul dan harus membuktikan modul + konsumen downstream masih jalan.
- Repo sudah punya test/reconciliation command yang perlu diorganisir per dependensi.
- Bukan untuk: repo kecil tanpa dependensi lintas modul, single-module unit test, atau analisis dampak sebelum implementasi (`change-impact`).

## Alur kerja

1. Inventaris modul dan edge downstream dari dependency graph/tool reproducible (`import` scan, build graph); catat perintahnya.
2. Tulis `REGRESSION.md` dengan tiga field per modul: downstream consumers, dependency evidence, regression acceptance command + propagation rule.
3. Pastikan acceptance command executable (pytest/reconcile/golden diff), bukan penilaian model.
4. Jalankan modul yang berubah + semua downstream; verdict hanya dari exit code.
5. Tandai edge yang tidak bisa dibuktikan sebagai `unverified`; all-green diblok sampai edge dikonfirmasi atau modulnya ikut dijalankan.

## Perintah

```bash
rg -n "^(import|from) " modules | sort
git diff --name-only HEAD~1 | rg '^modules/'
pytest tests/test_03.py && python scripts/reconcile.py --module 03
rg -n "Downstream consumers|Regression acceptance command" REGRESSION.md
```

## Jebakan

- Membuat ledger untuk repo kecil tanpa dependensi; menambah birokrasi tanpa nilai.
- Menebak edge downstream secara manual; satu scan tidak otomatis kebenaran permanen.
- Mengganti exit code acceptance command dengan review model — audit jadi opini.
- Hanya menjalankan test modul yang berubah; downstream gagal diam-diam.
- Mengabaikan edge `unverified` lalu mengklaim all-green.
- Assertion longgar/mock berlebihan; lebih baik rekonsiliasi angka/golden sample.
- Mengedit edge tanpa bukti; rerun tool/scan kalau dependensi berubah.
- Ledger jadi orphan: tidak dilink dari instruksi/map repo.

## Verifikasi

- Jalankan acceptance command 2×; exit code harus sama.
- Uji satu modul downstream dengan kegagalan buatan; verdict harus gagal, bukan lolos.
- Setiap edge punya bukti (perintah/tool) atau label `unverified`; tidak ada edge karangan.

## Sumber

- https://docs.pytest.org/en/stable/
- https://martinfowler.com/bliki/TestPyramid.html
- https://github.com/affaan-m/ECC
