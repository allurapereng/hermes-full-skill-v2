---
name: hx-cost-suite
description: 'Use when estimate, allocate, or cut cloud cost.'
vendor: hers-ditulis-ulang
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Cost suite — estimasi, analisis, tata kelola

Gabungan 5 skill sejenis (arsip asli: `/root/.hermes/skills-arsip/merge-suite-20261220-123035`). Anggota: cost-estimation, cost-analysis, cost-optimization, cost-governance, aks-cost-optimization.

## When to Use
- Butuh salah satu dari kelas ini: cost-estimation, cost-analysis, cost-optimization, cost-governance, aks-cost-optimization.
- Mencari prosedur cepat yang sudah disatukan, bukan membuka 5 berkas terpisah.
- Forecast anggaran, investigasi lonjakan tagihan, right-sizing, komitmen (reservasi/Savings Plan), atau analisis biaya AKS.

- Bukan untuk: tugas di luar kelas biaya cloud (pakai skill domainnya); akuntansi/ledger internal (pakai `accounting-audit-system-builder`); incident AKS tanpa kaitan biaya (pakai `aks-troubleshooting`).

## Alur kerja
1. Tentukan pertanyaan: estimasi harga/forecast, analisis belanja, optimasi, governance, atau analisis AKS.
2. Kunci scope (subscription/resource group/cluster), periode, mata uang, dan breakdown; jangan campur mata uang.
3. Panggil tool MCP yang sesuai (`forecast_costs`, `get_retail_prices`, `query_costs`, `query_aks_costs`, `list_budgets`) — jangan transformasi hasil MCP di shell/interpreter.
4. Pisahkan angka terukur dari inferensi dan tandai data yang tidak lengkap.
5. Untuk perubahan: hitung penghematan dari harga nyata (reservasi/Savings Plan/spot), bukan persen umum; catat asumsi.
6. Verifikasi ulang sesudah perubahan dan simpan trace ID bila ada galat.

## Perintah
```bash
# Azure CLI (hanya bila shell diizinkan; utamakan tool MCP yang setara)
az consumption usage list --start-date 2026-11-01 --end-date 2026-11-30 -o table
az consumption budget list -o table
az aks nodepool list -g "$RG" --cluster-name "$AKS" -o table
az aks show -g "$RG" -n "$AKS" --query 'agentPoolProfiles[].{name:name,count:count,vmSize:vmSize}' -o table
# baca harga publik retail tanpa akun (contoh VM)
curl -s "https://prices.azure.com/api/retail/prices?\$filter=armRegionName%20eq%20'westeurope'%20and%20skuName%20eq%20'D2s_v5'" | jq '.Items[0] | {skuName,retailPrice,unitOfMeasure}'
```

## Anggota
Anggota yang digabung, urut sesuai manifest: `cost-estimation`, `cost-analysis`, `cost-optimization`, `cost-governance`, `aks-cost-optimization`.

## Anggota: cost-estimation
> Use when cost estimation.

# cost-estimation

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-cost/skills/cost-estimation/SKILL.md` (sumber asli).

# Azure Cost Estimation

## Quick Reference

| Intent | Workflow | Primary tools |
|--------|----------|---------------|
| Forecast existing spend | [Cost forecast](references/cost-forecast/workflow.md) | `forecast_costs` |
| Price planned resources | [Pricing estimate](references/pricing-estimate.md) | Pricing tools |

## When to Use This Skill

Use for forecasts, pricing, and planning targets.

## MCP Tools

| Tool | Use |
|------|-----|
| `forecast_costs` | Forecast a scope. |
| `get_retail_prices` | Get public prices. |
| `start_pricesheet_download`, `get_pricesheet_status` | Get Enterprise Agreement (EA) or Microsoft Customer Agreement (MCA) prices. |

Fallback: [API mappings](references/tool-fallback.md).

## Workflow

1. Distinguish forecasts from hypothetical pricing.
2. Confirm scope, assumptions, period, region, OS, and currency.
3. Load the matching workflow and label every value type.
4. Never transform MCP results in a shell or interpreter; request tool-side
   filtering or bounded follow-up queries.

## Error Handling

| Error | Action |
|-------|--------|
| Ambiguous meter | Ask for OS, term, tier, or usage. |
| Forecast unavailable | Explain the history requirement. |
| Pricesheet pending | Honor the returned polling interval. |
| Multiple currencies | Never combine currencies. |
| Server error | Retry once; then report the trace ID. |

## When to Use

- mengerjakan cost estimation
- butuh prosedur cepat yang sudah terbukti

- Bukan untuk: configured budget health or alerts, bill analysis, cost spikes, rightsizing, or commitments.

## Verifikasi
- Jalankan 2× perintah kunci; hasil harus stabil.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Rujukan
- Sumber: `microsoft/skills` — `.github/plugins/azure-cost/skills/cost-estimation/SKILL.md`

## Anggota: cost-analysis
> Use when cost analysis.

# cost-analysis

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-cost/skills/cost-analysis/SKILL.md` (sumber asli).

