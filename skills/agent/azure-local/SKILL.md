---
name: azure-local
description: "Use when planning or operating Azure Local HCI clusters."
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Azure Local

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-local-skills/skills/azure-local/SKILL.md`.

Azure Local (dulu Azure Stack HCI) adalah infrastruktur milik pelanggan yang dikelola lewat
Azure Arc: cluster hyperconverged 1-16 node atau disaggregated sampai 64 node, VM Azure Local,
AKS di Azure Local, SDN, dan update lifecycle. Skill ini memilih jalur kerja (deploy, operate,
workload, network, troubleshoot) lalu memverifikasi lewat control plane Azure.

## Quick Reference

| Properti | Nilai |
| --- | --- |
| Cocok untuk | Perencanaan, deploy, operasi, workload Azure Local |
| MCP Tools | Generik Azure MCP saja; tidak ada namespace Azure Local |
| CLI | `az stack-hci`, `az stack-hci-vm`, `az connectedmachine`, `az graph query` |
| Skill terkait | `azure-compute` (VM publik), `azure-kubernetes` (AKS publik), `azure-local-multi-rack` |

## When to Use

- Use when merencanakan atau men-deploy cluster Azure Local / Azure Stack HCI, termasuk
  memeriksa skala (standard vs multi-rack) dan versi.
- Use when mengoperasikan VM Azure Local, image/disk, AKS di Azure Local, SDN/NSG/load balancer,
  atau update lifecycle.
- Use when mendiagnosis cluster yang `Degraded`/update gagal lewat `az` CLI, Azure portal, atau
  Azure Monitor/Resource Health.
- Bukan untuk: VM publik/AKS biasa (pakai `azure-compute`/`azure-kubernetes`), atau deployment
  **multi-rack** (aggregation rack, Network Fabric Controller, Cluster Manager,
  `Microsoft.NetworkCloud`) — itu jalur `azure-local-multi-rack`, kontrol plane-nya berbeda.

## Alur kerja

1. **Konfirmasi skala dan versi** sebelum memberi prosedur. Jika user menyebut multi-rack,
   aggregation rack, Network Fabric Controller, atau `Microsoft.NetworkCloud`, berhenti dan
   alihkan ke `azure-local-multi-rack`. Jika versi tidak disebut, tanyakan atau sebut asumsi
   "docs terbaru".
2. **Pilih jalur**: deploy → operate/update → workload (VM/AKS/image/disk) → networking/SDN →
   troubleshooting. Mulai selalu read-only.
3. **Inventory read-only**: `az stack-hci cluster list/show`, `az stack-hci-vm list/show`,
   `az connectedmachine list`, dan Resource Graph untuk status/properti.
4. **Cek kesehatan**: Azure Monitor/Log Analytics (jika tersambung), Resource Health, dan
   `provisioningState`/update status di resource cluster.
5. **Perubahan**: siapkan perintah/portal step, minta persetujuan untuk update, delete,
   reimage, perubahan network, power/delete VM, atau Arc bridge/custom location.
6. **Verifikasi**: baca ulang resource setelah operasi; `provisioningState: Succeeded` dan
   status node/VM sesuai harapan. Jangan menganggap exit 0 sama dengan berhasil.
7. **Escalate**: jika tidak ada akses lokal, tetap di control-plane checks; catat apa yang
   tidak bisa diverifikasi.

## Perintah nyata

```bash
# ekstensi yang dipakai (az stack-hci butuh CLI >= 2.54.0; stack-hci-vm >= 2.15.0)
az version
az extension list -o table
az provider show -n Microsoft.AzureStackHCI -o table

# inventory cluster dan node
az stack-hci cluster list --resource-group <rg> -o table
az stack-hci cluster show --name <cluster> --resource-group <rg> -o json | \
  jq '{name,location,status:.properties.status,version:.properties.reportedProperties.clusterVersion}'
az stack-hci-vm list --resource-group <rg> -o table
az stack-hci-vm show --name <vm> --resource-group <rg> -o json | jq '.properties.status'

# VM/image/disk yang dikelola lewat Arc
az connectedmachine list --resource-group <rg> -o table
az stack-hci-vm image list --subscription <sub> --resource-group <rg> -o table
az stack-hci-vm disk list --resource-group <rg> -o table
```

```bash
# Resource Graph: semua cluster Azure Local di subscription, satu query
az graph query -q "resources
  | where type =~ 'microsoft.azurestackhci/clusters'
  | project name, resourceGroup, location, status=tostring(properties.status)" \
  --subscriptions <sub> --first 50 -o table
