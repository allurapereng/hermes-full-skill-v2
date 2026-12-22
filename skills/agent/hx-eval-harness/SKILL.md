---
name: eval-harness
description: 'Use when evals measure agent task pass/fail with pass@k.'
vendor: impor-ecc
version: 1.1.0
author: hermes
license: MIT
tags: [eval, pass@k, regression, agent, benchmark, ecc]
triggers: [eval harness, pass@k, eval-driven development, regression eval agent]
dependencies: [module-regression]
metadata:
  hermes:
    category: agent
    tags: [eval, pass@k, regression, agent, benchmark, ecc]
    related_skills: [judge-calibration, agent-acceptance-gate, benchmark-methodology]
---

# eval-harness

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/eval-harness/SKILL.md` (sumber asli).

# Eval Harness Skill

Use eval-driven development (EDD) to define expected behavior and measure changes in Codex or project workflows.

## When to Activate

- Setting up eval-driven development (EDD) for AI-assisted workflows
- Defining pass/fail criteria for agent task completion
- Measuring agent reliability with pass@k metrics
- Creating regression test suites for prompt or agent changes
- Benchmarking agent performance across model versions

## Philosophy

Eval-Driven Development treats evals as the "unit tests of AI development":
- Define expected behavior BEFORE implementation
- Run evals continuously during development
- Track regressions with each change
- Use pass@k metrics for reliability measurement

## Eval Types

### Capability Evals
Test whether the workflow can meet a new requirement.
```markdown
[CAPABILITY EVAL: feature-name]
Task: Description of what the agent should accomplish
Success Criteria:
  - [ ] Criterion 1
  - [ ] Criterion 2
  - [ ] Criterion 3
Expected Output: Description of expected result
```

### Regression Evals
Ensure changes don't break existing functionality:
```markdown
[REGRESSION EVAL: feature-name]
Baseline: SHA or checkpoint name
Tests:
  - existing-test-1: PASS/FAIL
  - existing-test-2: PASS/FAIL
  - existing-test-3: PASS/FAIL
Result: X/Y passed (previously Y/Y)
```

## Grader Types

### 1. Code-Based Grader
Prefer deterministic checks for requirements that can be expressed as assertions. Use the project's available tools to check the relevant files, run targeted tests, or verify a build. Preserve command exit statuses and each grader outcome.

### 2. Model-Based Grader
Use an available, authorized model grader for open-ended outputs. Give it the same rubric and synthetic fixture for the baseline and candidate.
```markdown
[MODEL GRADER PROMPT]
Evaluate the following code change:
1. Does it solve the stated problem?
2. Is it well-structured?
3. Are edge cases handled?
4. Is error handling appropriate?

Score: 1-5 (1=poor, 5=excellent)
Reasoning: [explanation]
```

### 3. Human Grader
Flag for manual review:
```markdown
[HUMAN REVIEW REQUIRED]
Change: Description of what changed
Reason: Why human review is needed
Risk Level: LOW/MEDIUM/HIGH
```

## Metrics

### pass@k
"At least one success in k attempts"
- pass@1: First attempt success rate
- pass@3: Success within 3 attempts
- Typical target: pass@3 > 90%

### pass^k
"All k trials succeed"
- Higher bar for reliability
- pass^3: 3 consecutive successes
- Use for critical paths

## Eval Workflow

### 1. Define (Before Coding)

Use synthetic fixtures. Record the fixtures, grader, expected outcomes, and success thresholds before running the baseline.

```markdown
## EVAL DEFINITION: feature-xyz

### Capability Evals
1. Can create new user account
2. Can validate email format
3. Can hash password securely

### Regression Evals
1. Existing login still works
2. Session management unchanged
3. Logout flow intact

### Success Metrics
- pass@3 > 90% for capability evals
- pass^3 = 100% for regression evals
```

### 2. Implement
Write code to pass the defined evals.

### 3. Evaluate

Find the existing local evaluation command in the project's documentation, scripts, or task configuration. Inspect its scope and run the applicable cases from the project directory. Compare the baseline and candidate with the same fixtures, rubric, configuration, and trial budget.

If the evaluator is unavailable or refuses to run, record the reason. Use available focused checks where appropriate and label their results separately. Respect the evaluator's isolation controls and distinguish static inspection from a candidate run.

### 4. Report
```markdown
EVAL REPORT: feature-xyz
Baseline: [revision or checkpoint]
Candidate: [revision or working-tree change]
Evaluator and configuration: [local command, grader, fixture set]
Capability results: [baseline and candidate outcomes]
Regression results: [baseline and candidate outcomes]
Trials and metrics: [counts and pass@k or pass^k where measured]
Missing or skipped checks: [reason and scope]
Evidence: [project-relative report or relevant output]
```

## Project Evidence

Follow the project's existing conventions for definitions, fixtures, baselines, and reports. If it has no eval storage convention, include the sco

## When to Use
- Menyiapkan eval-driven development untuk workflow AI-assisted.
- Mendefinisikan kriteria lulus/gagal penyelesaian tugas agen.
- Mengukur reliabilitas dengan pass@k/pass^k; membuat regression suite untuk perubahan prompt/agent.
- Membandingkan performa agen antar versi model.

Bukan untuk: unit test deterministik biasa (pakai test runner proyek), atau benchmark publik model (pakai harness eksternal) — di sini eval untuk task/proyek Anda sendiri.

## Alur kerja
1. Define sebelum coding: capability eval + regression eval, fixture sintetis, rubric, ambang (pass@3 > 90%, pass^k = 100% untuk critical).
2. Implement perubahan.
3. Evaluate: cari perintah eval lokal proyek; jalankan baseline dan kandidat dengan fixture, rubric, config, budget trial sama.
4. Grader: code-based (deterministik) → model-based (rubric) → human (flag LOW/MED/HIGH).
5. Hitung metrik; catat yang gagal/skipped beserta alasan.
6. Report dengan format EVAL REPORT; simpan di repo.

## Perintah nyata
```bash
rg -n "eval|benchmark" package.json Makefile pyproject.toml README.md 2>/dev/null | head -20
git rev-parse HEAD
git diff --stat
python3 - <<'PY'
import math
def pass_at_k(n, c, k):
    return 1.0 if n - c < k else 1 - math.comb(n - c, k) / math.comb(n, k)
print(pass_at_k(10, 8, 3))  # 10 trial, 8 sukses, k=3
PY
```

## Jebakan
- Baseline dan kandidat dijalankan dengan fixture/rubric berbeda → tidak sebanding.
- Satu trial saja → tidak bisa klaim pass@k; butuh beberapa trial dengan budget sama.
- Model grader diberi fixture berbeda antara baseline dan kandidat.
- Mencampur hasil static inspection dengan run kandidat.
- Menyembunyikan evaluator yang gagal/refuse: catat alasannya dan beri label terpisah.
- Regression eval diturunkan ambangnya tanpa alasan.
- Lupa mencatat commit/checkpoint baseline.
- `pass@k` hanya "minimal satu sukses dalam k percobaan"; `pass^k` menuntut semua sukses.

## Verifikasi
- Laporan memuat baseline, kandidat, evaluator+config, hasil capability & regression, trial, missing checks, evidence.
- Ulang evaluasi 2× pada kandidat → metrik dalam rentang variasi wajar; code-based grader deterministik.
- `git rev-parse HEAD` cocok dengan baseline di laporan.
- Semua fixture sintetis (tidak ada PII).

## Sumber
- https://github.com/affaan-m/ECC
- https://arxiv.org/abs/2107.03374
- https://platform.openai.com/docs/guides/evals
