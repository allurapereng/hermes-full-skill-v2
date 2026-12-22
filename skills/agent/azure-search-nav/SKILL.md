---
name: azure-search-nav
description: 'Use when locating an Azure portal blade or deep link.'
vendor: impor-microsoft
version: 1.1.0
author: hermes
license: MIT
tags: [azure, portal, deep-link, powershell, aks, arc, compute]
triggers: ["di mana di portal Azure", "azure portal deep link", "azure search nav", "blade Azure untuk resource", "ARM resource ID ke portal"]
dependencies: []
metadata:
  hermes:
    category: agent
---

# Azure Portal Search Link Builder

Menemukan lokasi operasi di portal Azure untuk resource Container Service, Arc-enabled Kubernetes,
atau Compute, lalu menghasilkan deep link yang selalu berakar di `https://portal.azure.com`.

## When to use

- Pengguna bertanya "di mana di portal Azure saya lakukan X" untuk resource Container Service/Arc K8s/Compute.
- Pengguna butuh deep link ke blade/menu tertentu (mis. Scale, Diagnostics, Networking, Extensions).
- Pengguna memberi URL portal atau ARM resource ID + kueri bahasa alami.

- Bukan untuk: membuat/mengubah resource (`az`/ARM template); resource di luar tipe yang didukung
  (Storage, SQL, dsb.); memecahkan masalah AKS (`aks-troubleshooting`); mencari dokumentasi umum
  (pakai pencarian web).

## Alur kerja

1. Kumpulkan **resource link** (URL portal atau ARM resource ID `/subscriptions/.../providers/...`) dan **query**.
2. Normalisasi ke ARM resource ID; pastikan tipe resource ada di daftar provider yang diaktifkan
   (`references/resource-types.json` — bila tidak ada di salinan lokal, ambil dari upstream).
3. Jalankan `Invoke-PortalSearchNav.ps1 -ResourceUrl '<link>' -Query '<query>'` (browser sign-in);
   di lingkungan headless pakai `-UseDeviceAuthentication`.
4. Skrip memanggil search API dan mencetak deep link `https://portal.azure.com/...`.
5. Bila skrip tidak tersedia di salinan ini: login dengan `Connect-AzAccount`, ambil resource ID via
   `az resource show`, dan rakit URL blade dari ID tersebut (pola `/subscriptions/<sub>/resourceGroups/<rg>/providers/<type>/<name>`).
6. Kembalikan link final + langkah yang dijanjikan; sebutkan bila tenant/ID tidak bisa diverifikasi.

## Perintah nyata

```powershell
# prasyarat
Install-Module Az.Accounts -Scope CurrentUser
Connect-AzAccount

# skrip upstream (jika ada di references/ atau unduh dari microsoft/skills)
pwsh -File ./references/Invoke-PortalSearchNav.ps1 `
  -ResourceUrl "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.ContainerService/managedClusters/<name>" `
  -Query "scale node pool"

# headless / CI
pwsh -File ./references/Invoke-PortalSearchNav.ps1 -ResourceUrl '<link>' -Query '<query>' -UseDeviceAuthentication
```

```bash
# fallback: pastikan ID & tipe resource nyata
az account show --output json
az resource show --ids "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.ContainerService/managedClusters/<name>" \
  --query "{id:id,type:type,location:location}" -o json
```

## Jebakan

- **Salinan lokal tanpa `references/`**: `Invoke-PortalSearchNav.ps1` dan `resource-types.json` tidak ikut
  terbundle — jangan mengklaim skrip berjalan; ambil dari upstream `microsoft/skills` atau pakai fallback.
- **401** → token tenant salah; login ulang dan pilih akun yang punya akses ke subscription target.
- **Tipe resource tidak didukung** (`armProvider` tidak ada di peta) → jangan paksa; katakan tidak didukung.
- **Hasil kosong** → istilah query terlalu spesifik; coba sinonim ("node pools", "scale", "upgrade").
- **Sign-in browser gagal** di CLI/headless (no window handle) → `-UseDeviceAuthentication`.
- **Deep link berasal dari resource ID yang dinormalisasi**; jangan mengubah casing/host `portal.azure.com`.
- Jangan menaruh subscription ID/tenant rahasia di laporan publik; redaksi bila perlu.

## Verifikasi

- `az resource show --ids ...` mengembalikan JSON dengan `id` dan `type` yang sama dengan input.
- Jalankan pencarian 2× dengan query sama → deep link identik (stabil).
- Uji negatif: resource ID palsu harus gagal jelas (`ResourceNotFound`), bukan link karangan.
- Periksa link dimulai `https://portal.azure.com/`; klaim sukses hanya setelah output nyata dibaca.

## Sumber

- https://github.com/microsoft/skills
- https://learn.microsoft.com/en-us/azure/azure-portal/
- https://learn.microsoft.com/en-us/powershell/module/az.accounts/connect-azaccount
