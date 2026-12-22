---
name: azure-cosmos-java
description: "Use when building Cosmos DB NoSQL CRUD clients in Java."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor-microsoft
tags: [azure, cosmos-db, nosql, java, sdk, data-plane]
triggers: ["Cosmos DB Java", "CosmosClientBuilder", "CosmosAsyncClient", "partition key", "consistency level", "create container"]
dependencies: ["java", "com.azure:azure-cosmos", "azure-sdk-bom"]
metadata:
  hermes:
    category: agent
    related_skills: ["azure-resource-manager-cosmosdb-dotnet", "azure-data-tables-java"]
---

# azure-cosmos-java

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-java/skills/azure-cosmos-java/SKILL.md` (sumber asli). Versi 2.0.0: frontmatter dan
> bagian kerja distandarkan; badan teknis dipulihkan penuh dari upstream (salinan lama terpotong di tengah bagian).

## When to use

- Menulis kode Java untuk baca/tulis/query item Cosmos DB NoSQL (SQL API).
- Butuh keputusan partition key, consistency level, atau penanganan 429 / Request Unit.
- Permintaan menyebut `CosmosClientBuilder`, `CosmosAsyncClient`, atau "Cosmos DB Java".

Bukan untuk: membuat/mengubah akun atau container lewat ARM (management plane); Cosmos DB for MongoDB/Table/Cassandra API; Redis; data plane SQL Server.

# Azure Cosmos DB SDK for Java

Client library for Azure Cosmos DB NoSQL API with global distribution and reactive patterns.

## Installation

```xml
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-cosmos</artifactId>
    <version>LATEST</version>
</dependency>
```

Or use Azure SDK BOM:

```xml
<dependencyManagement>
    <dependencies>
        <dependency>
            <groupId>com.azure</groupId>
            <artifactId>azure-sdk-bom</artifactId>
            <version>{bom_version}</version>
            <type>pom</type>
            <scope>import</scope>
        </dependency>
    </dependencies>
</dependencyManagement>

<dependencies>
    <dependency>
        <groupId>com.azure</groupId>
        <artifactId>azure-cosmos</artifactId>
    </dependency>
</dependencies>
```

## Environment Variables

```bash
COSMOS_ENDPOINT=https://<account>.documents.azure.com:443/
COSMOS_KEY=<your-primary-key>
```

## Authentication

### Key-based Authentication

```java
import com.azure.cosmos.CosmosClient;
import com.azure.cosmos.CosmosClientBuilder;

CosmosClient client = new CosmosClientBuilder()
    .endpoint(System.getenv("COSMOS_ENDPOINT"))
    .key(System.getenv("COSMOS_KEY"))
    .buildClient();
```

### Async Client

```java
import com.azure.cosmos.CosmosAsyncClient;

CosmosAsyncClient asyncClient = new CosmosClientBuilder()
    .endpoint(serviceEndpoint)
    .key(key)
    .buildAsyncClient();
```

### With Customizations

```java
import com.azure.cosmos.ConsistencyLevel;
import java.util.Arrays;

CosmosClient client = new CosmosClientBuilder()
    .endpoint(serviceEndpoint)
    .key(key)
    .directMode(directConnectionConfig, gatewayConnectionConfig)
    .consistencyLevel(ConsistencyLevel.SESSION)
    .connectionSharingAcrossClientsEnabled(true)
    .contentResponseOnWriteEnabled(true)
    .userAgentSuffix("my-application")
    .preferredRegions(Arrays.asList("West US", "East US"))
    .buildClient();
```

## Client Hierarchy

| Class | Purpose |
|-------|---------|
| `CosmosClient` / `CosmosAsyncClient` | Account-level operations |
| `CosmosDatabase` / `CosmosAsyncDatabase` | Database operations |
| `CosmosContainer` / `CosmosAsyncContainer` | Container/item operations |

## Core Workflow

### Create Database

```java
// Sync
client.createDatabaseIfNotExists("myDatabase")
    .map(response -> client.getDatabase(response.getProperties().getId()));

