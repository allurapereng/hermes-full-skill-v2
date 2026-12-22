---
name: connect-observability
description: 'Use when wiring app telemetry, alerts or latency triage.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# connect-observability

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-observability/skills/connect-observability/SKILL.md` (sumber asli).

# Connect your application

This is an experimental, instruction-guided onboarding workflow. Copilot reuses
available tools or guides an approved setup when they are missing. The host
performs supported installation/configuration and skill loading; Azure enforces
access. Do not invent discovery APIs or deterministic sibling-skill invocation.

## Standalone availability gate

For an admitted task, check availability before reading any cross-skill reference
or loading a sibling. Individual installation may omit them. Use available
shared instructions unchanged in the bundle; their use below is conditional.
Unknown availability follows the missing-reference fallback.
Never download, install or attempt a mandatory missing sibling-file read.
Without coordinator guidance, continue this local mapping/readiness workflow
using supplied evidence or existing approved bounded operations. Confirm actual
schemas and retain scope/window, budgets and distinct access/coverage states.
Skip optional SRE review without its complete shared contract. If a health,
investigation or comparator skill is absent, return readiness and the precise
handoff blocker plus the smallest permitted manual next step, not a health or
recovery claim. New connections, reads and writes keep separate approvals.

## Current-request intent gate

Before any journey header, diagram, discovery, onboarding question or read,
confirm the current request concerns telemetry, monitoring, alerts, operational
health/failure/latency diagnosis or incident recovery. "My API is slow" is
sufficient; generic "fix"/"slow" without application/operational context is not.
Answer conceptual observability questions directly without onboarding or tools.
Explicit instrumentation/collection/alert setup or design is relevant before
deployment: select an applicable setup/design workflow instead of demanding a
deployed target. No setup request grants provisioning, installation or edits.
Resource/app/agent creation, model deployment, RBAC, subscription, cost and
general coding/docs are unrelated absent an explicit observability purpose or
actual failure diagnosis. If incidentally loaded, continue the normal task or
appropriate available workflow with normal approvals: no observability labels,
stepper, tools or questions, and no coordinator invocation.
A topic switch ends presentation; prior investigation is not sticky. Resume
only for a relevant current request. Ask one minimal question only for genuinely
ambiguous operational intent, before any presentation or reads.
An explicit specialist request stays direct; do not force the coordinator.

After this gate admits a telemetry-connection task, read
[the contract](references/contract.md) before constructing mapping or readiness
inputs. Setup/design requests use their applicable workflow instead.

Only for an admitted actionable observability task, at the top of substantive
answers, show **Using:** `connect-observability`
only when host-loaded and being followed, plus **Stage:** Connect your application.
For local instruction review use **Instructions read:** and **host activation
unverified** instead. Show **Discovered:** only for a relevant skill/tool/MCP
actually found, including external skills; state its kind, fit and unverified
prerequisites. Discovery/loading does not prove tool execution or grant access.
Propose the concrete bounded next action and ask **Allow once** or **Continue
with current capabilities** when permission is missing. Reuse already covered,
unexpired approval within scope, destination and remaining budget; preserve
declines. Installation, connections, sign-in and writes need separate approvals.
Use **Planned tools:** before execution and **Tools used:** only afterward,
with actual outcomes. Keep labels compact; never invent capabilities or a load.

When continuing a coordinated journey, inherit its Detect or Investigate focus.
Before the first substantive mapping/approval response or a meaningful transition,
read the [journey indicator](references/shared/journey-indicator.md) and show its
fenced Mermaid stepper below the header. Mapping is not a fifth stage.
Use text fallback for reported rendering failure; never run an SVG renderer.
An explicit standalone connection request still gets no forced journey diagram.

Python i

## When to Use

- Aplikasi belum mengirim telemetry/monitoring dan perlu disambungkan ke Azure Monitor / Application Insights.
- "API saya lambat" atau diagnosis latensi, alert, health operasional, dan pemulihan insiden.
- Menyiapkan instrumentasi/collection/alert sebelum deploy (workflow setup/design, bukan hanya target live).

- Bukan untuk: pertanyaan konseptual observability (jawab langsung tanpa tool), provisioning resource/RBAC/biaya, atau bug logika non-operasional. Juga bukan untuk memaksa coordinator bila user minta spesialis eksplisit.

## Alur kerja

1. Jalankan `## Current-request intent gate`: permintaan harus tentang telemetry, monitoring, alert, health/failure/latency, atau pemulihan insiden. "Fix" atau "slow" tanpa konteks aplikasi/operasional tidak lolos.
2. Cek availability (`## Standalone availability gate`): baca `references/contract.md` bila ada; jangan unduh atau paksa baca sibling yang hilang. Tanpa coordinator, lanjut dengan evidence/operasi lokal yang disetujui.
3. Tetapkan stage `Connect your application` (mapping bukan stage kelima). Untuk journey terkoordinasi, baca `references/shared/journey-indicator.md` dan tampilkan stepper Mermaid fenced; fallback teks bila render gagal.
4. Tampilkan label `**Using:**`, `**Stage:**`, `**Planned tools:**` sebelum eksekusi; minta izin `Allow once` bila akses belum tercakup; pakai ulang approval yang belum kedaluwarsa.
5. Setelah eksekusi baru tampilkan `**Tools used:**` dengan hasil nyata. Bila skill health/investigate absen, kembalikan readiness + blocker handoff, bukan klaim health/recovery.

## Perintah nyata

```bash
az monitor app-insights component show --app <name> -g <rg> -o table
az monitor metrics list --resource <resourceId> --metric "requests/duration" --interval PT5M -o table
az monitor activity-log list --resource-id <resourceId> --max-events 20 -o table
```

## Jebakan

- Topik berpindah mengakhiri presentasi; investigasi lama tidak lengket — resume hanya untuk permintaan relevan saat ini.
- Skill yang termuat secara insidental tidak boleh memakai label observability, stepper, atau pertanyaan onboarding.
- Discovery/loading tool bukan bukti tool pernah dieksekusi atau akses diberikan; connection, sign-in, dan write butuh approval terpisah.
- Memanggil coordinator untuk permintaan spesialis eksplisit justru menyimpang dari gate.

## Verifikasi

- `az monitor app-insights component show` mengembalikan resource yang benar (connection string/instrumentation key terlihat).
- Query metrik 2x dengan jendela waktu sama; nilai harus konsisten (atau jelaskan granularitas).
- Cek label: `Using/Stage/Planned tools` muncul sebelum eksekusi, `Tools used` sesudahnya dengan outcome nyata.

## Sumber

Sumber asli: `microsoft/skills` — `.github/plugins/azure-observability/skills/connect-observability/SKILL.md`

- https://learn.microsoft.com/azure/azure-monitor/overview
- https://learn.microsoft.com/azure/azure-monitor/app/app-insights-overview
- https://learn.microsoft.com/azure/azure-monitor/alerts/alerts-overview
- https://github.com/microsoft/skills
