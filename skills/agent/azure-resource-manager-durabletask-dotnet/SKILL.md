---
name: azure-resource-manager-durabletask-dotnet
description: 'Use when provisioning Durable Task Scheduler via .NET.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-resource-manager-durabletask-dotnet

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-dotnet/skills/azure-resource-manager-durabletask-dotnet/SKILL.md` (sumber asli).

# Azure.ResourceManager.DurableTask (.NET)

Management plane SDK for provisioning and managing Azure Durable Task Scheduler resources via Azure Resource Manager.

> **⚠️ Management vs Data Plane**
> - **This SDK (Azure.ResourceManager.DurableTask)**: Create schedulers, task hubs, configure retention policies
> - **Data Plane SDK (Microsoft.DurableTask.Client.AzureManaged)**: Start orchestrations, query instances, send events

## Installation

```bash
dotnet add package Azure.ResourceManager.DurableTask
dotnet add package Azure.Identity
```

**Current Versions**: Stable v1.0.0 (2025-11-03), Preview v1.0.0-beta.1 (2025-04-24)
**API Version**: 2025-11-01

## Environment Variables

```bash
AZURE_SUBSCRIPTION_ID=<your-subscription-id> # Required: Azure subscription ID
AZURE_RESOURCE_GROUP=<your-resource-group> # Required: Azure resource group name
AZURE_TOKEN_CREDENTIALS=prod  # Required only if DefaultAzureCredential is used in production
AZURE_TENANT_ID=<tenant-id> # For service principal auth (optional)
AZURE_CLIENT_ID=<client-id> # For service principal auth (optional)
AZURE_CLIENT_SECRET=<client-secret> # For service principal auth (optional)
```

## Authentication

```csharp
using Azure.Identity;
using Azure.ResourceManager;
using Azure.ResourceManager.DurableTask;

// Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
var credential = new DefaultAzureCredential(
    DefaultAzureCredential.DefaultEnvironmentVariableName
);
// Or use a specific credential directly in production:
// See https://learn.microsoft.com/dotnet/api/overview/azure/identity-readme?view=azure-dotnet#credential-classes
// var credential = new ManagedIdentityCredential();
var armClient = new ArmClient(credential);

// Get subscription
var subscriptionId = Environment.GetEnvironmentVariable("AZURE_SUBSCRIPTION_ID");
var subscription = armClient.GetSubscriptionResource(
    new ResourceIdentifier($"/subscriptions/{subscriptionId}"));
```

## Resource Hierarchy

```
ArmClient
└── SubscriptionResource
    └── ResourceGroupResource
        └── DurableTaskSchedulerResource
            ├── DurableTaskHubResource
            └── DurableTaskRetentionPolicyResource
```

## Core Workflow

### 1. Create Durable Task Scheduler

```csharp
using Azure.ResourceManager.DurableTask;
using Azure.ResourceManager.DurableTask.Models;

// Get resource group
var resourceGroup = await subscription
    .GetResourceGroupAsync("my-resource-group");

// Define scheduler with Dedicated SKU
var schedulerData = new DurableTaskSchedulerData(AzureLocation.EastUS)
{
    Properties = new DurableTaskSchedulerProperties
    {
        Sku = new DurableTaskSchedulerSku(DurableTaskSchedulerSkuName.Dedicated)
        {
            Capacity = 1  // Number of instances
        },
        // Optional: IP allowlist for network security
        IPAllowlist = { "10.0.0.0/24", "192.168.1.0/24" }
    }
};

// Create scheduler (long-running operation)
var schedulerCollection = resourceGroup.Value.GetDurableTaskSchedulers();
var operation = await schedulerCollection.CreateOrUpdateAsync(
    WaitUntil.Completed,
    "my-scheduler",
    schedulerData);

DurableTaskSchedulerResource scheduler = operation.Value;
Console.WriteLine($"Scheduler created: {scheduler.Data.Name}");
Console.WriteLine($"Endpoint: {scheduler.Data.Properties.Endpoint}");
```

### 2. Create Scheduler with Consumption SKU

```csharp
// Consumption SKU (serverless)
var consumptionSchedulerData = new DurableTaskSchedulerData(AzureLocation.EastUS)
{
    Properties = new DurableTaskSchedulerProperties
    {
        Sku = new DurableTaskSchedulerSku(DurableTaskSchedulerSkuName.Consumption)
        // No capacity needed for consumption
    }
};