// Async with chaining
asyncClient.createDatabaseIfNotExists("myDatabase")
    .map(response -> asyncClient.getDatabase(response.getProperties().getId()))
    .subscribe(database -> System.out.println("Created: " + database.getId()));
```

### Create Container

```java
asyncClient.createDatabaseIfNotExists("myDatabase")
    .flatMap(dbResponse -> {
        String databaseId = dbResponse.getProperties().getId();
        return asyncClient.getDatabase(databaseId)
            .createContainerIfNotExists("myContainer", "/partitionKey")
            .map(containerResponse -> asyncClient.getDatabase(databaseId)
                .getContainer(containerResponse.getProperties().getId()));
    })
    .subscribe(container -> System.out.println("Container: " + container.getId()));
```

### CRUD Operations

```java
import com.azure.cosmos.models.PartitionKey;

CosmosAsyncContainer container = asyncClient
    .getDatabase("myDatabase")
    .getContainer("myContainer");

// Create
container.createItem(new User("1", "John Doe", "john@example.com"))
    .flatMap(response -> {
        System.out.println("Created: " + response.getItem());
        // Read
        return container.readItem(
            response.getItem().getId(),
            new PartitionKey(response.getItem().getId()),
            User.class);
    })
    .flatMap(response -> {
        System.out.println("Read: " + response.getItem());
        // Update
        User user = response.getItem();
        user.setEmail("john.doe@example.com");
        return container.replaceItem(
            user,
            user.getId(),
            new PartitionKey(user.getId()));
    })
    .flatMap(response -> {
        // Delete
        return container.deleteItem(
            response.getItem().getId(),
            new PartitionKey(response.getItem().getId()));
    })
    .block();
```

### Query Documents

```java
import com.azure.cosmos.models.CosmosQueryRequestOptions;
import com.azure.cosmos.util.CosmosPagedIterable;

CosmosContainer container = client.getDatabase("myDatabase").getContainer("myContainer");

String query = "SELECT * FROM c WHERE c.status = @status";
CosmosQueryRequestOptions options = new CosmosQueryRequestOptions();

CosmosPagedIterable<User> results = container.queryItems(
    query,
    options,
    User.class
);

results.forEach(user -> System.out.println("User: " + user.getName()));
```

## Key Concepts

### Partition Keys

Choose a partition key with:
- High cardinality (many distinct values)
- Even distribution of data and requests
- Frequently used in queries

### Consistency Levels

| Level | Guarantee |
|-------|-----------|
| Strong | Linearizability |
| Bounded Staleness | Consistent prefix with bounded lag |
| Session | Consistent prefix within session |
| Consistent Prefix | Reads never see out-of-order writes |
| Eventual | No ordering guarantee |

### Request Units (RUs)

All operations consume RUs. Check response headers:

```java
CosmosItemResponse<User> response = container.createItem(user);
System.out.println("RU charge: " + response.getRequestCharge());
```

## Best Practices

1. **Reuse CosmosClient** — Create once, reuse throughout application
2. **Use async client** for high-throughput scenarios
3. **Choose partition key carefully** — Affects performance and scalability
4. **Enable content response on write** for immediate access to created items
5. **Configure preferred regions** for geo-distributed applications
6. **Handle 429 errors** with retry policies (built-in by default)
7. **Use direct mode** for lowest latency in production

## Error Handling

```java
import com.azure.cosmos.CosmosException;

