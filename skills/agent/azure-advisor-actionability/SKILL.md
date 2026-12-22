---
name: azure-advisor-actionability
description: "Use when turning an Advisor finding into remediation."
version: 2.0.0
author: hermes
license: MIT
vendor: impor-microsoft
tags: [azure, advisor, remediation, mcp, recommendations]
triggers: ["advisor_remediation_get", "recommendationTypeId", "fix selected Advisor recommendation", "Advisor remediation commands", "affected resourceId Advisor"]
dependencies: ["Azure Advisor MCP tools", "Azure CLI (untuk verifikasi)", "akses baca resource"]
metadata:
  hermes:
    category: agent
    related_skills: ["azure-advisor", "azure-advisor-cost-optimization", "azure-advisor-actionability"]
---

# azure-advisor-actionability

> Badan upstream utuh (salinan lokal sudah lengkap); ditambah alur kerja, contoh, dan catatan sumber. `Azure.AI`/tool MCP Advisor tetap jadi jalur utama.

## When to use

- Ada `recommendationTypeId` (GUID) + `resourceId` lengkap untuk satu rekomendasi Advisor yang dipilih pengguna.
- Pengguna minta langkah perbaikan/konfigurasi dari rekomendasi itu, bukan daftar rekomendasi baru.
- **Bukan untuk:** menemukan resource menganggur, validasi penghematan/penghapusan (`azure-advisor-cost-optimization`), atau daftar/ringkasan rekomendasi lintas langganan (`azure-advisor`).

## Langkah kerja

1. Pastikan punya `recommendationTypeId` (GUID) dan `resourceId` lengkap dari record affected-resource; jangan memakai recommendation instance ID.
2. Panggil `advisor_remediation_get` sekali dengan `recommendationTypeId` saja — tanpa `resourceId` — sebelum menyusun panduan atau mengganti placeholder.
3. Bila `RemediationNotFound`, kosong, atau tidak bisa dipakai: katakan remediasi Advisor tidak tersedia, lalu ambil dokumentasi publik Microsoft Learn; minta deskripsi rekomendasi bila belum ada. Jangan mengarang panduan.
4. Hanya gunakan remediasi yang dikembalikan atau panduan Learn (termasuk peringatan dan langkah verifikasi).
5. Ganti placeholder yang tidak ambigu dari `resourceId`/konteks terkonfirmasi (subscription, resource group, nama resource, ID lengkap). Placeholder yang belum jelas dipertahankan dan dijelaskan.
6. Jaga urutan langkah; pisahkan blok Azure CLI dan PowerShell.
7. Labeli sumber di jawaban akhir: "Guidance source: Azure Advisor remediation tool" atau "…Microsoft Learn documentation" + sitasi URL.

## Panduan lengkap (upstream, dipertahankan utuh)

### Quick reference

Present remediation for the customer to run; never execute without explicit confirmation. Require the `recommendationTypeId` GUID and complete affected `resourceId`; reuse known values, ask for missing values, never guess.

Get `resourceId` from the user or an exact `advisor_recommendation_list` affected-resource record. Ask which resource if ambiguous; never use a recommendation instance ID.

### Workflow

1. Call `advisor_remediation_get` once with only `recommendationTypeId`, never `resourceId`, before generating guidance or substituting values.
2. For `RemediationNotFound`, empty responses, or no usable remediation, state that Advisor remediation is unavailable. Retrieve relevant public Microsoft Learn documentation; ask for the recommendation description if unknown. If none is available, say so; never invent guidance. Report other tool errors without internals, not as empty results.
3. Use only returned remediation or retrieved Learn guidance, including warnings and verification.
4. After retrieval, substitute unambiguous placeholders from the exact affected `resourceId` or confirmed context: subscription, resource group, resource names, full resource ID. Preserve and describe unresolved placeholders.
5. Preserve step order; separate Azure CLI and PowerShell.

For Advisor `guidance`, do not generate commands. For `hybrid` or `executable`, include every manual, decision, and command step. Omit raw JSON and internal labels.

### Final response

Label the source: "Guidance source: Azure Advisor remediation tool" or "Guidance source: publicly available Microsoft Learn documentation" with retrieved `learn.microsoft.com` citations. Never attribute fallback guidance to Advisor or claim execution.

## Contoh

```text
Input:  recommendationTypeId=<guid>, resourceId=/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.Web/sites/<app>
Call:   advisor_remediation_get(recommendationTypeId=<guid>)
Output: langkah manual + perintah az, lalu placeholder diisi dari resourceId
Label:  Guidance source: Azure Advisor remediation tool
```

## Edge case

- `guidance` → jangan buat perintah; `hybrid`/`executable` → sertakan semua langkah manual/keputusan/perintah.
- Jangan atribusikan panduan fallback ke Advisor; jangan mengklaim sudah dieksekusi.
- Error tool selain `RemediationNotFound` dilaporkan apa adanya tanpa internal, bukan sebagai hasil kosong.
- Dua resource mirip → tanya yang mana; jangan menebak `resourceId`.

## Kriteria selesai

- `recommendationTypeId` dan `resourceId` persis dipakai; label sumber tercantum.
- Langkah berurutan, CLI/PowerShell terpisah, placeholder dijelaskan.
- Tidak ada klaim eksekusi atau atribusi palsu.

## Sumber

- https://raw.githubusercontent.com/microsoft/skills/main/.github/plugins/azure-advisor/skills/azure-advisor-actionability/SKILL.md (HTTP 200)
- https://learn.microsoft.com/en-us/azure/advisor/advisor-mcp-tools
- https://learn.microsoft.com/en-us/rest/api/advisor/recommendations/get?view=rest-advisor-2026-10-01
- https://learn.microsoft.com/en-us/azure/advisor/advisor-azure-resource-graph
