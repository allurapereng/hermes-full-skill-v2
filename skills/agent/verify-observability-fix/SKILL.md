---
name: verify-observability-fix
description: 'Use when verifying an observability fix from evidence.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# verify-observability-fix

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-observability/skills/verify-observability-fix/SKILL.md` (sumber asli).

# Validate recovery

Experimental, narrow recovery-verification specialist. Instructions guide host
behavior; they are **not host enforcement**. Host approvals, restricted tools,
and least privilege remain necessary. Skill discovery is not guaranteed routing
or deterministic sibling-skill invocation.

## Standalone availability gate

For an admitted task, check availability before reading any cross-skill reference
or loading a sibling. Individual installation may omit them. Use available
shared instructions unchanged in the bundle; their use below is conditional.
Unknown availability follows the missing-reference fallback.
Never download, install or attempt a mandatory missing sibling-file read.
If shared next-action guidance is absent, run only this local supplied-evidence
comparison and return its status, agreed thresholds, guardrails and gaps.
Ask for the smallest missing comparable evidence or offer one unexecuted
plan-review question when supported; no diagnosis, new reads or edits follow.
Missing follow-up specialists are explicit handoff blockers, not recovery proof.

## Current-request intent gate

Before any journey header, diagram, discovery, onboarding question or read,
confirm the current request is operational incident recovery, not generic "fix"
validation. Other telemetry, monitoring, alerting, health, actual failure or
application latency questions can use the appropriate available specialist
directly without forcing this comparator or coordinator.
Answer conceptual observability questions directly without onboarding/tools.
Explicit instrumentation/collection/alert design or setup is relevant even
before deployment, but requires an applicable design/setup workflow and normal
approvals, never a recovery pass or implicit permission to provision/install/edit.
Generic "fix"/"slow" outside application/operational context is insufficient.
Resource/app/agent creation, model deployment, RBAC, subscription, cost and
general coding/docs are unrelated absent explicit observability intent or actual
failure diagnosis. If incidentally loaded, continue the normal task or appropriate
available workflow with normal approvals: no observability labels, stepper,
tools/questions or coordinator invocation.
A topic switch ends presentation; prior investigation is not sticky. Resume only
on a relevant current request. Clarify only genuinely ambiguous operational
intent with one minimal question before presentation/reads.

Only for an admitted recovery task, at the top of substantive answers, show **Using:** `verify-observability-fix`
only when host-loaded and being followed, plus **Stage:** Validate. For local
instruction review use **Instructions read:** and **host activation unverified**.
Show **Discovered:** only for a relevant skill/tool/MCP actually found, including
external skills; state its kind, fit and unverified prerequisites. Discovery
and loading are not tool execution or permission. Propose a concrete next action
and ask **Allow once** or **Continue with current capabilities** when permission
is missing; reuse unexpired covered approval within scope, destination and
remaining budget, and preserve declines. Any collection/setup/write belongs to
a separately approved workflow, never this evidence-only comparison.
Use **Planned tools:** before execution and **Tools used:** only afterward,
with actual outcomes; no discovery label authorizes Azure reads here.

## Entry from an investigation or change

Follow [the result-to-next-action contract](references/shared/next-actions.md).
A proposed or approved plan without an actual confirmed change stays at
**Guide an approved fix**; do not start verification or label it recovered.
Confirm the change is effective in the scope being verified. A local edit or
local unit validation does not establish deployed behavior. Local-only changes
can be compared using supplied local evidence without requiring cloud deployment;
no new tests, traffic or reads follow automatically.
After an actual approved change, accept an offered comparison or reuse an already accepted verification request without another prompt. A yes/"continue" permits comparison of existing explicitly supplied evidence only — not new reads, jobs, traffic or saving. Missing or stale evidence, or unagreed criteria, blocks the comparison: ask for the smallest missing comparable evidence, then re-compare.

## When to Use

- Verify that an approved observability fix actually changed telemetry (error rate, latency, alert firing)
- Compare before/after evidence for a change already deployed, using only supplied data
- Confirm a recovery claim is backed by agreed thresholds instead of anecdote
- **Bukan untuk:** mendesain instrumentasi/alert, membuat dashboard, mengubah resource Azure, atau mendiagnosis insiden baru — itu alur terpisah dengan persetujuan sendiri.

## Alur kerja

1. Tetapkan dulu bahwa ini **recovery verification**, bukan "fix validation" generik atau pertanyaan konsep.
2. Kumpulkan bukti yang sudah diberikan: sebelum (`T0..T1`) dan sesudah (`T1..T2`), metrik yang sama, filter yang sama.
3. Sepakati ambang dan jendela waktu; tulis eksplisit. Tanpa ambang, status = `unverified`.
4. Bandingkan angka agregat (p95, error rate, jumlah alert). Untuk sinyal berisik, pakai median/agregat per interval, bukan satu sampel.
5. Keluarkan status: `recovered` / `not recovered` / `inconclusive` + guardrail + gap bukti.
6. Jangan membaca resource baru, menjalankan query baru, atau mengubah apa pun tanpa persetujuan eksplisit.

## Perintah nyata

```bash
# Ambil jendela metrik yang sama sebelum & sesudah perubahan
az monitor metrics list --resource "$RESOURCE_ID" --metric "Percentage CPU" \
  --interval PT5M --start-time "$T0" --end-time "$T2" -o table

# Jumlah error per 5 menit dari Log Analytics (jendela sebelum + sesudah)
az monitor log-analytics query -w "$WORKSPACE_ID" --analytics-query \
  "AppRequests | where TimeGenerated between (datetime($T0) .. datetime($T2)) | summarize c=count() by bin(TimeGenerated, 5m), Success"

# Apa yang berubah di jendela itu (bukti perubahan)
az monitor activity-log list --offset 1h -o table
```

## Jebakan

- Edit lokal atau unit test hijau **bukan** bukti perilaku ter-deploy.
- Bukti basi (stale) atau tidak sebanding (metrik/filter beda) → `inconclusive`, bukan `recovered`.
- "Yes"/"continue" hanya mengizinkan perbandingan bukti yang sudah diberikan — bukan izin query baru.
- Approval punya cakupan: scope, tujuan, dan sisa budget; jangan dipakai ulang untuk aksi lain.
- Traffic rendah membuat error rate naik-turun alami; laporkan jumlah absolut + interval, atau gunakan baseline yang sebanding.
- Sibling skill/reference bisa tidak terpasang — jangan unduh atau paksa baca file yang tidak ada; pakai perbandingan bukti lokal saja.

## Verifikasi

- Hitung ulang agregat dari data mentah yang sama 2×; hasil harus identik.
- Tunjukkan potongan bukti sebelum dan sesudah berdampingan di jawaban.
- Uji satu kasus bukti tidak lengkap → harus keluar `inconclusive`, bukan `recovered`.

## Sumber

- https://learn.microsoft.com/azure/azure-monitor/overview
- https://learn.microsoft.com/azure/azure-monitor/alerts/alerts-overview
- https://github.com/microsoft/skills
