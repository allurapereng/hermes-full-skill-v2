---
name: azure-local-multi-rack
description: "Use when planning a multi-rack Azure Local deployment."
version: 2.0.0
author: hermes
license: MIT
vendor: impor-microsoft
tags: [azure-local, multi-rack, networkcloud, network-fabric, san, preview]
triggers:
  - "merancang Azure Local multi-rack: 4+ rak, aggregation rack, SAN"
  - "memakai ekstensi CLI networkcloud atau managednetworkfabric"
  - "mengelola VM/AKS/images di bawah Azure Local multi-rack"
  - "mendiagnosis fabric, isolation domain, load balancer, atau NSG multi-rack"
metadata:
  hermes:
    category: agent
---
# azure-local-multi-rack

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-local-skills/skills/azure-local-multi-rack/SKILL.md` (sumber asli).
> Multi-rack is in **preview** — say so, and confirm availability from the docs before committing to a design.

## When to Use

- Deployment skala rak: preintegrated racks, aggregation rack, Network Fabric Controller, Cluster Manager, storage SAN, atau CLI `networkcloud`/`managednetworkfabric`.
- Skala 100+ mesin dan minimal empat rak (satu aggregation + tiga atau lebih compute).
- Butuh prosedur operasi multi-rack yang sudah terbukti (network, workload, monitoring, failure).

- Bukan untuk: Azure Local standar 1-16 node hyperconverged atau hingga 64 node disaggregated (pakai `azure-local`), dan bukan untuk **rack-aware cluster** (dua rak sebagai availability zone, hingga 8 node, replikasi sinkron). Bila skala belum jelas, tanya dulu — prosedurnya terpisah dan tidak bisa ditukar.

## Quick Reference

| Property | Value |
| --- | --- |
| Best for | Rack-scale Azure Local: 100+ machines, preintegrated racks, SAN, managed fabric |
| Scale | Minimum four racks — one aggregation rack plus three or more compute racks |
| Providers | `Microsoft.NetworkCloud`, `Microsoft.ManagedNetworkFabric`, `Microsoft.AzureStackHCI` |
| CLI | `az networkcloud`, `az networkfabric`, `az stack-hci-vm` |
| Related skill | `azure-local` for standard 1-16 node and rack-aware deployments |

## Alur kerja

1. Pastikan ini multi-rack, bukan Azure Local standar atau rack-aware — pakai bagian When to Use; kalau ragu, tanya.
2. Cek ekstensi CLI: `az extension list -o table`; pasang `networkcloud` dan `managednetworkfabric` bila belum ada.
3. Rencanakan/deploy: ikuti `workflows/plan-and-deploy/plan-and-deploy.md` (agregasi rak, Cluster Manager, Fabric Controller, SAN).
4. Workload (VM, AKS, images, disks): `workflows/workload-management/workload-management.md` — ingat perbedaan prosedur dengan Azure Local standar.
5. Jaringan (fabric, isolation domain, load balancer, NSG): `workflows/networking/networking.md`.
6. Operasi & monitoring (metrics, serial console, failure): `workflows/operate-and-monitor/operate-and-monitor.md`.
7. Baca matched workflow dulu, lalu `references/docs-map.md`. Mulai read-only; minta izin sebelum mengubah fabric, isolation domain, power/delete VM, atau menyentuh aggregation rack/SAN.

## MCP Tools

No dedicated MCP namespace. Use generic Azure MCP tools: `mcp_azure_mcp_extension_cli_generate` (confirm `networkcloud`/`networkfabric` extensions first), `mcp_azure_mcp_monitor` (needs Log Analytics), `mcp_azure_mcp_resourcehealth` (partial; not fabric or SAN health), `mcp_azure_mcp_documentation` (multi-rack articles only — standard Azure Local pages do not apply).

Details: [cli-and-prereqs](references/cli-and-prereqs.md).

## Perintah nyata

```sh
az version
az extension list -o table
az extension add --name networkcloud
az extension add --name managednetworkfabric
az extension add --name stack-hci-vm
az networkcloud cluster list -o table
az networkcloud cluster show --name <cluster> --resource-group <rg> -o json
az networkfabric fabric list -o table
az networkfabric fabric show --resource-name <fabric> --resource-group <rg> -o json
az stack-hci-vm vm list --resource-group <rg> -o table
```

```sh
# cek bacaan sebelum mengubah apa pun
az resource list --resource-type Microsoft.NetworkCloud/clusters -o table
az resource list --resource-type Microsoft.ManagedNetworkFabric/fabrics -o table
```

## Error Handling

| Scenario | Remediation |
| --- | --- |
| Scale unknown | Ask whether the deployment is multi-rack or standard before recommending procedures. |
| Standard Azure Local detected | Hand off to the `azure-local` skill; multi-rack procedures do not apply. |
| Missing CLI extension | Install per [cli-and-prereqs](references/cli-and-prereqs.md) before running commands. |
| Risky fabric or SAN change | Stop and follow [safety-rules](references/safety-rules.md). |
| Doc URL 404/redirect | Search Learn for the title, scoped to multi-rack deployments of Azure Local. |

## Jebakan

- Fitur ini **preview**: sebut statusnya dan cek ketersediaan di dokumentasi sebelum mengunci desain.
- Prosedur multi-rack untuk logical network, pembuatan VM, dan NSG berbeda dari Azure Local standar — jangan mencampur langkah.
- Tiga provider terpisah (`NetworkCloud`, `ManagedNetworkFabric`, `AzureStackHCI`): resource yang salah tipe tidak akan muncul di `az networkcloud`.
- File `workflows/...` dan `references/...` yang ditautkan katalog upstream tidak dibundel lokal; cek dulu ada tidaknya, jangan mengklaim sudah mengikuti file yang tidak ada. Rujuk artikel Learn terkait.
- Perubahan fabric, isolation domain, power/delete VM, atau apa pun di aggregation rack/SAN = risiko tinggi: stop dan minta izin.
- `az networkcloud` bisa memerlukan API versi tertentu; perbarui ekstensi sebelum menyimpulkan command tidak ada.

## Verifikasi

- Jalankan 2× perintah baca (`cluster list`, `fabric list`); hasilnya stabil dan ID resource cocok dengan yang diharapkan.
- `az extension list -o table` menunjukkan ekstensi yang dipakai beserta versinya.
- Keluaran diagnosis menyebut resource nyata (nama cluster/fabric/rack), bukan contoh.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Rujukan

- Sumber: `microsoft/skills` — `.github/plugins/azure-local-skills/skills/azure-local-multi-rack/SKILL.md`
- `workflows/plan-and-deploy/plan-and-deploy.md`, `workflows/workload-management/workload-management.md`, `workflows/networking/networking.md`, `workflows/operate-and-monitor/operate-and-monitor.md`
- `references/cli-and-prereqs.md`, `references/docs-map.md`, `references/safety-rules.md`

## Sumber

- https://learn.microsoft.com/en-us/azure/azure-local/multi-rack/multi-rack-overview
- https://learn.microsoft.com/en-us/azure/azure-local/multi-rack/multi-rack-concepts-compute
- https://learn.microsoft.com/en-us/azure/azure-local/scalability-deployments
- https://learn.microsoft.com/en-us/cli/azure/networkcloud
