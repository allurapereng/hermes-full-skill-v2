---
name: troubleshoot-observability
description: 'Use when troubleshooting Azure Monitor telemetry.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# troubleshoot-observability

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-observability/skills/troubleshoot-observability/SKILL.md` (sumber asli).

# Azure Observability skill plugin

Copilot chooses the next useful step; available tools execute approved operations.
This is instruction-guided routing, not a diagnostics engine or permission sandbox.

## When to Use

- Ada gejala operasional yang sedang berjalan: API lambat, error rate naik, deployment gagal, alert berbunyi.
- Butuh menelusuri satu temuan/sumber telemetry tertentu (bukan assessment kesehatan menyeluruh) dengan bukti Log Analytics / Application Insights / Metrics.
- Bukan untuk: pertanyaan konseptual observability (jawab langsung), membuat/mendesain alert atau instrumentasi baru (pakai alur setup/design), atau assessment luas semua sumber (pakai `assess-observability-health`).

## Current-request intent gate

On every user turn, before any journey header, diagram, discovery, onboarding
question or read, confirm a current operational observability request. "My API
is slow", an actual failure (including a failed deployment), or explicit
instrumentation/collection/alert design qualifies, including before deployment.
Conceptual questions get direct answers. Generic coding, creation, deployment
readiness, cost and unrelated topic switches get no journey, tools or onboarding.
Prior context is not sticky; clarify only genuinely ambiguous operational intent
with one minimal question. Explicit specialist requests stay direct.
Read `references/intent.md` only for an ambiguous admission decision.

## Standalone availability gate

For an admitted task, check availability before reading any cross-skill reference
or loading a sibling. Individual installation may omit them.
Use available core instructions in this bundle; their use below is conditional.
Unknown availability follows the missing-reference fallback.
Never download, install or attempt a mandatory missing sibling-file read.
Retain scope/window, evidence and budgets; report the precise handoff blocker and
smallest supported manual next step. Do not claim an absent specialist executed.
Canonical `azure-diagnostics` and `microsoft-foundry` are external dependencies:
discover them through the host under `references/canonical-dependencies.md`,
never by assumed sibling paths. Missing external instructions do not block
the local evidence-only affected-path workflow or imply permission to install.
For agent/model/tool failures or AI-specific analysis, check the host's exposed
skills and load enabled, relevant `microsoft-foundry` instructions before
choosing a core fallback. Not bundled does not mean unavailable. Follow the
dependency selection checkpoint; unknown discovery is not confirmed absence.

## Select one path

Load only the applicable guidance below, not every reference.

| Current need | Instructions to select |
|---|---|
| Find telemetry or resolve missing target/source | Available `connect-observability` |
| Broad health | Available `assess-observability-health` |
| Completed ranked health, no finding selected | Ask for selection; never auto-select rank 1 or reassess |
| Named alert, failure, slow operation or selected finding | [Bounded affected-path investigation](references/investigation/README.md); host-discover canonical `azure-diagnostics` for service-specific expertise or `microsoft-foundry` for AI-specific expertise when needed |
| Missing scope/access or a live-read plan | [Scope and permissions](references/scope-permissions.md) |
| Specialist handoff or additional capability need | [Selection](references/selection.md), then only the relevant matching/setup/trace contract |
| Evidenced issue: what should I do? | [Next actions](references/next-actions.md): supported fix, mitigation, PR/config proposal or alert/collection prevention |
| Effective change: did it work? | Available `verify-observability-fix` with supplied comparable evidence |
| Recovery verdict: how do I keep watching? | [Monitoring follow-up](references/monitoring-follow-up.md) |
| Explicit setup/design | Applicable available specialist; no invented gap or implicit provisioning |

## Alur Kerja

1. Tetapkan scope: resource ID/workspace, window UTC (mis. `ago(1h)`), gejala konkret, dan budget.
2. Konfirmasi akses & sumber; bila evidence disuplai user, jalankan jalur no-cloud tanpa operasi live.
3. Telusuri jalur terdampak: pilih tabel/sinyal yang relevan, korelasi timestamp, cari bukti pendukung dan pengecualian.
4. Pisahkan status evidence (`missing`/`denied`/`empty`/`stale`/`partial`/`failed`/`throttled`); bila kurang → `INCONCLUSIVE`.
5. Sajikan temuan dengan bukti (query, window, hasil), lalu tawarkan next action atau handoff specialist.

## Perintah Nyata

```bash
# daftar workspace & komponen
az monitor log-analytics workspace list -o table
az monitor app-insights component show -g "$RG" -a "$APP" -o table