# Azure Cost Analysis

## Quick Reference

| Intent | Workflow | Primary tools |
|--------|----------|---------------|
| Query historical spend | [Cost query](references/cost-query/workflow.md) | `query_costs` |
| Explain a spike | [Cost investigation](references/cost-investigation.md) | `query_costs`, Resource Graph |
| Analyze AKS spend | [AKS cost analysis](references/aks-cost-analysis.md) | `query_aks_costs`, Resource Graph |
| Analyze AI service spend | [AI cost analysis](references/ai-cost-analysis.md) | `query_costs` |

## When to Use This Skill

Use for spend, anomalies, and AKS or AI allocation.

## MCP Tools

Use cost tools and Resource Graph first. If an operation is unavailable, follow
[fallback and safety](references/tools-and-safety.md).

## Workflow

1. Confirm scope, period, currency, and breakdown.
2. Load only the matching workflow above.
3. Never transform MCP results in a shell or interpreter; request tool-side
   totals, grouping, sorting, or bounded follow-up queries.
4. Respect row limits and label incomplete data.
5. Separate measured cost from inferred causes and recommendations.

## Error Handling

| Error | Action |
|-------|--------|
| Access denied | Name the required scope and role. |
| Empty result | Distinguish no data from unavailable data. |
| Multiple currencies | Report each currency separately. |
| Server error | Retry once; then stop with the trace ID. |

## When to Use

- mengerjakan cost analysis
- butuh prosedur cepat yang sudah terbukti

- Bukan untuk: forecasts, pricing estimates, rightsizing, commitments, or budgets.

## Verifikasi
- Jalankan 2× perintah kunci; hasil harus stabil.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Rujukan
- Sumber: `microsoft/skills` — `.github/plugins/azure-cost/skills/cost-analysis/SKILL.md`

## Anggota: cost-optimization
> Use when cost optimization.

# Cost optimization

## When to use

- Use this skill only when the task clearly matches the scope described above.

- Bukan untuk: tugas di luar cakupan skill ini; pakai skill domain yang lebih tepat.

## Alur

- Bundled upstream support
- Supporting material availability
- Do not use this skill when
- Instructions
- Purpose
- Use this skill when
- Evidence and irreversible commitments
- Cost Optimization Framework
- 1. Visibility
- 2. Right-Sizing
- 3. Pricing Models
- 4. Architecture Optimization

## Aturan kerja

- `<support-root>/assets/cost-analysis-template.xlsx`
- The task is unrelated to cloud cost optimization
- You need a different domain or tool outside this scope
- Clarify goals, constraints, and required inputs.
- Apply relevant best practices and validate outcomes.
- Provide actionable steps and verification.
- Reduce cloud spending
- Right-size resources
- Implement cost governance
- Optimize multi-cloud costs
- Meet budget constraints
- Implement cost allocation tags
- Use cloud cost management tools
- Set up budget alerts
- Create cost dashboards
- Analyze resource utilization

## Perintah kunci

```
Savings: 30-72% vs On-Demand
Term: 1 or 3 years
Payment: All/Partial/No upfront
Flexibility: Standard or Convertible
```
```
Compute Savings Plans: 66% savings
EC2 Instance Savings Plans: 72% savings
Applies to: EC2, Fargate, Lambda
Flexible across: Instance families, regions, OS
```
```
Savings: Up to 90% vs On-Demand
Best for: Batch jobs, CI/CD, stateless workloads
Risk: 2-minute interruption notice
Strategy: Mix with On-Demand for resilience
```

## Rujukan

- references/asli.md
- references/tagging-standards.md

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Anggota: cost-governance
> Use when cost governance.

