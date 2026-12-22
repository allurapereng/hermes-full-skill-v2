---
name: azure-mgmt-mongodbatlas-dotnet
description: 'Use when provisioning MongoDB Atlas ARM resources.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-mgmt-mongodbatlas-dotnet

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-dotnet/skills/azure-mgmt-mongodbatlas-dotnet/SKILL.md` (sumber asli).

# Azure.ResourceManager.MongoDBAtlas SDK

Manage MongoDB Atlas Organizations as Azure ARM resources with unified billing through Azure Marketplace.

## When to Use

- Membuat/membaca/menghapus **organisasi MongoDB Atlas** sebagai resource ARM agar tagihan lewat Azure Marketplace.
- Need ARM-level automation (Bicep/ARM/PowerShell/.NET) untuk `MongoDB.Atlas/organizations` dan integrasi billing.
- Bukan untuk: membuat cluster, database, collection, user/role Atlas — itu lewat Atlas API/CLI setelah organisasi ada.

## Alur Kerja

1. Pastikan resource provider `MongoDB.Atlas` terdaftar dan subscription/RG ada.
2. Terima ketentuan Marketplace untuk offer/plan yang dipakai (prasyarat create).
3. Susun `MongoDBAtlasOrganizationData` + `MarketplaceDetails` + `UserDetails` + `PartnerProperties`.
4. Buat lewat collection `GetMongoDBAtlasOrganizations().CreateOrUpdateAsync(...)`, tunggu `WaitUntil.Completed`.
5. Ambil `Id`/`Data`, verifikasi di portal/CLI, lalu lanjut ke Atlas API untuk cluster.

## Perintah Nyata

```bash
dotnet add package Azure.ResourceManager.MongoDBAtlas --version 1.0.0
dotnet add package Azure.ResourceManager
dotnet add package Azure.Identity

# provider & prasyarat
az provider register -n MongoDB.Atlas
az provider show -n MongoDB.Atlas --query registrationState -o tsv

# terima term marketplace (format publisher/product/plan sesuai offer)
az term accept --publisher mongodb --product mongodb_atlas_azure_native_prod --plan private_plan

# verifikasi resource yang ada
az resource list --resource-type MongoDB.Atlas/organizations -o table
```

```bash
export AZURE_SUBSCRIPTION_ID="<sub-id>"
export AZURE_RESOURCE_GROUP="<rg>"
export AZURE_TOKEN_CREDENTIALS=prod   # produksi
```

## Package Information

| Property | Value |
|----------|-------|
| Package | `Azure.ResourceManager.MongoDBAtlas` |
| Version | 1.0.0 (GA) |
| API Version | 2025-06-01 |
| Resource Type | `MongoDB.Atlas/organizations` |
| NuGet | [Azure.ResourceManager.MongoDBAtlas](https://www.nuget.org/packages/Azure.ResourceManager.MongoDBAtlas) |

## Installation

```bash
dotnet add package Azure.ResourceManager.MongoDBAtlas
dotnet add package Azure.Identity
dotnet add package Azure.ResourceManager
```

## Important Scope Limitation

This SDK manages **MongoDB Atlas Organizations as Azure ARM resources** for marketplace integration. It does NOT directly manage:
- Atlas clusters
- Databases
- Collections
- Users/roles

For cluster management, use the MongoDB Atlas API directly after creating the organization.

## Environment Variables

```bash
AZURE_SUBSCRIPTION_ID=<your-subscription-id> # Required: Azure subscription ID
AZURE_RESOURCE_GROUP=<your-resource-group> # Required: Azure resource group name
AZURE_TOKEN_CREDENTIALS=prod  # Required only if DefaultAzureCredential is used in production
AZURE_TENANT_ID=<your-tenant-id> # For service principal auth (optional)
AZURE_CLIENT_ID=<your-client-id> # For service principal auth (optional)
AZURE_CLIENT_SECRET=<your-client-secret> # For service principal auth (optional)
```

## Authentication

```csharp
using Azure.Identity;
using Azure.ResourceManager;
using Azure.ResourceManager.MongoDBAtlas;
using Azure.ResourceManager.MongoDBAtlas.Models;

// Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
var credential = new DefaultAzureCredential(
    DefaultAzureCredential.DefaultEnvironmentVariableName
);
// Or use a specific credential directly in production:
// See https://learn.microsoft.com/dotnet/api/overview/azure/identity-readme?view=azure-dotnet#credential-classes
// var credential = new ManagedIdentityCredential();
var armClient = new ArmClient(credential);
```

## Core Types

| Type | Purpose |
|------|---------|
| `MongoDBAtlasOrganizationResource` | ARM resource representing an Atlas organization |
| `MongoDBAtlasOrganizationCollection` | Collection of organizations in a resource group |
| `MongoDBAtlasOrganizationData` | Data model for organization resource |
| `MongoDBAtlasOrganizationProperties` | Organization-specific properties |
| `MongoDBAtlasMarketplaceDetails` | Azure Marketplace subscription details |
| `MongoDBAtlasOfferDetails` | Marketplace offer configuration |
| `MongoDBAtlasUserDetails` | User information for the organization |
| `MongoDBAtlasPartnerProperties` | MongoDB-specific properties (org name, ID) |

## Workflows

### Get Organization Collection

```csharp
// Get resource group
var subscription = await armClient.GetDefaultSubscriptionAsync();
var resourceGroup = await subscription.GetResourceGroupAsync("my-resource-group");

// Get organizations collection
MongoDBAtlasOrganizationCollection organizations =
    resourceGroup.Value.GetMongoDBAtlasOrganizations();
```

### Create Organization

```csharp
var organizationName = "my-atlas-org";
var location = AzureLocation.EastUS2;

// Build organization data
var organizationData = new MongoDBAtlasOrganizationData(location)
{
    Properties = new MongoDBAtlasOrganizationProperties(
        marketplace: new MongoDBAtlasMarketplaceDetails(
            subscriptionId: "your-azure-subscription-id",
            offerDetails: new MongoDBAtlasOfferDetails(
                publisherId: "mongodb",
                offerId: "mongodb_atlas_azure_native_prod",
                planId: "private_plan",
                planName: "Pay as You Go (Free) (Private)",
                termUnit: "P1M",
                termId: "gmz7xq9ge3py"
            )
        ),
        user: new MongoDBAtlasUserDetails(
            emailAddress: "admin@example.com",
            upn: "admin@example.com"
        )
        {
            FirstName = "Admin",
            LastName = "User"
        }
    )
    {
        PartnerProperties = new MongoDBAtlasPartnerProperties
        {
            OrganizationName = organizationName
        }
    }
};

var operation = await organizations.CreateOrUpdateAsync(
    WaitUntil.Completed,
    organizationName,
    organizationData);
var organization = operation.Value;
Console.WriteLine($"Created: {organization.Id}");
```

### List Organizations

```csharp
await foreach (var org in organizations.GetAllAsync())
{
    Console.WriteLine($"{org.Data.Name} | {org.Data.Properties?.PartnerProperties?.OrganizationId}");
}
```

### Delete Organization

```csharp
var org = await organizations.GetAsync("my-atlas-org");
await org.Value.DeleteAsync(WaitUntil.Completed);
```

## Verifikasi

```bash
az resource show --resource-type MongoDB.Atlas/organizations -n my-atlas-org -g "$AZURE_RESOURCE_GROUP" \
  --query "{name:name,state:properties.provisioningState}" -o json
```

- Jalankan `GetAllAsync` 2×; organisasi yang sama harus muncul dengan ID sama.
- Pastikan create mengembalikan `Succeeded` (bukan hanya request terkirim).
- Cek tagihan/marketplace di portal; org tanpa resource ARM yang benar = tidak tertagih benar.

## Jebakan

- SDK ini **hanya** mengelola resource organisasi; cluster/database/user tetap lewat Atlas API (butuh API key Atlas).
- Belum menerima Marketplace term untuk offer/plan → create gagal validasi; selesaikan `az term accept` dulu.
- Resource provider `MongoDB.Atlas` belum terdaftar di subscription → error `ResourceProviderNotRegistered`.
- `SubscriptionId` di `MarketplaceDetails` adalah **Azure subscription** yang menagih, bukan ID Atlas.
- `Location` harus lokasi yang didukung offer; jangan asal memakai `eastus`.
- `PartnerProperties.OrganizationName` harus unik; nama sama akan bentrok.
- Service principal butuh role berkontribusi pada scope RG; `DefaultAzureCredential` lokal butuh `az login`.
- Jangan hapus organisasi sebelum cluster/data dipastikan tidak dipakai — delete ARM tidak selalu menghapus data Atlas.

## Sumber

- https://learn.microsoft.com/dotnet/api/overview/azure/resourcemanager.mongodbatlas-readme
- https://www.nuget.org/packages/Azure.ResourceManager.MongoDBAtlas
- https://github.com/Azure/azure-sdk-for-net/tree/main/sdk/mongodbatlas/Azure.ResourceManager.MongoDBAtlas
- https://learn.microsoft.com/azure/marketplace/
