---
name: azure-resource-manager-postgresql-dotnet
description: 'Use when creating PostgreSQL Flexible Server resources.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-resource-manager-postgresql-dotnet

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-dotnet/skills/azure-resource-manager-postgresql-dotnet/SKILL.md` (sumber asli).

# Azure.ResourceManager.PostgreSql (.NET)

Azure Resource Manager SDK for managing PostgreSQL Flexible Server deployments.

## Installation

```bash
dotnet add package Azure.ResourceManager.PostgreSql
dotnet add package Azure.Identity
```

**Current Version**: v1.2.0 (GA)  
**API Version**: 2023-12-01-preview

> **Note**: This skill focuses on PostgreSQL Flexible Server. Single Server is deprecated and scheduled for retirement.

## Environment Variables

```bash
AZURE_SUBSCRIPTION_ID=<your-subscription-id>  # Required: Azure subscription ID
AZURE_RESOURCE_GROUP=<your-resource-group>  # Required: resource group name
AZURE_POSTGRESQL_SERVER_NAME=<your-postgresql-server>  # Required: PostgreSQL Flexible Server name
AZURE_TOKEN_CREDENTIALS=prod  # Required only if DefaultAzureCredential is used in production
```

## Authentication

```csharp
using Azure.Identity;
using Azure.ResourceManager;
using Azure.ResourceManager.PostgreSql;
using Azure.ResourceManager.PostgreSql.FlexibleServers;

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
    └── PostgreSqlFlexibleServer              # PostgreSQL Flexible Server instance
        ├── PostgreSqlFlexibleServerDatabase  # Database within the server
        ├── PostgreSqlFlexibleServerFirewallRule # IP firewall rules
        ├── PostgreSqlFlexibleServerConfiguration # Server parameters
        ├── PostgreSqlFlexibleServerBackup    # Backup information
        ├── PostgreSqlFlexibleServerActiveDirectoryAdministrator # Entra ID admin
        └── PostgreSqlFlexibleServerVirtualEndpoint # Read replica endpoints
```

## Core Workflows

### 1. Create PostgreSQL Flexible Server

```csharp
using Azure.ResourceManager.PostgreSql.FlexibleServers;
using Azure.ResourceManager.PostgreSql.FlexibleServers.Models;

ResourceGroupResource resourceGroup = await client
    .GetDefaultSubscriptionAsync()
    .Result
    .GetResourceGroupAsync("my-resource-group");

PostgreSqlFlexibleServerCollection servers = resourceGroup.GetPostgreSqlFlexibleServers();

PostgreSqlFlexibleServerData data = new PostgreSqlFlexibleServerData(AzureLocation.EastUS)
{
    Sku = new PostgreSqlFlexibleServerSku("Standard_D2ds_v4", PostgreSqlFlexibleServerSkuTier.GeneralPurpose),
    AdministratorLogin = "pgadmin",
    AdministratorLoginPassword = "YourSecurePassword123!",
    Version = PostgreSqlFlexibleServerVersion.Ver16,
    Storage = new PostgreSqlFlexibleServerStorage
    {
        StorageSizeInGB = 128,
        AutoGrow = StorageAutoGrow.Enabled,
        Tier = PostgreSqlStorageTierName.P30
    },
    Backup = new PostgreSqlFlexibleServerBackupProperties
    {
        BackupRetentionDays = 7,
        GeoRedundantBackup = PostgreSqlFlexibleServerGeoRedundantBackupEnum.Disabled
    },
    HighAvailability = new PostgreSqlFlexibleServerHighAvailability
    {
        Mode = PostgreSqlFlexibleServerHighAvailabilityMode.ZoneRedundant,
        StandbyAvailabilityZone = "2"
    },
    AvailabilityZone = "1",
    AuthConfig = new PostgreSqlFlexibleServerAuthConfig
    {
        ActiveDirectoryAuth = PostgreSqlFlexibleServerActiveDirectoryAuthEnum.Enabled,
        PasswordAuth = PostgreSqlFlexibleServerPasswordAuthEnum.Enabled
    }
};

ArmOperation<PostgreSqlFlexibleServerResource> operation = await servers
    .CreateOrUpdateAsync(WaitUntil.Completed, "my-postgresql-server", data);

