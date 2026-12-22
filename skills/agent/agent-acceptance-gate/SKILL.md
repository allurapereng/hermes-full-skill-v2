---
name: agent-acceptance-gate
description: Use when gating a multi-lane diff before commit.
vendor: agent-collab-skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# agent-acceptance-gate

## When to Use

- About to **commit or push** a merged multi-agent / multi-lane diff, or a slice that merges output from subagents or delegates.
- The diff touches **two or more locale variants** of one file stem, adds catalog or listing entries, or states benchmark numbers, release dates, or licenses for named frontier models (a preset is triggered).
- You need an evidence-based verdict — PASS / CONDITIONAL PASS / FAIL — with per-lane status, commands, exit codes, and blockers before authorized delivery.
- Bukan untuk: planning or splitting the work (`agent-task-splitter`), budgeting lanes/context (`agent-context-budget`), or adversarial review of two options (`agent-debate`). Also not for running the implementation agents or deciding retries — that is the orchestrator's job.

The read-only check between "the lanes are done" and "commit or push". It
reconciles results, runs the triggered presets, and returns a verdict. It
never merges, commits, retries, or turns a decline, cancellation, timeout, or
failure into success. Since 0.6.0 it includes the former
`agent-output-reconciler`.

## Inputs

- the lane table or plan: lane ids, roles, scopes, acceptance criteria;
- the job's stated outcome and outside check, if a plan header exists (for
  example from the `aim-higher` skill): the merged result is checked against
  them, not only against each lane's own criteria;
- each lane's returned summary, evidence paths, and log paths;
- the merged diff and the project's verification commands;
- in harness mode, the `TaskCheckpoint` and latest `PolicyDecision`;
- prior human decision records, if any.

Historical provider fields may be read for migration only. Current checks use
lane or task ids and roles.

## Alur Kerja

1. **Step 0 (harness only)** — validate plan, checkpoint, policy. Unreadable or unparsable = fail-closed stop, report it.
2. **Step 1** — reconcile: inventory every planned lane with its distinct state, filter unusable results, compare changed files to declared scopes, bind evidence to task/attempt/baseline, re-run claimed checks.
3. **Step 2** — run every preset whose trigger appears in the diff (table below); a preset that cannot run is a blocker or explicit degraded state, never PASS.
4. **Step 3** — run lane acceptance criteria + merge-level verification on the merged result, check high-severity risks/blockers, cite external facts.
5. Emit the verdict (PASS / CONDITIONAL PASS / FAIL) with evidence; harness mode writes a new immutable record, native mode puts it in the conversation or PR body.

## Step 0: Harness mode only

Validate the plan, checkpoint, and policy before anything else. An unreadable
configured policy, plan, or checkpoint is a fail-closed blocker: stop and
report it. Do not infer missing policy values.

## Step 1: Reconcile

1. Inventory every planned lane. Keep missing, `null`, declined, cancelled,
   timed-out, degraded, and failed as distinct states. Never invent an absent
   result.
2. Filter unusable results out of synthesis and record what was filtered and
   why. A completed prose result is not `null` just because an optional
   structured-output step failed.
3. Compare changed files with each lane's declared scope. Record justified
   transitive changes separately; unexplained drift is FAIL.
4. Bind each result to its task, attempt, and baseline with the
   [task-content evidence review](../../docs/task-content-evidence.md). Stale
   or wrong-task evidence stays unverified. Account for pre-existing dirty
   state and parallel writers before attributing a change. File times alone
   cannot prove or disprove success.
5. Re-run claimed checks or verify their evidence. A "success" with no
   evidence is unverified, and so is a lane return that does not quote its
   acceptance command's actual output.
6. List file collisions, contradictory findings, incompatible assumptions, and
   dependency-order violations.

Report shape: [references/reconciliation_template.md](references/reconciliation_template.md).
Harness mode writes it to scratch; native mode keeps it short in the
conversation or PR body.

## Step 2: Presets (mandatory when triggered)

| Trigger in the diff | Preset |
|---|---|
| two or more locale variants of one file stem | `multi-locale-mirror-sync` |
| new catalog or listing entries | `catalog-entry-add` |
| a named frontier model with a benchmark number, release date, or license claim | `fact-check-frontier-models` |

Presets are declarative review contracts in `presets/`, not an executable
engine; follow their checks. They add to independent review and source
verification and never replace them. If a triggered preset cannot run, report
a blocker or an explicit degraded state, never PASS. Structural parity
(heading counts, line counts, ordering) is not content parity: check meaning
adversarially and quote the passages that disagree.

## Perintah Nyata

