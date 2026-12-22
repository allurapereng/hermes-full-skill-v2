---
name: azure-resource-manager-cosmosdb-dotnet
description: 'Use when provisioning Cosmos DB accounts via ARM .NET.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-resource-manager-cosmosdb-dotnet

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-dotnet/skills/azure-resource-manager-cosmosdb-dotnet/SKILL.md` (sumber asli).

# Azure.ResourceManager.CosmosDB (.NET)

Management plane SDK for provisioning and managing Azure Cosmos DB resources via Azure Resource Manager.

> **⚠️ Management vs Data Plane**
> - **This SDK (Azure.ResourceManager.CosmosDB)**: Create accounts, databases, containers, configure throughput, manage RBAC
> - **Data Plane SDK (Microsoft.Azure.Cosmos)**: CRUD operations on documents, queries, stored procedures execution

## Installation

```bash
dotnet add package Azure.ResourceManager.CosmosDB
dotnet add package Azure.Identity
```

**Current Versions**: Stable v1.4.0, Preview v1.4.0-beta.13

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
using Azure.ResourceManager.CosmosDB;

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
        └── CosmosDBAccountResource
            ├── CosmosDBSqlDatabaseResource
            │   └── CosmosDBSqlContainerResource
            │       ├── CosmosDBSqlStoredProcedureResource
            │       ├── CosmosDBSqlTriggerResource
            │       └── CosmosDBSqlUserDefinedFunctionResource
            ├── CassandraKeyspaceResource
            ├── GremlinDatabaseResource
            ├── MongoDBDatabaseResource
            └── CosmosDBTableResource
```

## Core Workflow

### 1. Create Cosmos DB Account

```csharp
using Azure.ResourceManager.CosmosDB;
using Azure.ResourceManager.CosmosDB.Models;

// Get resource group
var resourceGroup = await subscription
    .GetResourceGroupAsync("my-resource-group");

// Define account
var accountData = new CosmosDBAccountCreateOrUpdateContent(
    location: AzureLocation.EastUS,
    locations: new[]
    {
        new CosmosDBAccountLocation
        {
            LocationName = AzureLocation.EastUS,
            FailoverPriority = 0,
            IsZoneRedundant = false
        }
    })
{
    Kind = CosmosDBAccountKind.GlobalDocumentDB,
    ConsistencyPolicy = new ConsistencyPolicy(DefaultConsistencyLevel.Session),
    EnableAutomaticFailover = true
};

// Create account (long-running operation)
var accountCollection = resourceGroup.Value.GetCosmosDBAccounts();
var operation = await accountCollection.CreateOrUpdateAsync(
    WaitUntil.Completed,
    "my-cosmos-account",
    accountData);

CosmosDBAccountResource account = operation.Value;
```

### 2. Create SQL Database

```csharp
var databaseData = new CosmosDBSqlDatabaseCreateOrUpdateContent(
    new CosmosDBSqlDatabaseResourceInfo("my-database"));

var databaseCollection = account.GetCosmosDBSqlDatabases();
var dbOperation = await databaseCollection.CreateOrUpdateAsync(
    WaitUntil.Completed,
    "my-database",
    databaseData);

CosmosDBSqlDatabaseResource database = dbOperation.Value;
```

### 3. Create SQL Container

```csharp
var containerData = new CosmosDBSqlContainerCreateOrUpdateContent(
    new CosmosDBSqlContainerResourceInfo("my-container")
    {
        PartitionKey = new CosmosDBContainerPartitionKey
        {
            Paths = { "/partitionKey" },
            Kind = CosmosDBPartitionKind.Hash
        },
        IndexingPolicy = new CosmosDBIndexingPolicy
        {
            Automatic = true
        }
    });

var containerCollection = database.GetCosmosDBSqlContainers();
var containerOperation = await containerCollection.CreateOrUpdateAsync(
    WaitUntil.Completed,
    "my-container",
    containerData);

CosmosDBSqlContainerResource container = containerOperation.Value;
```

## When to Use — kapan dipakai

- Membuat atau mengubah akun Cosmos DB SQL API, database, dan container lewat ARM .NET (partition key, indexing policy, throughput).
- Butuh mengatur consistency level, lokasi/failover, atau memeriksa kenapa provisioning akun lambat/gagal.
- Ingin memverifikasi account/database/container sudah ada sebelum aplikasi memakai data plane.
- Bukan untuk: CRUD data-plane (`Microsoft.Azure.Cosmos`), query, atau provisioning API MongoDB/Cassandra/Gremlin; skill ini control plane.

## Alur kerja

1. `dotnet add package Azure.ResourceManager.CosmosDB`; siapkan ArmClient + resource group.
2. Buat akun dengan `CreateOrUpdateAsync(WaitUntil.Completed, nama, accountData)`: `locations`, `Kind = GlobalDocumentDB`, `ConsistencyPolicy`, `EnableAutomaticFailover`.
3. Buat database SQL: `account.GetCosmosDBSqlDatabases().CreateOrUpdateAsync(...)`.
4. Buat container: `database.GetCosmosDBSqlContainers()` dengan `PartitionKey.Paths` + `Kind = Hash` dan `IndexingPolicy` eksplisit.
5. Atur throughput (manual/autoscale) dan consistency sesuai beban; jangan mengandalkan default untuk produksi.
6. Verifikasi endpoint, database, dan container lewat `az cosmosdb`.

## Perintah

```bash
dotnet add package Azure.ResourceManager.CosmosDB
az cosmosdb list -g "$AZURE_RESOURCE_GROUP" -o table
az cosmosdb show -g "$AZURE_RESOURCE_GROUP" -n "$COSMOS_NAME" \
  --query "{endpoint:documentEndpoint,consistency:consistencyPolicy.defaultConsistencyLevel}" -o json
az cosmosdb sql database list -g "$AZURE_RESOURCE_GROUP" -a "$COSMOS_NAME" -o table
az cosmosdb sql container list -g "$AZURE_RESOURCE_GROUP" -a "$COSMOS_NAME" -d "$DB_NAME" -o table
```

## Jebakan

- Nama akun unik global, lowercase, hanya huruf/angka/hyphen — bentrok dengan akun lain di seluruh Azure.
- Partition key path case-sensitive dan tidak bisa diubah setelah container dibuat; pilih path dari awal.
- Pembuatan akun 5–15 menit; `WaitUntil.Completed` bisa time out di job pendek.
- Throughput manual vs autoscale vs serverless beda model biaya; free tier hanya satu per subscription.
- Consistency level ditentukan per akun (default Session) dan memengaruhi biaya/latensi baca.
- Data-plane CRUD memakai paket `Microsoft.Azure.Cosmos`, bukan paket ARM ini.
- HTTP 429 adalah throttling runtime dari data plane, bukan kegagalan provisioning ARM.

## Verifikasi

- `az cosmosdb show` 2×: documentEndpoint dan consistency stabil, cocok dengan data dari kode.
- Cek `az cosmosdb sql container list` memuat container dengan partition key path yang diminta.
- Uji nama partisi tidak valid/kosong; container creation harus gagal dengan pesan jelas.

## Sumber

- https://github.com/Azure/azure-sdk-for-net/blob/main/sdk/cosmosdb/Azure.ResourceManager.CosmosDB/README.md
- https://learn.microsoft.com/en-us/azure/cosmos-db/introduction
- https://learn.microsoft.com/en-us/azure/cosmos-db/nosql/quickstart-portal
