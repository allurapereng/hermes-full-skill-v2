---
name: azure-advisor-cost-optimization
description: "Use when reviewing Azure Advisor cost savings."
version: 1.1.0
author: hermes
license: MIT
vendor: impor-microsoft
tags: [azure, advisor, cost, idle-resources, mcp]
triggers: ["Azure Advisor cost recommendations", "idle resources savings", "Advisor Cost tab", "cost optimization Advisor MCP"]
dependencies: ["Azure Advisor MCP tools", "akses baca subscription/resource", "Azure CLI (verifikasi)"]
metadata:
  hermes:
    category: agent
    related_skills: ["azure-advisor", "azure-advisor-actionability", "azure-advisor-cost-optimization"]
---

# azure-advisor-cost-optimization

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-advisor/skills/azure-advisor-cost-optimization/SKILL.md` (sumber asli).

# Azure Advisor Cost Optimization

Use existing Advisor tools only with `category=Cost` and `sub-category=IdleResources`.
Never substitute billing, inventory or runtime KQL. Preserve selected scope, type and tenant;
pass supplied identities unchanged.

## When to use

- Pengguna ingin daftar rekomendasi penghematan biaya Azure dari Advisor, khususnya resource menganggur (`IdleResources`).
- Pengguna meminta total/estimasi penghematan dari rekomendasi Cost yang sudah dikembalikan tool.
- Pengguna memilih scope subscription/resource group/tenant tertentu untuk analisis biaya Advisor.
- **Bukan untuk:** membuat langkah remediasi per rekomendasi (`azure-advisor-actionability`); daftar rekomendasi lintas kategori (`azure-advisor`); mengganti data billing/inventory/KQL runtime; menghapus resource atas nama pengguna.

## Shared rules

Use only returned structured retail savings; MCP owns calculations. Never annualize,
reconstruct amounts from dates, or fall back to legacy annualSavingsAmount/savingsAmount
or raw pricing. Cost is accumulated Advisor cost, not monthly spend or yearly savings.
Completed reports use Realized savings.
Every monetary answer or proposal visibly shows Currency and `Pricing basis: <basis>`
from the calculated measure or its documented source. Missing amounts are Unavailable,
not zero; numeric zero stays zero. Preserve a known basis even when amounts are missing.
Potential savings depend on validating and deleting eligible resources. Estimates do not
establish inactivity or safe deletion and never authorize remediation.

## Workflow

Before each flow, read its matching references below, including when using supplied results.
Before scoped calls, read [Scope resolution](references/scope-resolution.md).
Reuse already loaded references.
If a required file is unavailable, report it and stop the affected flow.

Use the matching scenario guidance; [Reference index](references/README.md).

## Quick reference

| Flow | Required reference |
|---|---|
| Discovery and type expansion | [Workflow](references/workflow.md) |
| Counts, savings field mapping and pricing-source interpretation | [Output and savings](references/output-and-savings.md) |
| Tables and selected resources | [Table format](references/table-format.md) |
| Completed/historical reports | [Lifecycle](references/lifecycle.md) |
| State changes | [State updates](references/state-updates.md) |
| Selection/remediation handoff | [Selection](references/selection-and-handoff.md) |
| Explicit prevalidation/safety checks | [Selection](references/selection-and-handoff.md#read-only-prevalidation) |
| Filters/errors | [Tools and recovery](references/tools-and-recovery.md) |
| Routing examples | [Examples](references/examples.md) |

## Response guidance

Use shared headings and column order across models, with documented scope/lifecycle variations.
Visibly show results/proposals before dependent questions; reasoning, tool output or text
inside `ask_user` does not count. Ask directly for missing input.

## Perintah nyata (verifikasi lintas-cek)

Gunakan ini hanya untuk memeriksa tampilan/scope di CLI, bukan untuk menghitung ulang angka

```bash
# daftar rekomendasi Cost (scope subscription aktif)
az advisor recommendation list --category Cost --output table

# filter IdleResources berdasarkan subCategory
az advisor recommendation list --category Cost \
  --query "[?properties.recommendationTypeId!=null] | [?contains(shortDescription.problem,'idle') || contains(shortDescription.problem,'underutil')].{problem:shortDescription.problem,resource:resourceMetadata.resourceId,impact:impact}" \
  --output table

# cek scope subscription yang sedang dipakai
az account show --query "{name:name,id:id,tenantId:tenantId}" --output json
```

Untuk panggilan REST langsung:

```bash
az rest --method get \
  --url "https://management.azure.com/subscriptions/<SUB_ID>/providers/Microsoft.Advisor/recommendations?api-version=2025-01-01&\$filter=Category eq 'Cost'" \
  --query "value[].{id:name,impact:properties.impact,short:properties.shortDescription.problem}"
```

## Jebakan

- Jangan mengubah angka penghematan sendiri: jangan annualize, jangan rekonstruksi dari tanggal, jangan pakai field warisan `annualSavingsAmount`/`savingsAmount`.
- `Cost` adalah akumulasi biaya Advisor, bukan pengeluaran bulanan atau penghematan tahunan.
- Laporan selesai memakai **Realized savings**; jangan mencampurnya dengan potential savings.
- Jumlah yang hilang ditulis `Unavailable`, bukan `0`. Nol numerik tetap `0`.
- Selalu tampilkan `Currency` dan `Pricing basis: <basis>` pada setiap jawaban/proposal moneter.
- Estimasi penghematan tidak membuktikan resource tidak aktif dan tidak memberi izin penghapusan.
- Jangan mengganti tool Advisor dengan query billing, inventory, atau KQL runtime.

## Verifikasi

- Panggil ulang tool Advisor dengan scope sama dua kali; jumlah rekomendasi dan total harus stabil.
- Cocokkan minimal satu baris dengan `az advisor recommendation list --category Cost` (hanya verifikasi tampilan/scope, bukan sumber angka).
- Periksa setiap angka memiliki Currency + Pricing basis; nilai hilang ditandai Unavailable.
- Uji negatif: scope tanpa rekomendasi harus menghasilkan kosong yang jelas, bukan angka `0` palsu atau estimasi karangan.

## Sumber

- https://learn.microsoft.com/en-us/azure/advisor/advisor-reference-cost-recommendations — daftar rekomendasi Cost dan definisi resource menganggur.
- https://learn.microsoft.com/en-us/azure/advisor/advisor-how-to-calculate-total-cost-savings — cara Advisor menghitung penghematan.
- https://learn.microsoft.com/en-us/rest/api/advisor/recommendations/list?view=rest-advisor-2026-10-01 — REST List recommendations.
- https://github.com/microsoft/skills/blob/main/.github/plugins/azure-advisor/skills/azure-advisor-cost-optimization/SKILL.md — sumber asli skill.