```

```powershell
# Di node lokal (jika akses ke host): status cluster dan update
Get-ClusterNode | Format-Table Name,State
Get-ClusterUpdate -ClusterName <cluster>
```

## Error Handling

| Situasi | Tindakan |
| --- | --- |
| Skala tidak diketahui | Tanyakan standard vs multi-rack sebelum memberi prosedur |
| Multi-rack terdeteksi | Alihkan ke `azure-local-multi-rack`; prosedur di sini tidak berlaku |
| Versi tidak diketahui | Tanyakan versi Azure Local atau nyatakan memakai docs terbaru |
| Perubahan berisiko | Berhenti, ikuti `references/safety-rules.md` (upstream) dan minta persetujuan |
| Tidak ada akses lokal | Lakukan pemeriksaan control plane saja; catat keterbatasan |
| URL docs 404/redirect | Cari judul artikel di Learn dengan versi yang disebut user |
| `az stack-hci-vm` bilang experimental | Wajar menurut docs; catat versi ekstensi dan jangan andalkan untuk operasi destruktif |

## Jebakan

- **Command group `stack-hci-vm` ditandai experimental/under development** oleh Microsoft;
  subcommand preview (mis. `create-from-local`) bisa berubah. Catat versi ekstensi di laporan.
- **`az stack-hci cluster` vs `az stack-hci-vm` beda ekstensi**: yang pertama cluster/node,
  yang kedua VM, image, disk. Salah group = command not found setelah auto-install.
- **Multi-rack bukan "Azure Local ukuran besar"**: kontrol plane dan perintahnya berbeda;
  menjalankan prosedur standard di sana bisa salah diagnosis.
- **Status `Degraded` di portal belum tentu akar masalah**: cek juga update history, node
  `Down`, dan storage/network; `properties.status` cluster tidak sama dengan health per node.
- **Query Resource Graph butuh ekstensi `resource-graph`** dan bisa 0 hasil karena filter
  subscription salah; jangan simpulkan "tidak ada cluster".
- **Jangan mengandalkan `az` exit 0**: operasi async mengembalikan `provisioningState: Accepted`;
  baca ulang sampai `Succeeded`/`Failed`.
- **Dokumen pendukung upstream (`references/workflows/...`) tidak dibundel di skill ini**:
  hanya `SKILL.md` dan `references/mcp-and-cli-tools.md` yang dirujuk sumber asli. Untuk
  prosedur langkah demi langkah, ambil artikel Learn ber-versi; jangan mengklaim sudah membaca
  berkas yang tidak ada.
- **MCP generik bukan pengganti validasi**: `mcp_azure_mcp_resourcehealth` hanya sebagian dan
  tidak membaca health cluster lokal; `azure_monitor` butuh Log Analytics tersambung.

## Verifikasi

- `az stack-hci cluster show`/`az stack-hci-vm show` dibaca dua kali; status stabil dan sesuai
  sesudah perubahan.
- Query Resource Graph mengembalikan cluster yang sama dengan `az stack-hci cluster list`
  (bandingkan nama + resource group).
- Untuk perubahan: sebelum/sesudah `provisioningState`, dan tidak ada resource lain yang
  ikut berubah tanpa disebut.
- Semua klaim versi/prosedur mencantumkan versi Azure Local atau docs yang dipakai.
- Jika akses lokal tidak ada, laporan menyebut pemeriksaan mana yang tidak bisa dilakukan.

## Rujukan

- `references/mcp-and-cli-tools.md` (upstream, jika tersedia)
- `references/docs-map.md` (upstream, jika tersedia)
- `references/safety-rules.md` (upstream, jika tersedia)

## Sumber

- https://learn.microsoft.com/en-us/azure/azure-local/overview — definisi, skala, dan model harga.
- https://learn.microsoft.com/en-us/azure/azure-local/scalability-deployments — batas node hyperconverged vs disaggregated.
- https://learn.microsoft.com/en-us/cli/azure/stack-hci/cluster — `az stack-hci cluster list/show`.
- https://learn.microsoft.com/en-us/cli/azure/stack-hci-vm — `az stack-hci-vm list/show/image/disk`.