# cost-governance

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-cost/skills/cost-governance/SKILL.md` (sumber asli).

# Cost Governance

## Quick Reference

| Intent | Workflow | Primary tools |
|--------|----------|---------------|
| Check budget status | [Budget health](references/budget-health.md) | `list_budgets`, `forecast_costs`, `query_costs`, `list_alerts` |
| Configure a budget | [Budget setup](references/budget-setup.md) | Cost tools, `create_budget` |
| Review guardrails | [Guardrails](references/guardrails.md) | Resource Graph, `list_budgets` |

## When to Use This Skill

Use for budgets, alerts, tags, and policy.

## MCP Tools

Use cost tools for budgets; Resource Graph for guardrails. Writes need
confirmed scope, amount, thresholds, and recipients. Fallback:
[API mappings](references/tool-fallback.md).

## Workflow

1. Confirm scope and load the matching workflow.
2. Never transform MCP results in a shell or interpreter; request tool-side
   filtering or bounded follow-up queries.
3. Distinguish access failures from empty results.
4. Report gaps without implying budgets cap spend.

## Error Handling

| Error | Action |
|-------|--------|
| Access denied | Name missing permission. |
| No budget or forecast | Report unavailable data, not zero. |
| Multiple currencies | Never sum or compare across currencies. |
| Write conflict | Preserve the budget. |
| Server error | Retry once; then stop with the trace ID. |

## When to Use

- mengerjakan cost governance
- butuh prosedur cepat yang sudah terbukti

- Bukan untuk: planning-target forecasts, bill investigations, pricing, rightsizing, or commitments.

## Verifikasi
- Jalankan 2× perintah kunci; hasil harus stabil.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Rujukan
- Sumber: `microsoft/skills` — `.github/plugins/azure-cost/skills/cost-governance/SKILL.md`

## Anggota: aks-cost-optimization
> Use when cost optimization.

# aks-cost-optimization

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/aks-skills/skills/aks-cost-optimization/SKILL.md` (sumber asli).

# AKS Cost Optimization

## When to Use This Skill

Use for advanced existing-cluster analysis requiring scheduling, placement, or
verified storage mapping. Route overall AKS cost assessments to
`azure-kubernetes`, spend/anomalies to `cost-analysis`, commitments to
`cost-optimization`, and incidents to `aks-troubleshooting` when those skills are available. When called from an overall assessment, return findings for its ranked report.

## MCP Tools

Prefer fitting Azure MCP reads. Never invent tools or use `az`/`kubectl`
without approved shell access and a target-bound context.

## Workflow/Steps

1. Bind the subscription, cluster, resource group, and kube context.
2. Route to [NAP readiness](references/aks-nap.md),
   [bin-packing](references/aks-bin-packing.md),
   [node-scaling bottlenecks](references/node-scaling-bottlenecks.md), or
   [storage optimization](references/aks-storage-optimization.md).
3. When invoked for AKS commitment context, use the
   [commitment-demand handoff](references/aks-savings-plans-reservations.md)
   and return demand evidence without benefit analysis or a transaction.
4. Keep reads non-mutating; require approval for every change.

## Error Handling

- Missing capability: analyze supplied evidence or provide a collection plan;
  mark dependent cost or commitment results unavailable.
- Evidence conflict: mark the conclusion unconfirmed.

## When to Use

- mengerjakan aks cost optimization
- butuh prosedur cepat yang sudah terbukti

- Bukan untuk: tugas di luar cakupan aks-cost-optimization; pakai skill domain lebih tepat.

## Verifikasi
- Jalankan 2× perintah kunci; hasil harus stabil.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Rujukan
- Sumber: `microsoft/skills` — `.github/plugins/aks-skills/skills/aks-cost-optimization/SKILL.md`

## Jebakan
- Menjumlahkan dua mata uang atau dua periode berbeda tanpa konversi eksplisit.
- Forecast tanpa riwayat cukup dianggap nol; laporkan 'tidak tersedia', bukan 0.
- Budget tidak membatasi belanja — hanya notifikasi; jangan klaim 'biaya sudah dicap'.
- Mengubah hasil MCP di shell lalu melaporkan angka turunan tanpa jejak permintaan asli.
- Menyebut persen penghematan umum (mis. 72%) sebagai kesimpulan tanpa harga dan pemakaian nyata.

## Sumber
- https://learn.microsoft.com/en-us/azure/cost-management-billing/cost-management-billing-overview — konsep Cost Management, scope, dan batas data.
- https://learn.microsoft.com/en-us/azure/cost-management-billing/savings-plan/savings-plan-overview — komitmen Savings Plan dan cakupannya.
- https://learn.microsoft.com/en-us/azure/cost-management-billing/reservations/save-compute-costs-reservations — reservasi, term, dan aturan pengembalian.
- https://aws.amazon.com/savingsplans/ — pembanding Savings Plans untuk multi-cloud.