PostgreSqlFlexibleServerResource server = operation.Value;
Console.WriteLine($"Server created: {server.Data.FullyQualifiedDomainName}");
```

### 2. Create Database

```csharp
PostgreSqlFlexibleServerResource server = await resourceGroup
    .GetPostgreSqlFlexibleServerAsync("my-postgresql-server");

PostgreSqlFlexibleServerDatabaseCollection databases = server.GetPostgreSqlFlexibleServerDatabases();

PostgreSqlFlexibleServerDatabaseData databaseData = new PostgreSqlFlexibleServerDatabaseData();

var databaseOperation = await databases.CreateOrUpdateAsync(
    WaitUntil.Completed,
    "my-database",
    databaseData);

PostgreSqlFlexibleServerDatabaseResource database = databaseOperation.Value;
```

## When to Use — kapan dipakai

- Menerapkan PostgreSQL Flexible Server lewat ARM .NET: SKU, storage, versi, HA, backup, dan database.
- Butuh firewall rule atau autentikasi Entra ID untuk server yang dibuat dari kode.
- Provisioning Flexible Server gagal/tidak muncul dan perlu cek region, SKU, atau long-running operation.
- Bukan untuk: query data (`psql`/Npgsql) atau memakai PostgreSQL Single Server yang sudah pensiun; skill ini control plane.

## Alur kerja

1. Cek region + versi + SKU yang tersedia; stockout region sering jadi penyebab gagal.
2. `dotnet add package Azure.ResourceManager.PostgreSql`; siapkan ArmClient + resource group.
3. Buat `PostgreSqlFlexibleServerData` dengan SKU, storage, versi, admin login/password (isi dari secret, bukan literal), lalu `CreateOrUpdateAsync(WaitUntil.Completed, ...)`.
4. Buat database lewat `server.GetPostgreSqlFlexibleServerDatabases()`.
5. Tambahkan firewall rule (`GetPostgreSqlFlexibleServerFirewallRules()`) atau private endpoint sebelum aplikasi konek.
6. Verifikasi state, versi, SKU, database, dan firewall rule lewat `az postgres flexible-server`.

## Perintah

```bash
dotnet add package Azure.ResourceManager.PostgreSql
az postgres flexible-server list -g "$AZURE_RESOURCE_GROUP" -o table
az postgres flexible-server show -g "$AZURE_RESOURCE_GROUP" -n "$PG_NAME" \
  --query "{state:state,version:version,sku:sku.name,tier:sku.tier}" -o json
az postgres flexible-server db list -g "$AZURE_RESOURCE_GROUP" -s "$PG_NAME" -o table
az postgres flexible-server firewall-rule list -g "$AZURE_RESOURCE_GROUP" -n "$PG_NAME" -o table
```

## Jebakan

- Provisioning Flexible Server butuh 10–20 menit; `WaitUntil.Completed` cocok untuk batch, bukan untuk CLI interaktif tanpa timeout.
- Default tidak ada firewall rule: koneksi klien ditolak sampai rule dibuat atau private endpoint dipasang.
- Jangan taruh admin password di source; ambil dari Key Vault/env dan rotasi setelah provisioning.
- SKU/versi tidak tersedia di semua region; cek dulu alih-alih retry buta.
- Storage tidak bisa diperkecil; ukuran awal menentukan biaya jangka panjang.
- Nama server harus lowercase alnum/hyphen dan unik global per region.
- HA zone-redundant butuh minimal dua zone; jangan aktifkan di region single-zone.
- Single Server sudah pensiun — jangan ikuti contoh lama yang masih memakai `Microsoft.DBforPostgreSQL/servers`.

## Verifikasi

- `az postgres flexible-server show` 2×: state `Ready`, versi dan SKU sama dengan permintaan.
- Coba koneksi sebelum dan sesudah firewall rule; harus transition dari ditolak ke berhasil.
- Cek `az postgres flexible-server db list` memuat database yang dibuat kode.

## Sumber

- https://github.com/Azure/azure-sdk-for-net/blob/main/sdk/postgresql/Azure.ResourceManager.PostgreSql/README.md
- https://learn.microsoft.com/en-us/azure/postgresql/flexible-server/overview
- https://learn.microsoft.com/en-us/azure/postgresql/flexible-server/quickstart-create-server-portal
