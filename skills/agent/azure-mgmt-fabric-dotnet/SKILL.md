---
name: azure-mgmt-fabric-dotnet
description: 'Use when provisioning Fabric capacity via ARM from .NET.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-mgmt-fabric-dotnet

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-dotnet/skills/azure-mgmt-fabric-dotnet/SKILL.md` (sumber asli).

# Azure.ResourceManager.Fabric (.NET)

Management plane SDK for provisioning and managing Microsoft Fabric capacity resources via Azure Resource Manager.

> **Management Plane Only**
> This SDK manages Fabric *capacities* (compute resources). For working with Fabric workspaces, lakehouses, warehouses, and data items, use the Microsoft Fabric REST API or data plane SDKs.

## Installation

```bash
dotnet add package Azure.ResourceManager.Fabric
dotnet add package Azure.Identity
```

**Current Version**: 1.0.0 (GA - September 2025)  
**API Version**: 2023-11-01  
**Target Frameworks**: .NET 8.0, .NET Standard 2.0

## Environment Variables

```bash
AZURE_SUBSCRIPTION_ID=<your-subscription-id> # Required: Azure subscription ID
AZURE_TOKEN_CREDENTIALS=prod  # Required only if DefaultAzureCredential is used in production
AZURE_TENANT_ID=<tenant-id> # For service principal auth (optional)
AZURE_CLIENT_ID=<client-id> # For service principal auth (optional)
AZURE_CLIENT_SECRET=<client-secret> # For service principal auth (optional)
```

## Authentication

```csharp
using Azure.Identity;
using Azure.ResourceManager;
using Azure.ResourceManager.Fabric;

// Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
var credential = new DefaultAzureCredential(
    DefaultAzureCredential.DefaultEnvironmentVariableName
);
// Or use a specific credential directly in production:
// See https://learn.microsoft.com/dotnet/api/overview/azure/identity-readme?view=azure-dotnet#credential-classes
// var credential = new ManagedIdentityCredential();
var armClient = new ArmClient(credential);

// Get subscription
var subscription = await armClient.GetDefaultSubscriptionAsync();
```

## Resource Hierarchy

```
ArmClient
└── SubscriptionResource
    └── ResourceGroupResource
        └── FabricCapacityResource
```

## Core Workflows

### 1. Create Fabric Capacity

```csharp
using Azure.ResourceManager.Fabric;
using Azure.ResourceManager.Fabric.Models;
using Azure.Core;

// Get resource group
var resourceGroup = await subscription.GetResourceGroupAsync("my-resource-group");

// Define capacity configuration
var administration = new FabricCapacityAdministration(
    new[] { "admin@contoso.com" }  // Capacity administrators (UPNs or object IDs)
);

var properties = new FabricCapacityProperties(administration);

var sku = new FabricSku("F64", FabricSkuTier.Fabric);

var capacityData = new FabricCapacityData(
    AzureLocation.WestUS2,
    properties,
    sku)
{
    Tags = { ["Environment"] = "Production" }
};

// Create capacity (long-running operation)
var capacityCollection = resourceGroup.Value.GetFabricCapacities();
var operation = await capacityCollection.CreateOrUpdateAsync(
    WaitUntil.Completed,
    "my-fabric-capacity",
    capacityData);

FabricCapacityResource capacity = operation.Value;
Console.WriteLine($"Created capacity: {capacity.Data.Name}");
Console.WriteLine($"State: {capacity.Data.Properties.State}");
```

### 2. Get Fabric Capacity

```csharp
// Get existing capacity
var capacity = await resourceGroup.Value
    .GetFabricCapacityAsync("my-fabric-capacity");

Console.WriteLine($"Name: {capacity.Value.Data.Name}");
Console.WriteLine($"Location: {capacity.Value.Data.Location}");
Console.WriteLine($"SKU: {capacity.Value.Data.Sku.Name}");
Console.WriteLine($"State: {capacity.Value.Data.Properties.State}");
Console.WriteLine($"Provisioning State: {capacity.Value.Data.Properties.ProvisioningState}");
```

### 3. Update Capacity (Scale SKU or Change Admins)

```csharp
var capacity = await resourceGroup.Value
    .GetFabricCapacityAsync("my-fabric-capacity");

