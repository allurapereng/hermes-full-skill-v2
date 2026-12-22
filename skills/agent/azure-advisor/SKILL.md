---
name: azure-advisor
description: 'Use when triaging Azure Advisor recommendations.'
vendor: impor-microsoft
version: 1.1.0
author: hermes
license: MIT
tags: [azure, advisor, cost, recommendations, mcp]
triggers:
  - "ringkasan/skoring rekomendasi Azure Advisor"
  - "daftar rekomendasi atau affected resources terfilter"
  - "ubah state rekomendasi setelah konfirmasi user"
dependencies:
  - "Azure Advisor MCP tools (schema terbaru)"
  - "opsional: Azure CLI untuk verifikasi silang"
metadata:
  hermes:
    category: agent
---

# azure-advisor

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-advisor/skills/azure-advisor/SKILL.md` (sumber asli).

# Azure Advisor

Prefer Advisor MCP tools over Resource Graph or generic ARM calls.
Reuse supplied scope and identifiers; ask only for missing input.

## Quick reference

Prefer Azure Advisor MCP tools. Use their current schemas for parameters and limits; discover unfamiliar parameters rather than inventing them.

| Intent | Tool |
|---|---|
| Counts, totals, breakdowns, or distributions | `advisor_recommendation_summary`; non-prioritized, with the requested `group-by` |
| Broad priorities: top recommendations/actions, most important, critical, or fix-first advice | `advisor_recommendation_summary`; `prioritized: true` (automatically groups by recommendation type) |
| Individual recommendations or affected resources, including status-filtered records | `advisor_recommendation_list`; no prior summary required; for priority ordering within a known type, pass one `recommendation-type-ids` array entry and `prioritized: true` |
| Complete, dismiss, postpone, or reactivate | `advisor_recommendation_update` |
| Browse recommendation types | `advisor_metadata_list` |
| Get one type by ID | `advisor_metadata_get` |
| Fix or remediate a recommendation | `azure-advisor-actionability` skill; it owns remediation tool calls and safeguards |

## Workflow

- For unused-resource discovery, including "what are we paying for that is no longer
  being used", or combined `category=Cost` and `sub-category=IdleResources`, load
  `azure-advisor-cost-optimization` first. It owns scope, sequencing and response templates;
  broad discovery must not skip to resource details.
- Generic/prioritized Cost outside IdleResources, cross-category and other requests stay here.
  Preserve requested filters; never silently add IdleResources.
- Before generic calls or reporting, read [Workflow](references/workflow.md).
- For remediation, load `azure-advisor-actionability`; it owns execution safeguards.

1. Reuse known scope and identifiers. Pass the requested count as `top`: groups for summary, records for list. "Critical" means priority, not an `impact` value.
2. For savings priorities, use `category: "Cost"`. Top retirements use prioritized summary, not list, with `sub-category: "ServiceUpgradeAndRetirement"` and `retirement-date: "le:<yyyy-MM-dd>"` for on-or-before cutoffs.
3. For drill-downs, preserve scope and filters; pass the selected recommendation-type group's actual GUID `key` as the sole entry in list `recommendation-type-ids`. Retain `prioritized: true` after a prioritized summary and add `category: "Cost"` for a Cost type. Do not copy summary `top` to list.
4. If broad priorities require `status` or `tracking-ids`, explain that cross-type ranking is unavailable. Use filtered, non-prioritized list and explicitly label results unranked, not "top". Never silently drop unsupported constraints.
5. Present returned data in server ranking order; disclose errors and truncation. Never count a capped list or filter capped results to simulate a server-side date query.

"Top actions" and "what should I fix first?" ask for prioritization advice, not permission to remediate.

## Safety

Ask for and wait for user confirmation before recommendation-state updates. The actionability skill owns remediation safeguards.
On every model, visibly present results/proposals before dependent questions.
Missing data stays `Unavailable`, not zero.

## When to Use

- Minta ringkasan/skoring rekomendasi Advisor: jumlah, distribusi, atau "mana yang paling penting / fix first".
- Minta daftar rekomendasi atau affected resources, termasuk filter status atau tracking-id.
- Browse tipe rekomendasi atau ambil satu tipe by ID.
- Mau mengubah state rekomendasi (complete/dismiss/postpone/reactivate) setelah user setuju.

- Bukan untuk: remediasi/fix rekomendasi (pakai `azure-advisor-actionability`), discovery `category=Cost` + `sub-category=IdleResources` (pakai `azure-advisor-cost-optimization`), atau query Resource Graph/ARM generik di luar Advisor.

## Alur kerja

1. Tentukan intent lalu pilih tool: `advisor_recommendation_summary` (counts/prioritas), `advisor_recommendation_list` (record), `advisor_recommendation_update` (state), `advisor_metadata_list`/`_get` (tipe).
2. Pakai scope dan identifier yang sudah ada; tanya hanya input yang benar-benar hilang.
3. "Critical/top/fix first" = `prioritized: true`, bukan filter `impact`. `top` = jumlah group (summary) atau record (list).
4. Drill-down: kirim GUID `key` grup terpilih sebagai satu-satunya entry `recommendation-type-ids`, pertahankan `prioritized: true`, tambahkan `category: "Cost"` bila tipe Cost.
5. Cost/ServiceUpgradeAndRetirement: prioritized summary + `sub-category: "ServiceUpgradeAndRetirement"` + `retirement-date: "le:yyyy-MM-dd"`.
6. Bila butuh `status`/`tracking-ids` lintas tipe: pakai list terfilter non-prioritized dan sebut hasilnya unranked (bukan "top").
7. Tampilkan hasil dalam urutan ranking server; ungkap error/truncation.
8. Untuk update state: tampilkan rekomendasi + dampak, minta konfirmasi eksplisit, baru panggil update.

```bash
az advisor recommendation list --category Cost -o json > rec.json
jq 'length' rec.json
az advisor recommendation list --category Cost \
  --query "[].{id:id,impact:impact,resource:resourceMetadata.resourceId}" -o table
```

## Jebakan

- "Critical" adalah priority, bukan nilai `impact`.
- `top` di summary tidak sama dengan `top` di list; jangan disalin.
- List yang di-cap bukan total; jangan memfilter hasil capped seolah query tanggal server-side.
- Data hilang harus `Unavailable`, bukan 0.
- Ranking lintas tipe tidak tersedia saat memakai `status`/`tracking-ids`; jangan diam-diam membuang filter.
- Jangan menambahkan IdleResources tanpa diminta ke query Cost generik.
- "Top actions" bukan izin remediasi; update state wajib konfirmasi.
- Jangan mengulang parameter yang tidak dikenal; baca schema tool dulu.

## Verifikasi
- Bandingkan `jq length` hasil list dengan angka summary saat `top` tidak memotong; selisih harus dijelaskan.
- Periksa exit code dan stderr tiap pemanggilan; error/truncation wajib disebut di jawaban.
- Uji filter status: pastikan filter benar-benar diteruskan dan label unranked muncul.
- Sebelum update state, tampilkan payload yang akan diubah dan minta konfirmasi; setelah update, baca balik state-nya.

## Sumber
- https://learn.microsoft.com/en-us/azure/advisor/advisor-overview
- https://learn.microsoft.com/en-us/rest/api/advisor/
- https://learn.microsoft.com/en-us/azure/advisor/advisor-cost-recommendations
- https://learn.microsoft.com/en-us/azure/advisor/advisor-reference-cost-recommendations