try {
    container.createItem(item);
} catch (CosmosException e) {
    System.err.println("Status: " + e.getStatusCode());
    System.err.println("Message: " + e.getMessage());
    System.err.println("Request charge: " + e.getRequestCharge());
    
    if (e.getStatusCode() == 409) {
        System.err.println("Item already exists");
    } else if (e.getStatusCode() == 429) {
        System.err.println("Rate limited, retry after: " + e.getRetryAfterDuration());
    }
}
```

## Reference Links

| Resource | URL |
|----------|-----|
| Maven Package | https://central.sonatype.com/artifact/com.azure/azure-cosmos |
| API Documentation | https://azuresdkdocs.z19.web.core.windows.net/java/azure-cosmos/latest/index.html |
| Product Docs | https://learn.microsoft.com/azure/cosmos-db/ |
| Samples | https://github.com/Azure-Samples/azure-cosmos-java-sql-api-samples |
| Performance Guide | https://learn.microsoft.com/azure/cosmos-db/performance-tips-java-sdk-v4-sql |
| Troubleshooting | https://learn.microsoft.com/azure/cosmos-db/troubleshoot-java-sdk-v4-sql |

## Langkah kerja

1. Tambah `com.azure:azure-cosmos` (disarankan lewat `azure-sdk-bom`).
2. Buat `CosmosAsyncClient` dengan `CosmosClientBuilder().endpoint(..).key(..).consistencyLevel(ConsistencyLevel.SESSION)`; pakai `DefaultAzureCredential` bila akun mematikan local auth / memakai RBAC.
3. `createDatabaseIfNotExists(name)` lalu `createContainerIfNotExists(name, "/partitionKey")`.
4. Item CRUD: `createItem`, `readItem(id, new PartitionKey(pk), Class)`, `replaceItem`, `deleteItem`; `block()` untuk kode sinkron.
5. Query: `queryItems(sql, new CosmosQueryRequestOptions(), Class.class)`; isi partition key di options bila diketahui.
6. Tangani `CosmosException` 429 dengan membaca `getStatusCode()` dan `getRetryAfterDuration()`.
7. Uji roundtrip tulis → baca → hapus dan catat `getRequestCharge()` untuk query berat.

## Contoh

```java
CosmosAsyncClient client = new CosmosClientBuilder()
    .endpoint(System.getenv("COSMOS_ENDPOINT"))
    .key(System.getenv("COSMOS_KEY"))
    .consistencyLevel(ConsistencyLevel.SESSION)
    .buildAsyncClient();
CosmosAsyncContainer users = client.createDatabaseIfNotExists("appdb").block()
    .createContainerIfNotExists("users", "/id").block();
users.createItem(new User("u1", "a@example.com")).block();
System.out.println(users.readItem("u1", new PartitionKey("u1"), User.class).block().getItem());
```

## Edge case

- Path partition key harus persis (`/id`); item tanpa nilai kunci itu gagal, dan kunci tidak bisa diubah setelah container dibuat.
- Query tanpa partition key = cross-partition fan-out; boleh tetapi mahal, atur opsi query sesuai kebutuhan.
- Default consistency SESSION; level lebih kuat menaikkan latency/biaya RU.
- 429 berarti throttling: backoff dari header, jangan retry ketat; naikkan RU atau perkecil batch.
- Akun dengan `disableLocalAuth=true` menolak key; pakai RBAC + `DefaultAzureCredential`.
- Emulator memakai `https://localhost:8081` + key emulator; jangan dicampur dengan endpoint produksi.

## Guardrail

- Jangan mencetak/log master key, connection string, atau dokumen berisi PII.
- Jangan hardcode endpoint/key; baca dari env atau Key Vault.
- Jangan mengubah throughput/partisi produksi tanpa konfirmasi biaya.

## Kriteria selesai

- Client terbangun; database dan container ada (create*IfNotExists mengembalikan resource).
- Roundtrip create/read/delete sukses dan status/RU tercatat.
- Tidak ada rahasia di output.

## Rujukan

- https://learn.microsoft.com/en-us/java/api/overview/azure/cosmos-readme?view=azure-java-stable
- https://raw.githubusercontent.com/microsoft/skills/main/.github/plugins/azure-sdk-java/skills/azure-cosmos-java/SKILL.md
- `microsoft/skills` — `.github/plugins/azure-sdk-java/skills/azure-cosmos-java/SKILL.md`
- Diambil 2026-12-21.
