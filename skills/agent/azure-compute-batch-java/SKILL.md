---
name: azure-compute-batch-java
description: 'Use when scheduling Azure Batch pools and jobs in Java.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-compute-batch-java

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-java/skills/azure-compute-batch-java/SKILL.md` (sumber asli).

# Azure Batch SDK for Java

Client library for running large-scale parallel and high-performance computing (HPC) batch jobs in Azure.

## Installation

```xml
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-compute-batch</artifactId>
    <version>1.0.0-beta.5</version>
</dependency>
```

## Prerequisites

- Azure Batch account
- Pool configured with compute nodes
- Azure subscription

## Environment Variables

```bash
AZURE_BATCH_ENDPOINT=https://<account>.<region>.batch.azure.com  # Required for all auth methods
AZURE_BATCH_ACCOUNT=<account-name>  # Only required for shared key auth
AZURE_BATCH_ACCESS_KEY=<account-key>  # Only required for shared key auth
AZURE_TOKEN_CREDENTIALS=prod  # Required only if DefaultAzureCredential is used in production
```

## Client Creation

### With Microsoft Entra ID (Recommended)

```java
import com.azure.compute.batch.BatchClient;
import com.azure.compute.batch.BatchClientBuilder;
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

BatchClient batchClient = new BatchClientBuilder()
    .credential(credential)
    .endpoint(System.getenv("AZURE_BATCH_ENDPOINT"))
    .buildClient();
```

### Async Client

```java
import com.azure.compute.batch.BatchAsyncClient;

BatchAsyncClient batchAsyncClient = new BatchClientBuilder()
    .credential(credential)
    .endpoint(System.getenv("AZURE_BATCH_ENDPOINT"))
    .buildAsyncClient();
```

### With Shared Key Credentials

```java
import com.azure.core.credential.AzureNamedKeyCredential;

String accountName = System.getenv("AZURE_BATCH_ACCOUNT");
String accountKey = System.getenv("AZURE_BATCH_ACCESS_KEY");
AzureNamedKeyCredential sharedKeyCreds = new AzureNamedKeyCredential(accountName, accountKey);

BatchClient batchClient = new BatchClientBuilder()
    .credential(sharedKeyCreds)
    .endpoint(System.getenv("AZURE_BATCH_ENDPOINT"))
    .buildClient();
```

## Key Concepts

| Concept | Description |
|---------|-------------|
| Pool | Collection of compute nodes that run tasks |
| Job | Logical grouping of tasks |
| Task | Unit of computation (command/script) |
| Node | VM that executes tasks |
| Job Schedule | Recurring job creation |

## Pool Operations

### Create Pool

```java
import com.azure.compute.batch.models.*;

batchClient.createPool(new BatchPoolCreateParameters("myPoolId", "STANDARD_DC2s_V2")
    .setVirtualMachineConfiguration(
        new VirtualMachineConfiguration(
            new BatchVmImageReference()
                .setPublisher("Canonical")
                .setOffer("UbuntuServer")
                .setSku("22_04-lts")
                .setVersion("latest"),
            "batch.node.ubuntu 22.04"))
    .setTargetDedicatedNodes(2)
    .setTargetLowPriorityNodes(0), null);
```

### Get Pool

```java
BatchPool pool = batchClient.getPool("myPoolId");
System.out.println("Pool state: " + pool.getState());
System.out.println("Current dedicated nodes: " + pool.getCurrentDedicatedNodes());
```

### List Pools

```java
import com.azure.core.http.rest.PagedIterable;

PagedIterable<BatchPool> pools = batchClient.listPools();
for (BatchPool pool : pools) {
    System.out.println("Pool: " + pool.getId() + ", State: " + pool.getState());
}
```

### Resize Pool

```java
import com.azure.core.util.polling.SyncPoller;

BatchPoolResizeParameters resizeParams = new BatchPoolResizeParameters()
    .setTargetDedicatedNodes(4)
    .setTargetLowPriorityNodes(2);

SyncPoller<BatchPool, BatchPool> poller = batchClient.beginResizePool("myPoolId", resizeParams);
poller.waitForCompletion();
BatchPool resizedPool = poller.getFinalResult();
```

### Enable

## When to Use

- Membuat/mengelola pool Azure Batch via `BatchClient` (createPool, getPool, listPools, resizePool).
- Menjalankan job/task HPC paralel dan mengatur VM size + `VirtualMachineConfiguration`.
- Auth Entra ID (`DefaultAzureCredential`) atau shared key (`AZURE_BATCH_ACCOUNT`/`AZURE_BATCH_ACCESS_KEY`).

- Bukan untuk: AKS/Container Apps job, Azure Functions, atau provisioning VM tunggal (pakai `az vm` / compute).

## Alur kerja

1. Tambahkan `com.azure:azure-compute-batch:1.0.0-beta.5`; set `AZURE_BATCH_ENDPOINT=https://<account>.<region>.batch.azure.com`.
2. Bangun `BatchClientBuilder`: `.endpoint(...)` + `.credential(new DefaultAzureCredentialBuilder().build())`, atau shared key untuk akun lama.
3. `createPool(new BatchPoolCreateParameters(poolId, vmSize).setVirtualMachineConfiguration(...))`; pilih image/sku yang didukung region.
4. `resizePool` mengembalikan `SyncPoller` — tunggu sampai selesai; `getPool`/`listPools` untuk status.
5. Submit job/task, pantau sampai selesai, lalu hapus pool bila tidak dipakai agar tidak menagih node terus-menerus.

## Perintah nyata

```bash
az batch account list -o table
az batch pool list --account-name <acct> --account-endpoint "$AZURE_BATCH_ENDPOINT" -o table
az batch node list --pool-id <pool> --account-name <acct> --account-endpoint "$AZURE_BATCH_ENDPOINT" -o table
mvn -q -DskipTests compile
```

## Jebakan

- `vmSize` harus tersedia di region dan kuota akun; kalau tidak, pool stuck di `resize` tanpa error jelas.
- `CloudServiceConfiguration` adalah legacy; pakai `VirtualMachineConfiguration` untuk pool modern.
- `resizePool` asinkron — tanpa menunggu `SyncPoller`, kode berikutnya melihat ukuran lama.
- Jangan hardcode access key; `AZURE_BATCH_ACCESS_KEY` hanya untuk shared key, dan butuh `AZURE_BATCH_ACCOUNT`.

## Verifikasi

- `getPool` menunjukkan state steady dan `targetDedicatedNodes` sesuai permintaan.
- `az batch pool list` 2x berturut-turut konsisten.
- `mvn -q -DskipTests compile` bersih sebelum menjalankan alur job.

## Sumber

Sumber asli: `microsoft/skills` — `.github/plugins/azure-sdk-java/skills/azure-compute-batch-java/SKILL.md`

- https://learn.microsoft.com/java/api/overview/azure/compute-batch-readme
- https://learn.microsoft.com/azure/batch/batch-technical-overview
- https://github.com/Azure/azure-sdk-for-java/tree/main/sdk/batch/azure-compute-batch
- https://github.com/microsoft/skills
