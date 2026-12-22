---
name: azure-mgmt-applicationinsights-dotnet
description: 'Use when provisioning Application Insights via ARM .NET.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-mgmt-applicationinsights-dotnet

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-dotnet/skills/azure-mgmt-applicationinsights-dotnet/SKILL.md` (sumber asli).

# Azure.ResourceManager.ApplicationInsights (.NET)

Azure Resource Manager SDK for managing Application Insights resources for application performance monitoring.

## Installation

```bash
dotnet add package Azure.ResourceManager.ApplicationInsights
dotnet add package Azure.Identity
```

**Current Version**: v1.0.0 (GA)  
**API Version**: 2022-06-15

## Environment Variables

```bash
AZURE_SUBSCRIPTION_ID=<your-subscription-id> # Required: Azure subscription ID
AZURE_RESOURCE_GROUP=<your-resource-group> # Required: Azure resource group name
AZURE_APPINSIGHTS_NAME=<your-appinsights-component> # Required: Application Insights component name
AZURE_TOKEN_CREDENTIALS=prod  # Required only if DefaultAzureCredential is used in production
```

## Authentication

```csharp
using Azure.Identity;
using Azure.ResourceManager;
using Azure.ResourceManager.ApplicationInsights;

// Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
var credential = new DefaultAzureCredential(
    DefaultAzureCredential.DefaultEnvironmentVariableName
);
// Or use a specific credential directly in production:
// See https://learn.microsoft.com/dotnet/api/overview/azure/identity-readme?view=azure-dotnet#credential-classes
// var credential = new ManagedIdentityCredential();
ArmClient client = new ArmClient(credential);
```

## Resource Hierarchy

```
Subscription
└── ResourceGroup
    └── ApplicationInsightsComponent          # App Insights resource
        ├── ApplicationInsightsComponentApiKey  # API keys for programmatic access
        ├── ComponentLinkedStorageAccount      # Linked storage for data export
        └── (via component ID)
            ├── WebTest                        # Availability tests
            ├── Workbook                       # Workbooks for analysis
            ├── WorkbookTemplate               # Workbook templates
            └── MyWorkbook                     # Private workbooks
```

## Core Workflows

### 1. Create Application Insights Component (Workspace-based)

```csharp
using Azure.ResourceManager.ApplicationInsights;
using Azure.ResourceManager.ApplicationInsights.Models;

ResourceGroupResource resourceGroup = await client
    .GetDefaultSubscriptionAsync()
    .Result
    .GetResourceGroupAsync("my-resource-group");

ApplicationInsightsComponentCollection components = resourceGroup.GetApplicationInsightsComponents();

// Workspace-based Application Insights (recommended)
ApplicationInsightsComponentData data = new ApplicationInsightsComponentData(
    AzureLocation.EastUS,
    ApplicationInsightsApplicationType.Web)
{
    Kind = "web",
    WorkspaceResourceId = new ResourceIdentifier(
        "/subscriptions/<sub-id>/resourceGroups/<rg>/providers/Microsoft.OperationalInsights/workspaces/<workspace-name>"),
    IngestionMode = IngestionMode.LogAnalytics,
    PublicNetworkAccessForIngestion = PublicNetworkAccessType.Enabled,
    PublicNetworkAccessForQuery = PublicNetworkAccessType.Enabled,
    RetentionInDays = 90,
    SamplingPercentage = 100,
    DisableIPMasking = false,
    ImmediatePurgeDataOn30Days = false,
    Tags =
    {
        { "environment", "production" },
        { "application", "mywebapp" }
    }
};

ArmOperation<ApplicationInsightsComponentResource> operation = await components
    .CreateOrUpdateAsync(WaitUntil.Completed, "my-appinsights", data);

ApplicationInsightsComponentResource component = operation.Value;

Console.WriteLine($"Component created: {component.Data.Name}");
Console.WriteLine($"Instrumentation Key: {component.Data.InstrumentationKey}");
Console.WriteLine($"Connection String: {component.Data.ConnectionString}");
```

### 2. Get Connection String and Keys

```csharp
ApplicationInsightsComponentResource component = await resourceGroup
    .GetApplicationInsightsComponentAsync("my-appinsights");

// Get connection string for SDK configuration
string connectionString = component.Data.ConnectionString;
string instrumentationKey = component.Data.InstrumentationKey;
string appId = component.Data.AppId;

