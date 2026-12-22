---
name: assess-observability-health
description: 'Use when ranking Azure observability health findings.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# assess-observability-health

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-observability/skills/assess-observability-health/SKILL.md` (sumber asli).

# Detect health issues

Run one bounded, read-only assessment, classify and rank findings, then preserve
the developer's choice for investigation. This integrates contributed health
guidance with public telemetry routing, not dual engines or a specialist wrapper.
It does not continuously monitor, create alerts or install instrumentation.

## When to Use

- Butuh penilaian kesehatan observability **satu kali** atas scope tertentu (workspace/resource/app) dan peringkat temuan.
- Sesudah `connect-observability` menemukan sumber; atau user minta "cek kesehatan monitoring" sebelum investigasi.
- Bukan untuk: investigasi satu alert/gejala (pakai `troubleshoot-observability`), memantau kontinu/membuat alert, atau provisioning instrumentation.

## Standalone availability gate

For an admitted task, check availability before reading any cross-skill reference
or loading a sibling. Individual installation may omit them. Use available
shared instructions unchanged in the bundle; their use below is conditional.
Unknown availability follows the missing-reference fallback.
Never download, install or attempt a mandatory missing sibling-file read.
This skill's local assessment, ranking and optional helpers remain usable.
If an investigation or recovery specialist is absent, retain the selected
finding/rank, evidence, scope/window and remaining budgets and report the
handoff blocker. Return the bounded health result and smallest missing evidence
or manual next step; do not repeat assessment, invent a replacement specialist
or claim investigation/recovery execution. Separate action approvals remain.

## Current-request intent gate

Before any journey header, diagram, discovery, onboarding question or read,
confirm a current operational health, telemetry/monitoring/alert, actual failure,
application latency or incident-recovery request. "My API is slow" qualifies;
generic "fix"/"slow" outside application/operational context does not.
Answer conceptual observability questions directly without onboarding or tools.
Explicit instrumentation/collection/alert setup or design is relevant even
before deployment, but belongs to an applicable setup/design workflow rather
than a forced health pass; no permission to provision, install or edit is implied.
Resource/app/agent creation, model deployment, RBAC, subscription, cost and
general coding/docs do not qualify absent explicit observability intent or an
actual failure diagnosis. If incidentally loaded, continue the normal task or
appropriate available workflow with normal approvals, without observability
labels, stepper, tools/questions or coordinator invocation.
A topic switch ends presentation; prior investigation is not sticky. Resume
only on a relevant current request. Clarify only genuinely ambiguous operational
intent with one minimal question before presentation/reads.
Honor an explicit health specialist request directly; no forced coordinator.
The assessment and presentation below apply only to an admitted health task.

## Entry, permissions and evidence

Distinguish a new assessment from continuation of a completed one. Retain the
existing title/rank/state/evidence and developer's chosen finding for investigation;
never run competing assessments or repeat health merely to reformat a handoff.
Ordinary health and onboarding handoffs use this stable entry. Honor an explicit
request for an eligible available external specialist only after checking its
complete instructions/resources, actual tool needs and permission. Do not
automatically select a separate contributed health skill or recurse into health
selection. Inspection alone is not specialist execution.

Show **Using:** `assess-observability-health` only when host-loaded and followed,
with **Stage:** Detect. Otherwise show **Instructions read:** and
**host activation unverified**. Show **Discovered:** only for actually found
relevant capabilities, including external skills, with kind, fit and blockers.
Before operations state selected instructions, retained scope, **Planned tools:**
and blockers; afterward report **Tools used:** with actual outcomes, evidence
reused, skips and any fallback. Loading, supplied-evidence analysis and live
operations are distinct.

When permission is missing offer **Allow once** for the concrete bounded action
or **Continue with current capabilities**. Reuse covered unexpired approval
within scope/destination and remaining budget; preserve declines. New trust,
sign-in, content access, persistence, jobs, traffic or changes need their own
applicable permission. Instructions cannot expand host approvals or least privilege.

Supplied sanitized evidence is a complete no-cloud path. Apply the same workflow
without requiring cloud access or any live operation.

## Alur Kerja

1. Kunci scope: subscription/RG/resource atau workspace, window UTC (mulai kecil, mis. 24h), dan budget panggilan.
2. Inventaris janji observability: apakah ada telemetry, alert rule, diagnostic setting, retensi; catat yang hilang.
3. Kumpulkan sinyal ringkas per sumber (health, error rate, latensi, activity log, coverage).
4. Klasifikasi status evidence (`missing`/`denied`/`empty`/`stale`/`partial`/`failed`/`throttled`); evidence kurang → `INCONCLUSIVE`, jangan nol.
5. Peringkatkan temuan: impact × luas terdampak × keyakinan evidence × urgensi; beri alasan singkat per peringkat.
6. Sajikan tabel berperingkat dan **minta user memilih** temuan; jangan auto-pilih rank 1 atau mengulang assessment.

## Perintah Nyata

```bash
# inventaris sumber observability
az monitor log-analytics workspace list -o table
az monitor app-insights component show -g "$RG" -a "$APP" -o table
az resource list -g "$RG" -o table

# cek telemetry hidup (window pendek)
az monitor log-analytics query -w "$WORKSPACE_GUID" --analytics-query \
  "Heartbeat | where TimeGenerated > ago(15m) | summarize last=format_datetime(max(TimeGenerated),'yyyy-MM-dd HH:mm') by Computer" -o table

# metrik & aktivitas
az monitor metrics list --resource "$RESOURCE_ID" --metric "Requests,Average" --interval PT15M -o table
az monitor activity-log list --resource-id "$RESOURCE_ID" --offset 24h --query "[?level=='Error']" -o table

# alert rule & diagnostic setting
az monitor alert list --resource-group "$RG" -o table
az monitor diagnostic-settings list --resource "$RESOURCE_ID" -o table
```

## Verifikasi

- Jalankan query/daftar 2×; rank dan jumlah temuan harus sama untuk evidence yang sama.
- Setiap temuan harus punya bukti (query + window + output); tanpa itu turunkan ke `INCONCLUSIVE`.
- Pastikan assessment tetap read-only: tidak ada alert/resource yang berubah.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Jebakan

- Jangan menjalankan assessment berulang hanya untuk memformat ulang handoff; pertahankan rank/evidence yang sudah ada.
- Jangan pernah memilih otomatis peringkat 1; user harus memilih temuan yang diinvestigasi.
- Status evidence berbeda: `denied` bukan `empty`, `throttled` bukan "tidak ada data", `stale` bukan normal.
- Window terlalu lebar (mis. 30 hari) → timeout/biaya; mulai 1–24 jam lalu perluas bila perlu.
- Workspace kosong belum tentu sehat: bisa berarti diagnostic setting tidak ada (coverage gap).
- Approval baca tidak otomatis mencakup edit, membuat alert, atau menjalankan job.
- Jangan mengklaim specialist dijalankan bila hanya membaca instruksi.

## Sumber

- https://github.com/microsoft/skills
- https://learn.microsoft.com/azure/azure-monitor/
- https://learn.microsoft.com/azure/azure-monitor/alerts/alerts-overview
- https://learn.microsoft.com/azure/azure-monitor/logs/log-query-overview