var patch = new FabricCapacityPatch
{
    Sku = new FabricSku("F128", FabricSkuTier.Fabric),  // Scale up
    Properties = new FabricCapacityUpdateProperties
    {
        Administration = new FabricCapacityAdministration(
            new[] { "admin@contoso.com", "newadmin@contoso.com" }
        )
    }
};

var updateOperation = await capacity.Value.UpdateAsync(
    WaitUntil.Completed,
    patch);

Console.WriteLine($"Updated SKU: {updateOperation.Value.Data.Sku.Name}");
```

### 4. Suspend and Resume Capacity

```csharp
// Suspend capacity (stop billing for compute)
await capacity.Value.SuspendAsync(WaitUntil.Completed);
await capacity.Value.ResumeAsync(WaitUntil.Completed);
```

## When to Use

- Membuat, menskalakan (F2 → F64), atau men-suspend/resume **Fabric capacity** dari .NET
- Membaca `state`/`provisioningState` capacity lewat ARM
- Otomasi provisioning capacity di pipeline (management plane)
- **Bukan untuk:** membuat workspace, lakehouse, warehouse, atau data item Fabric (pakai Fabric REST API data plane), atau SDK Java/Python.

## Alur kerja

1. `dotnet add package Azure.ResourceManager.Fabric` + `Azure.Identity`; target .NET 8.
2. `ArmClient` → `GetDefaultSubscriptionAsync()` → `GetResourceGroupAsync(rg)`.
3. Susun `FabricCapacityData(location, new FabricCapacityProperties(new FabricCapacityAdministration(admins)), new FabricSku("F64", FabricSkuTier.Fabric))`.
4. `CreateOrUpdateAsync(WaitUntil.Completed, name, data)` — ini long-running operation; cek `ProvisioningState` setelah selesai.
5. Update = `FabricCapacityPatch` dengan SKU/administrasi baru; suspend/resume lewat method resource.
6. Verifikasi dengan `az resource show` dan cek activity log.

## Perintah nyata

```bash
dotnet add package Azure.ResourceManager.Fabric --version 1.0.0
dotnet add package Azure.Identity
az login
az account set --subscription "$AZURE_SUBSCRIPTION_ID"
az resource list --resource-type Microsoft.Fabric/capacities -o table
az resource show --ids "$FABRIC_CAPACITY_ID" --query "properties.{state:state,prov:provisioningState,sku:sku.name}" -o json
az monitor activity-log list --namespace Microsoft.Fabric --offset 30m -o table
dotnet build -c Release
```

## Jebakan

- SDK ini **management plane saja**; workspace/lakehouse/item tidak bisa dibuat lewat sini.
- SKU harus tersedia di region terpilih; `F64` di region tanpa kapasitas akan gagal saat LRO.
- Capacity butuh minimal satu administrator (UPN atau object ID), bukan email kosong.
- Suspend menghentikan biaya compute, **bukan** penyimpanan; hapus capacity menghapus workspace di dalamnya.
- `WaitUntil.Started` membuat kode selesai sebelum resource benar-benar siap — pakai `Completed` atau poll `ProvisioningState`.
- Nama capacity: huruf kecil/angka, unik dalam resource group; melanggar aturan nama = 400.

## Verifikasi

- Setelah create, `az resource show` menunjukkan `provisioningState: Succeeded` dan SKU yang diminta.
- Bandingkan state sebelum/sesudah `SuspendAsync` — harus berubah ke `Paused`, bukan hanya sukses tanpa error.
- Jalankan `dotnet build -c Release` 2×; warning/error harus konsisten.

## Sumber

- https://learn.microsoft.com/dotnet/api/overview/azure/resourcemanager.fabric-readme
- https://learn.microsoft.com/azure/azure-resource-manager/management/overview
- https://github.com/Azure/azure-sdk-for-net/tree/main/sdk/fabric/Azure.ResourceManager.Fabric