Console.WriteLine($"Connection String: {connectionString}");
Console.WriteLine($"Instrumentation Key: {instrumentationKey}");
Console.WriteLine($"App ID: {appId}");
```

### 3. Create API Key

```csharp
var apiKeys = component.GetApplicationInsightsApiKeys();

var apiKeyData = new ApplicationInsightsComponentApiKeyData
{
    LinkedReadProperties = { "/subscriptions/<sub-id>/resourceGroups/<rg>/providers/microsoft.insights/components/my-appinsights/api" }
};

var apiKeyOperation = await apiKeys.CreateOrUpdateAsync(
    WaitUntil.Completed,
    "read-telemetry",
    apiKeyData);

ApplicationInsightsComponentApiKeyResource apiKey = apiKeyOperation.Value;
Console.WriteLine($"API key created: {apiKey.Data.Name}");
```

## When to Use — kapan dipakai

- Membuat Application Insights workspace-based lewat ARM .NET: component, link ke Log Analytics, dan API key.
- Butuh connection string / instrumentation key / appId untuk disuntikkan ke SDK aplikasi.
- Menelusuri component yang salah workspace, Kind, ApplicationType, atau tidak mengirim data.
- Bukan untuk: query log/metrics (`az monitor app-insights query`) atau instrumentasi aplikasi (OpenTelemetry SDK); skill ini hanya control plane.

## Alur kerja

1. Siapkan Log Analytics workspace lebih dulu dan catat resource ID-nya — wajib untuk component workspace-based.
2. `dotnet add package Azure.ResourceManager.ApplicationInsights`; bangun `ArmClient` + `SubscriptionResource`.
3. Panggil `GetApplicationInsightsComponents().CreateOrUpdateAsync(WaitUntil.Completed, nama, data)` dengan `WorkspaceResourceId`, `Kind = Web`, `ApplicationType = Web`, dan lokasi.
4. Ambil `ConnectionString`, `InstrumentationKey`, `AppId` dari `component.Data`; simpan sebagai config/secret, bukan di source.
5. Bila perlu API key telemetri: buat lewat `component.GetApplicationInsightsApiKeys()` dengan `LinkedReadProperties`/`LinkedWriteProperties` eksplisit.
6. Verifikasi dengan `az monitor app-insights component show` dan cocokkan workspaceResourceId.

## Perintah

```bash
dotnet add package Azure.ResourceManager.ApplicationInsights
az monitor app-insights component show -g "$AZURE_RESOURCE_GROUP" -a "$AI_NAME" \
  --query "{conn:connectionString,appId:appId,workspace:workspaceResourceId}" -o json
az monitor app-insights component show -g "$AZURE_RESOURCE_GROUP" -a "$AI_NAME" --query connectionString -o tsv
az resource list --resource-type microsoft.insights/components -g "$AZURE_RESOURCE_GROUP" -o table
```

## Jebakan

- Component baru harus workspace-based: isi `WorkspaceResourceId`; classic sudah pensiun untuk data baru.
- `Kind`/`ApplicationType` harus `web`; kalau tidak, alur portal dan SDK tidak mengenali component sebagai App Insights web.
- Connection string lebih diutamakan daripada instrumentation key; isinya memuat IngestionEndpoint + LiveEndpoint.
- Connection string dan instrumentation key adalah kredensial tulis telemetri: jangan commit; rotasi bila bocor.
- Nama component harus unik dalam resource group; nama yang baru dihapus bisa tertahan saat soft-delete.
- Menghapus component tidak menghapus data di workspace; biaya retensi tetap berjalan.

## Verifikasi

- Jalankan `az monitor app-insights component show` 2×; connectionString dan workspaceResourceId harus stabil.
- Bandingkan `component.Data.ConnectionString` dari kode dengan output CLI — harus identik.
- Uji workspaceResourceId kosong/salah; deployment harus gagal, bukan membuat component classic.

## Sumber

- https://github.com/Azure/azure-sdk-for-net/blob/main/sdk/applicationinsights/Azure.ResourceManager.ApplicationInsights/README.md
- https://learn.microsoft.com/en-us/azure/azure-monitor/app/app-insights-overview
- https://learn.microsoft.com/en-us/azure/azure-monitor/app/connection-strings