```bash
# 0. Harness mode: validasi + evaluasi policy (fail-closed, exit 4 = stop)
agent-collab policy validate --policy "$AGENT_COLLAB_POLICY" --json
agent-collab checkpoint validate --checkpoint .coord/checkpoint.json --json
agent-collab policy evaluate --policy "$AGENT_COLLAB_POLICY" \
  --checkpoint .coord/checkpoint.json --json | jq '{decision,spawn_allowed,reasons}'

# 1. Reconcile: berkas apa yang benar-benar berubah (bukan klaim lane)
git status --porcelain=v1
git diff --name-status "$BASE"..HEAD
git diff --stat "$BASE"..HEAD

# 2. Pre-existing dirty state sebelum menyalahkan lane
git stash list; git diff --name-only | sort > /tmp/gate-dirty.txt

# 3. Cari trigger preset di diff + bandingkan dengan daftar presets
git diff --name-only "$BASE"..HEAD | grep -E '(_[a-z]{2}(-[A-Z]{2})?\.|\blocales?\b)' || true
git diff -U0 "$BASE"..HEAD | grep -n -E 'benchmark|release date|license|MIT|Apache' | head -20
ls presets/

# 4. Jalankan ulang klaim lane (exit code harus ditempel apa adanya)
set -o pipefail
npm test 2>&1 | tail -40; echo "exit=$?"
git diff --check "$BASE"..HEAD

# 5. Bukti yang bisa dilampirkan: berkas + baris, bukan prosa
git diff --name-only "$BASE"..HEAD | xargs -r wc -l | tail -5
```

## Step 3: Verify and decide

1. Run each lane's acceptance criteria and the merge-level verification
   command on the merged result. Never invent missing criteria; mark manual
   checks as manual.
2. Check unresolved high-severity risks and reconciliation blockers.
3. For external facts, cite authoritative sources and say whether each was
   verified locally.
4. Harness mode: evaluate the policy after the gate cycle and write a new
   immutable acceptance record. Never overwrite a prior run or human
   decision.
5. Native mode: put the verdict and its evidence in the conversation or the
   PR body.

All numeric budgets and retry limits come from the canonical policy in harness
mode or from the host in native mode. This skill and its presets do not copy
default values.

## Verdicts

- `PASS`: every required check passed and no blocker remains. Technically
  acceptable; not authorization to merge.
- `CONDITIONAL PASS`: deterministic checks passed, but an explicit human
  action, a degraded optional check, or a documented non-blocking condition
  remains.
- `FAIL`: any required criterion, scope, policy, evidence, preset, or blocker
  check failed.

A human may approve a documented exception, but the original gate record stays
unchanged. The new decision records gate, actor, decision, timestamp,
rationale, and affected action hash. An override never rewrites a failed test
into a passing one. Existing authorization may already cover delivery; do not
ask again just because a review, session, or slice ended. A genuinely new
human gate still needs a separate recorded decision bound to the specific
affected action.

## Jebakan

- **Mengubah kegagalan/timeout/decline menjadi sukses** karena lane lain lolos. Status non-sukses tetap non-sukses; itu inti gerbang ini.
- **Menginventarisasi lane dari ringkasan, bukan plan.** Lane yang hilang/`null`/dibatalkan harus tercantum sebagai state sendiri, bukan dihilangkan.
- **Menganggap paritas struktural = paritas isi.** Jumlah heading/baris sama bukan bukti makna sama; kutip bagian yang bertentangan.
- **Percaya "success" tanpa bukti.** Lane yang tidak mengutip keluaran perintah acceptance-nya = unverified.
- **Menghitung perubahan pre-existing/dirty sebagai milik lane.** Cek `git status` sebelum mengatribusikan; waktu berkas bukan bukti.
- **Preset terpicu tapi tidak dijalankan.** Itu blocker/degraded, bukan PASS.
- **Memakai field provider historis** untuk keputusan baru; kontrak kini memakai lane/task id dan role.
- **Menulis ulang record penerimaan lama** atau menganggap PASS = izin merge. PASS hanya "technically acceptable".

## Output

- verdict;
- per-lane status and criterion results, including filtered or missing lanes;
- scope and preset results;
- commands with exit codes, bounded excerpts, and artifact paths;
- risks, degraded checks, and blockers;
- pending or recorded human decision reference;
- in harness mode, also the run ID, timestamp, plan, checkpoint, and policy
  references, and the action hash that any later human decision binds to.

Coordination scratch is gitignored by default. Promote only an explicitly
required checkpoint snapshot, shipping artifact, or acceptance record. See
[references/acceptance_checklist.md](references/acceptance_checklist.md) for
the verification taxonomy.

## Prohibitions

- Do not run implementation agents or decide retries.
- Do not mutate source, the plan, checkpoint history, or canonical memory.
- Do not overwrite prior acceptance or human-decision records.
- Do not treat agent consensus as evidence.
- Do not commit, merge, push, release, or delete branches.

## Verifikasi

- Setiap perintah acceptance dijalankan ulang dan exit code-nya ditempel; "sudah dicek" tanpa keluaran tidak dihitung.
- Uji satu kasus gagal yang disengaja (mis. ubah satu berkas di luar scope) → verdict harus FAIL, bukan PASS.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://github.com/WenyuChiou/agent-collab-skills — upstream skill + harness `agent-collab` (repo MIT).
- https://github.com/WenyuChiou/agent-collab-skills/blob/main/docs/public-harness-contract.md — kontrak policy/checkpoint/decision dan aturan fail-closed.
- https://git-scm.com/docs/git-diff — `--name-status`, `--check`, `--stat` untuk bukti scope/diff.
- https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/about-pull-request-reviews — menaruh verdict + bukti di PR body.