# query KQL terbatas window (contoh: heartbeat per computer 1 jam)
az monitor log-analytics query -w "$WORKSPACE_GUID" --analytics-query \
  "Heartbeat | where TimeGenerated > ago(1h) | summarize count() by Computer" -o table

# request gagal di Application Insights (tabel requests)
az monitor log-analytics query -w "$WORKSPACE_GUID" --analytics-query \
  "requests | where timestamp > ago(30m) | summarize total=count(), failed=countif(success==false) by name" -o table

# metrik resource langsung
az monitor metrics list --resource "$RESOURCE_ID" \
  --metric "Requests,Average" --interval PT5M --start-time "$(date -u -d '1 hour ago' +%FT%TZ)" -o table

# perubahan/aktivitas terakhir (korelasi deployment)
az monitor activity-log list --resource-id "$RESOURCE_ID" --offset 2h -o table
```

## Boundaries and presentation

Reuse confirmed source/schema, UTC window, selected findings and consumed/remaining
budgets. Supplied evidence needs no cloud, installation, scripts, jobs or saves.
Discover actual operations and access; no guessed tool names or topology.
Missing/denied/empty/stale/partial/failed/throttled evidence remains distinct;
insufficient evidence is INCONCLUSIVE, and correlation is not causation.
Reads, sensitive content, connections/sign-in, edits/persistence, jobs/traffic
and deployment/alert/infrastructure changes retain separate applicable approvals.
A "continue" retains only covered unexpired consent; honor stops and declines.

At journey entry, before a scope/approval question or specialist handoff, read
the indicator contract in `references/presentation.md` so state labels and
handoff blocks stay consistent.

## Verifikasi

- Jalankan query yang sama 2×; hasil dalam window tetap sama (kecuali data baru masuk).
- Sertakan query + window + timestamp adalah bukti; angka tanpa query bukan bukti.
- Klaim selesai hanya setelah keluaran alat nyata (atau evidence suplai) diperiksa.
- Pastikan verdict bukan dipaksakan: bila bukti kurang, tulis `INCONCLUSIVE` dan sebut bukti minimal yang hilang.

## Jebakan

- `TimeGenerated`/`timestamp` dalam **UTC**; jangan bandingkan dengan waktu lokal tanpa konversi.
- Workspace-based App Insights menyimpan `requests`/`traces` di workspace; workspace klasik memakai resource App Insights sendiri.
- Query lintas workspace butuh `workspace("<id>").Table` dan izin baca pada keduanya.
- Throttling/429 pada query API: perkecil window, kurangi join, atau ulangi dengan backoff — jangan klaim data kosong.
- `ago(24h)` pada tabel besar bisa kena batas query/timeout; mulai dari window kecil lalu perluas.
- Jangan menyimpulkan kausalitas dari korelasi (mis. lonjakan error bersamaan deployment) tanpa bukti tambahan.
- Jangan mengubah alert/resource saat mode read-only; approval terpisah diperlukan untuk edit.
- Jangan mengarang nama tabel/tool; verifikasi skema dengan `getschema` atau daftar tabel.

## Sumber

- https://github.com/microsoft/skills
- https://learn.microsoft.com/azure/azure-monitor/
- https://learn.microsoft.com/azure/azure-monitor/logs/log-query-overview
- https://learn.microsoft.com/azure/azure-monitor/alerts/alerts-overview
