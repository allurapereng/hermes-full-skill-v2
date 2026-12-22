---
name: azure-data-tables-java
description: 'Use when Azure Table or Cosmos Table needs Java CRUD.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-data-tables-java

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-java/skills/azure-data-tables-java/SKILL.md` (sumber asli).

# Azure Tables SDK for Java

Build table storage applications using the Azure Tables SDK for Java. Works with both Azure Table Storage and Cosmos DB Table API.

## Installation

```xml
<dependency>
  <groupId>com.azure</groupId>
  <artifactId>azure-data-tables</artifactId>
  <version>12.6.0-beta.1</version>
</dependency>
```

## Client Creation

### With Connection String

```java
import com.azure.data.tables.TableServiceClient;
import com.azure.data.tables.TableServiceClientBuilder;
import com.azure.data.tables.TableClient;

TableServiceClient serviceClient = new TableServiceClientBuilder()
    .connectionString("<your-connection-string>")
    .buildClient();
```

### With Shared Key

```java
import com.azure.core.credential.AzureNamedKeyCredential;

AzureNamedKeyCredential credential = new AzureNamedKeyCredential(
    "<account-name>",
    "<account-key>");

TableServiceClient serviceClient = new TableServiceClientBuilder()
    .endpoint("<your-table-account-url>")
    .credential(credential)
    .buildClient();
```

### With SAS Token

```java
TableServiceClient serviceClient = new TableServiceClientBuilder()
    .endpoint("<your-table-account-url>")
    .sasToken("<sas-token>")
    .buildClient();
```

### With DefaultAzureCredential (Storage only)

```java
import com.azure.core.credential.TokenCredential;
import com.azure.identity.AzureIdentityEnvVars;
import com.azure.identity.DefaultAzureCredentialBuilder;
import com.azure.identity.ManagedIdentityCredentialBuilder;

// Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
TokenCredential credential = new DefaultAzureCredentialBuilder()
    .requireEnvVars(AzureIdentityEnvVars.AZURE_TOKEN_CREDENTIALS)
    .build();
// Or use a specific credential directly in production:
// See https://learn.microsoft.com/java/api/overview/azure/identity-readme?view=azure-java-stable#credential-classes
// TokenCredential credential = new ManagedIdentityCredentialBuilder().build();

TableServiceClient serviceClient = new TableServiceClientBuilder()
    .endpoint("<your-table-account-url>")
    .credential(credential)
    .buildClient();
```

## Key Concepts

- **TableServiceClient**: Manage tables (create, list, delete)
- **TableClient**: Manage entities within a table (CRUD)
- **Partition Key**: Groups entities for efficient queries
- **Row Key**: Unique identifier within a partition
- **Entity**: A row with up to 252 properties (1MB Storage, 2MB Cosmos)

## Core Patterns

### Create Table

```java
// Create table (throws if exists)
TableClient tableClient = serviceClient.createTable("mytable");

// Create if not exists (no exception)
TableClient tableClient = serviceClient.createTableIfNotExists("mytable");
```

### Get Table Client

```java
// From service client
TableClient tableClient = serviceClient.getTableClient("mytable");

// Direct construction
TableClient tableClient = new TableClientBuilder()
    .connectionString("<connection-string>")
    .tableName("mytable")
    .buildClient();
```

### Create Entity

```java
import com.azure.data.tables.models.TableEntity;

TableEntity entity = new TableEntity("partitionKey", "rowKey")
    .addProperty("Name", "Product A")
    .addProperty("Price", 29.99)
    .addProperty("Quantity", 100)
    .addProperty("IsAvailable", true);

tableClient.createEntity(entity);
```

### Get Entity

```java
TableEntity entity = tableClient.getEntity("partitionKey", "rowKey");

String name = (String) entity.getProperty("Name");
Double price = (Double) entity.getProperty("Price");
System.out.printf("Product: %s, Price: %.2f%n", name, price);
```

### Update Entity

```java
import com.azure.data.tables.models.TableEntityUpdateMode;

// Merge (update only specified properties)
TableEntity updateEntity = new TableEntity("partitionKey", "rowKey")
    .addProperty("Price", 24.99);
tableClient.updateEntity(updateEntity, TableEntityUpdateMode.MERGE);

// Replace (replace entire entity)
TableEntity replaceEntity = new TableEntity("partitionKey", "rowKey")
    .addProperty("Name", "Product A Updated")
    .addProperty("Price", 24.99)
    .addProperty("Quantity", 150);
tableClient.updateEntity(replaceEntity, TableEntityUpdateMode.REPLACE);
```

### Upsert Entity

```java
// Insert or upda

## When to Use

- Membuat `TableServiceClient`/`TableClient` untuk Azure Table Storage atau Cosmos DB Table API.
- CRUD entity: create, get, update, upsert (`InsertOrReplace`/`InsertOrMerge`) dengan ETag.
- Memilih auth: connection string, shared key, SAS, atau `DefaultAzureCredential` (khusus Storage).

- Bukan untuk: Cosmos DB SQL/document API atau Blob/Queue storage; pakai skill azure-storage-blob-java atau SDK Cosmos yang sesuai.

## Alur kerja

1. Tambahkan `com.azure:azure-data-tables:12.6.0-beta.1`.
2. Pilih auth sesuai body: connection string (tercepat), shared key, SAS, atau `DefaultAzureCredential` — yang terakhir hanya untuk Azure Storage, bukan Cosmos Table API.
3. Bangun `TableServiceClientBuilder().connectionString(...).buildClient()`, lalu `getTableClient(name)` dan `createTableIfNotExists()`.
4. Bentuk `new TableEntity(partitionKey, rowKey).addProperty("Name", "Product A")`, lalu `createEntity`, `getEntity`, `updateEntity`, atau `upsertEntity`.
5. Baca balik entity (`getEntity`) untuk memastikan properti dan ETag tersimpan.

## Perintah nyata

```bash
az storage table list --account-name <acct> --auth-mode login -o table
az storage table create --name <table> --account-name <acct> --auth-mode login
az storage entity show --table-name <table> --partition-key <pk> --row-key <rk> --account-name <acct> --auth-mode login
mvn -q -DskipTests compile
```

## Jebakan

- `updateEntity` mengganti seluruh properti; untuk merge pertahankan properti lain pakai `upsertEntity(entity, TableEntityUpdateMode.MERGE)`.
- `PartitionKey`/`RowKey` wajib dan tidak boleh memuat `/`, `\`, `#`, `?`.
- `DefaultAzureCredential` tidak didukung untuk Cosmos DB Table API; di sana pakai connection string/shared key.
- Perbedaan Cosmos Table vs Storage Table (fitur dan batas) bisa membuat kode lolos di satu backend gagal di backend lain.

## Verifikasi

- `createEntity` lalu `getEntity` harus mengembalikan properti yang sama.
- `az storage entity show` mengonfirmasi entity ada di tabel yang benar (partition/row key persis).
- Uji update vs upsert pada entity yang sama; periksa properti lama utuh atau hilang sesuai mode.

## Sumber

Sumber asli: `microsoft/skills` — `.github/plugins/azure-sdk-java/skills/azure-data-tables-java/SKILL.md`

- https://learn.microsoft.com/java/api/overview/azure/data-tables-readme
- https://learn.microsoft.com/azure/cosmos-db/table/how-to-use-java
- https://github.com/Azure/azure-sdk-for-java/tree/main/sdk/tables/azure-data-tables
- https://github.com/microsoft/skills
