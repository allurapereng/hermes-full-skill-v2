---
name: azure-mgmt-apimanagement-dotnet
description: 'Use when provisioning API Management services via .NET.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-mgmt-apimanagement-dotnet

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-dotnet/skills/azure-mgmt-apimanagement-dotnet/SKILL.md` (sumber asli).

# Azure.ResourceManager.ApiManagement (.NET)

Management plane SDK for provisioning and managing Azure API Management resources via Azure Resource Manager.

> **⚠️ Management vs Data Plane**
> - **This SDK (Azure.ResourceManager.ApiManagement)**: Create services, APIs, products, subscriptions, policies, users, groups
> - **Data Plane**: Direct API calls to your APIM gateway endpoints

## Installation

```bash
dotnet add package Azure.ResourceManager.ApiManagement
dotnet add package Azure.Identity
```

**Current Version**: v1.3.0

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
using Azure.ResourceManager.ApiManagement;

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
        └── ApiManagementServiceResource
            ├── ApiResource
            │   ├── ApiOperationResource
            │   │   └── ApiOperationPolicyResource
            │   ├── ApiPolicyResource
            │   ├── ApiSchemaResource
            │   └── ApiDiagnosticResource
            ├── ApiManagementProductResource
            │   ├── ProductApiResource
            │   ├── ProductGroupResource
            │   └── ProductPolicyResource
            ├── ApiManagementSubscriptionResource
            ├── ApiManagementPolicyResource
            ├── ApiManagementUserResource
            ├── ApiManagementGroupResource
            ├── ApiManagementBackendResource
            ├── ApiManagementGatewayResource
            ├── ApiManagementCertificateResource
            ├── ApiManagementNamedValueResource
            └── ApiManagementLoggerResource
```

## Core Workflow

### 1. Create API Management Service

```csharp
using Azure.ResourceManager.ApiManagement;
using Azure.ResourceManager.ApiManagement.Models;

// Get resource group
var resourceGroup = await subscription
    .GetResourceGroupAsync("my-resource-group");

// Define service
var serviceData = new ApiManagementServiceData(
    location: AzureLocation.EastUS,
    sku: new ApiManagementServiceSkuProperties(
        ApiManagementServiceSkuType.Developer, 
        capacity: 1),
    publisherEmail: "admin@contoso.com",
    publisherName: "Contoso");

// Create service (long-running operation - can take 30+ minutes)
var serviceCollection = resourceGroup.Value.GetApiManagementServices();
var operation = await serviceCollection.CreateOrUpdateAsync(
    WaitUntil.Completed,
    "my-apim-service",
    serviceData);

ApiManagementServiceResource service = operation.Value;
```

### 2. Create an API

```csharp
var apiData = new ApiCreateOrUpdateContent
{
    DisplayName = "My API",
    Path = "myapi",
    Protocols = { ApiOperationInvokableProtocol.Https },
    ServiceUri = new Uri("https://backend.contoso.com/api")
};

var apiCollection = service.GetApis();
var apiOperation = await apiCollection.CreateOrUpdateAsync(
    WaitUntil.Completed,
    "my-api",
    apiData);

ApiResource api = apiOperation.Value;
```

### 3. Create a Product

```csharp
var productData = new ApiManagementProductData
{
    DisplayName = "Starter",
    Description = "Starter tier with limited access",
    IsSubscriptionRequired = true,
    ApprovalRequired = false
};

var productCollection = service.GetApiManagementProducts();
var productOperation = await productCollection.CreateOrUpdateAsync(
    WaitUntil.Completed,
    "starter",
    productData);

ApiManagementProductResource product = productOperation.Value;
```

## When to Use — kapan dipakai

- Membuat API Management service, API, product, atau subscription lewat ARM .NET.
- Butuh mengatur SKU/capacity, publisher, atau memeriksa provisioning APIM yang lama (30+ menit).
- Menyiapkan produk + API agar bisa dipakai tim lewat gateway.
- Bukan untuk: memanggil API lewat gateway (pakai curl + `Ocp-Apim-Subscription-Key`), atau menulis policy XML di portal; skill ini control plane.

## Alur kerja

1. Tentukan SKU (Developer hanya untuk dev, tanpa SLA), capacity, publisher name/email, dan region.
2. `dotnet add package Azure.ResourceManager.ApiManagement`; siapkan ArmClient + resource group.
3. Buat service: `GetApiManagementServices().CreateOrUpdateAsync(WaitUntil.Completed, nama, serviceData)`.
4. Buat API (`service.GetApis()`) dengan `Path` unik dalam service, `Protocols`, dan `ServiceUri` backend.
5. Buat product (`service.GetApiManagementProducts()`) lalu hubungkan API ke product.
6. Verifikasi provisioningState, gatewayUrl, daftar API, dan product lewat `az apim`.

## Perintah

```bash
dotnet add package Azure.ResourceManager.ApiManagement
az extension add --name apim
az apim list -g "$AZURE_RESOURCE_GROUP" -o table
az apim show -g "$AZURE_RESOURCE_GROUP" -n "$APIM_NAME" \
  --query "{state:provisioningState,gateway:gatewayUrl}" -o json
az apim api list --service-name "$APIM_NAME" -g "$AZURE_RESOURCE_GROUP" -o table
az apim product list --service-name "$APIM_NAME" -g "$AZURE_RESOURCE_GROUP" -o table
```

## Jebakan

- Provisioning APIM bisa 30–60 menit; jangan anggap hang — cek provisioningState berkala.
- Developer SKU tidak punya SLA dan tidak untuk produksi; jangan pakai sebagai default akhir.
- Nama service harus unik global; nama yang baru dihapus bisa tertahan sementara.
- `Path` API harus unik di dalam service; bentrok membuat operasi gagal.
- Product dengan `IsSubscriptionRequired = true` butuh subscription sebelum dipanggil; tanpa itu 401.
- Policy diwarisi berlapis: service → product → API → operation; policy yang salah tempat sulit dilacak.
- Simpan secret di named value/Key Vault, bukan literal di policy XML.
- `az apim` butuh ekstensi; tanpa `az extension add --name apim` perintah tidak dikenali.

## Verifikasi

- `az apim show` 2×: provisioningState `Succeeded` dan gatewayUrl sama.
- Daftar API/product dari CLI cocok dengan yang dibuat kode (nama dan path).
- Panggil API tanpa subscription key → harus 401; dengan key valid → sampai backend.

## Sumber

- https://github.com/Azure/azure-sdk-for-net/blob/main/sdk/apimanagement/Azure.ResourceManager.ApiManagement/README.md
- https://learn.microsoft.com/en-us/azure/api-management/api-management-key-concepts
- https://learn.microsoft.com/en-us/azure/api-management/api-management-policies