var operation = await schedulerCollection.CreateOrUpdateAsync(
    WaitUntil.Completed,
    "my-serverless-scheduler",
    consumptionSchedulerData);
```

### 3. Create Task Hub

```csharp
// Task hubs are created under a scheduler
var taskHubData = new DurableTaskHubData
{
    // Properties are optional for basic task hub
};

var taskHubCollection = scheduler.GetDurableTaskHubs();
var hubOperation = await taskHubCollection.CreateOrUpdateAsync(
    WaitUntil.Completed,
    "my-taskhub",
    taskHubData);

DurableTaskHubResource hub = hubOperation.Value;
Console.WriteLine($"Task hub: {hub.Data.Name}");

// Optional child resource: scheduler.GetDurableTaskRetentionPolicies()
```

## When to Use — kapan dipakai

- Menyediakan atau mengubah Durable Task Scheduler dan task hub lewat ARM (.NET), termasuk SKU Dedicated/Consumption dan IP allowlist.
- Butuh endpoint scheduler + nama task hub dari kode C# sebelum aplikasi membuka data plane.
- Provisioning `Microsoft.DurableTask` gagal dan perlu cek resource type, API version, atau long-running operation.
- Bukan untuk: memulai atau mengelola orchestration (itu data plane `Microsoft.DurableTask.Client.AzureManaged`), atau provisioning lewat Bicep/CLI murni.

## Alur kerja

1. Cek toolchain: `dotnet --version` (SDK 8+), `az account show`; set `AZURE_SUBSCRIPTION_ID`, `AZURE_RESOURCE_GROUP`, dan `AZURE_TOKEN_CREDENTIALS=prod` untuk produksi.
2. Tambah `Azure.ResourceManager.DurableTask` + `Azure.Identity`; paket preview butuh `--prerelease`.
3. Buat `ArmClient(new DefaultAzureCredential())`, ambil `ResourceGroupResource`, lalu panggil `GetDurableTaskSchedulers().CreateOrUpdateAsync(WaitUntil.Completed, nama, data)`.
4. Pilih SKU: `Dedicated` wajib `Capacity`; `Consumption` tanpa capacity. Isi `IPAllowlist` hanya bila memang butuh batas jaringan.
5. Buat task hub (`scheduler.GetDurableTaskHubs()`) dan, bila perlu, retention policy (`GetDurableTaskRetentionPolicies()`).
6. Verifikasi endpoint/status dengan `az resource show`, lalu pakai endpoint itu untuk konfigurasi data plane.

## Perintah

```bash
dotnet --version
az account show --query "{sub:id,tenant:tenantId}" -o json
dotnet add package Azure.ResourceManager.DurableTask
dotnet add package Azure.Identity
az provider register --namespace Microsoft.DurableTask
az resource list --resource-type Microsoft.DurableTask/schedulers -g "$AZURE_RESOURCE_GROUP" -o table
az resource show --ids "$SCHEDULER_ID" --query "{endpoint:properties.endpoint,state:properties.provisioningState}" -o json
dotnet build
```

## Jebakan

- Management plane (`ArmClient`) dan data plane (`Microsoft.DurableTask.Client.AzureManaged`) paket berbeda; scheduler jadi belum berarti orchestration bisa jalan.
- `Dedicated` tanpa `Capacity` gagal divalidasi; `Consumption` justru tidak memakai capacity.
- CreateOrUpdate adalah long-running: `WaitUntil.Completed` bisa menggantung bermenit; di CI pakai `WaitUntil.Started` lalu poll `GetAsync`.
- Endpoint ada di `scheduler.Data.Properties.Endpoint`; jangan hardcode pola `https://<nama>.<region>.durabletask.io`.
- IP allowlist bukan pengganti private endpoint; jangan anggap scheduler otomatis tertutup.
- Stabil 1.0.0 (API 2025-11-01) dan preview 1.0.0-beta.1 (API berbeda) jangan dicampur dalam satu solusi.

## Verifikasi

- Jalankan `az resource show` 2× dan bandingkan endpoint/provisioningState dengan `Console.WriteLine` dari kode.
- Uji satu nama task hub tidak valid; provisioning harus error, bukan sukses diam-diam.
- Cek SKU dan capacity di output ARM sama dengan yang diminta (Dedicated vs Consumption).

## Sumber

- https://github.com/Azure/azure-sdk-for-net/blob/main/sdk/durabletask/Azure.ResourceManager.DurableTask/README.md
- https://learn.microsoft.com/en-us/azure/durable-task/scheduler/durable-task-scheduler
- https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/overview
