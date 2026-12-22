---
name: azure-ai-agents-persistent-java
description: 'Use when building persistent Azure AI agents in Java.'
vendor: impor-microsoft
version: 2.0.0
author: hermes
license: MIT
tags: [azure, ai-agents, java, persistent, threads, sdk]
triggers:
  - "bikin agent AI persisten Azure lewat SDK Java (threads, messages, runs)"
  - "tambah dependency azure-ai-agents-persistent dan autentikasi DefaultAzureCredential"
  - "poll ThreadRun sampai selesai lalu ambil pesan terakhir"
  - "debug error HTTP dari PersistentAgentsClient"
metadata:
  hermes:
    category: agent
---

# azure-ai-agents-persistent-java

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-java/skills/azure-ai-agents-persistent-java/SKILL.md` (sumber asli).

# Azure AI Agents Persistent SDK for Java

Low-level SDK for creating and managing persistent AI agents with threads, messages, runs, and tools.

## When to Use

- Membuat agent AI yang bisa dipakai lintas sesi di Azure AI Foundry dengan Java (`PersistentAgentsClient`).
- Butuh siklus penuh: buat agent → buat thread → kirim pesan → jalankan → ambil jawaban → bersihkan.
- Mengautentikasi `DefaultAzureCredential` / managed identity di production.
- Bukan untuk: agent tanpa state yang cukup satu panggilan chat (`azure-ai-openai-dotnet`/SDK chat biasa), workflow durable (`azure-resource-manager-durabletask-dotnet`), atau SDK Python/.NET (`azure-ai-projects-py`, `azure-ai-agents-persistent-dotnet`).

## Installation

```xml
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-ai-agents-persistent</artifactId>
    <version>1.0.0-beta.1</version>
</dependency>
```

## Environment Variables

```bash
PROJECT_ENDPOINT=https://<resource>.services.ai.azure.com/api/projects/<project> # Required for project configuration
MODEL_DEPLOYMENT_NAME=gpt-4o-mini # Required for agent model selection
AZURE_TOKEN_CREDENTIALS=prod  # Required only if DefaultAzureCredential is used in production
```

## Authentication

```java
import com.azure.ai.agents.persistent.PersistentAgentsClient;
import com.azure.ai.agents.persistent.PersistentAgentsClientBuilder;
import com.azure.core.credential.TokenCredential;
import com.azure.identity.AzureIdentityEnvVars;
import com.azure.identity.DefaultAzureCredentialBuilder;
import com.azure.identity.ManagedIdentityCredentialBuilder;

String endpoint = System.getenv("PROJECT_ENDPOINT");
TokenCredential credential = new DefaultAzureCredentialBuilder()
    .requireEnvVars(AzureIdentityEnvVars.AZURE_TOKEN_CREDENTIALS)
    .build();
// Or use a specific credential directly in production:
// See https://learn.microsoft.com/java/api/overview/azure/identity-readme?view=azure-java-stable#credential-classes
// TokenCredential credential = new ManagedIdentityCredentialBuilder().build();

PersistentAgentsClient client = new PersistentAgentsClientBuilder()
    .endpoint(endpoint)
    .credential(credential)
    .buildClient();
```

## Key Concepts

The Azure AI Agents Persistent SDK provides a low-level API for managing persistent agents that can be reused across sessions.

### Client Hierarchy

| Client | Purpose |
|--------|---------|
| `PersistentAgentsClient` | Sync client for agent operations |
| `PersistentAgentsAsyncClient` | Async client for agent operations |

## Core Workflow

### 1. Create Agent

```java
// Create agent with tools
PersistentAgent agent = client.createAgent(
    modelDeploymentName,
    "Math Tutor",
    "You are a personal math tutor."
);
```

### 2. Create Thread

```java
PersistentAgentThread thread = client.createThread();
```

### 3. Add Message

```java
client.createMessage(
    thread.getId(),
    MessageRole.USER,
    "I need help with equations."
);
```

### 4. Run Agent

```java
ThreadRun run = client.createRun(thread.getId(), agent.getId());

// Poll for completion
while (run.getStatus() == RunStatus.QUEUED || run.getStatus() == RunStatus.IN_PROGRESS) {
    Thread.sleep(500);
    run = client.getRun(thread.getId(), run.getId());
}
```

### 5. Get Response

```java
PagedIterable<PersistentThreadMessage> messages = client.listMessages(thread.getId());
for (PersistentThreadMessage message : messages) {
    System.out.println(message.getRole() + ": " + message.getContent());
}
```

### 6. Cleanup

```java
client.deleteThread(thread.getId());
client.deleteAgent(agent.getId());
```

## Alur kerja

1. **Cek environment**: `PROJECT_ENDPOINT`, `MODEL_DEPLOYMENT_NAME`, dan (production) `AZURE_TOKEN_CREDENTIALS` terisi.
2. **Pasang dependency** `azure-ai-agents-persistent:1.0.0-beta.1` dan `azure-identity`.
3. **Bangun client** dengan endpoint + `DefaultAzureCredential` (atau `ManagedIdentityCredential`).
4. **createAgent** → simpan `agent.getId()` (boleh dipakai ulang lintas thread).
5. **createThread** → **createMessage** (peran `USER`).
6. **createRun** → poll `getRun` tiap 500 ms sampai status bukan `QUEUED`/`IN_PROGRESS`.
7. **Tangani status terminal**: `COMPLETED` → `listMessages`; `REQUIRES_ACTION` → jawab tool output; `FAILED`/`CANCELLED` → log `getLastError()`.
8. **Bersihkan** thread dan agent bila sudah selesai; untuk throughput tinggi pakai `PersistentAgentsAsyncClient`.

## Best Practices

1. **Use DefaultAzureCredential** for production authentication
2. **Poll with appropriate delays** — 500ms recommended between status checks
3. **Clean up resources** — Delete threads and agents when done
4. **Handle all run statuses** — Check for RequiresAction, Failed, Cancelled
5. **Use async client** for better throughput in high-concurrency scenarios

## Perintah nyata

```sh
# Cek konfigurasi wajib sebelum menjalankan program
env | grep -E '^(PROJECT_ENDPOINT|MODEL_DEPLOYMENT_NAME|AZURE_TOKEN_CREDENTIALS)='

# Login untuk DefaultAzureCredential saat dev
az login --use-device-code
az account get-access-token --scope https://ai.azure.com/.default --query expiresOn -o tsv

# Kompilasi + pastikan versi SDK yang benar-benar terpasang
mvn -q -DskipTests compile
mvn -q dependency:tree -Dincludes=com.azure:azure-ai-agents-persistent,com.azure:azure-identity
```

## Jebakan

- SDK masih **beta** (`1.0.0-beta.1`); API bisa berubah antar rilis — kunci versi di pom, jangan pakai rentang.
- `createRun` yang langsung dikembalikan bisa sudah `COMPLETED`; jangan asumsikan perlu poll sekali pun.
- Polling tanpa `Thread.sleep` membakar kuota; 500 ms sudah cukup.
- Run `FAILED`/`CANCELLED` tidak melempar exception — periksa `run.getStatus()` dan `getLastError()`.
- Thread dan agent tidak dihapus otomatis → biaya/kuota menumpuk; hapus di `finally` atau shutdown hook.
- `DefaultAzureCredential` di production bisa mencoba banyak sumber lambat; set `AZURE_TOKEN_CREDENTIALS` atau pakai managed identity langsung.
- `PROJECT_ENDPOINT` harus berakhiran `/api/projects/<project>`, bukan endpoint resource biasa.

## Error Handling

```java
import com.azure.core.exception.HttpResponseException;

try {
    PersistentAgent agent = client.createAgent(modelName, name, instructions);
} catch (HttpResponseException e) {
    System.err.println("Error: " + e.getResponse().getStatusCode() + " - " + e.getMessage());
}
```

## Reference Links

| Resource | URL |
|----------|-----|
| Maven Package | https://central.sonatype.com/artifact/com.azure/azure-ai-agents-persistent |
| GitHub Source | https://github.com/Azure/azure-sdk-for-java/tree/main/sdk/ai/azure-ai-agents-persistent |

## Verifikasi

- `mvn -q -DskipTests compile` exit 0 dan `dependency:tree` menunjukkan versi SDK yang diharapkan.
- Satu run: status akhir `COMPLETED` dan `listMessages` memuat peran yang diminta (mis. `user` lalu `assistant`).
- Satu kasus salah: endpoint/`MODEL_DEPLOYMENT_NAME` keliru → `HttpResponseException` dengan status 4xx tercetak, bukan crash tanpa pesan.
- Jalankan 2× perintah kunci; hasil harus stabil.

## Rujukan
- Sumber: `microsoft/skills` — `.github/plugins/azure-sdk-java/skills/azure-ai-agents-persistent-java/SKILL.md`

## Sumber

- https://learn.microsoft.com/en-us/azure/ai-foundry/
- https://learn.microsoft.com/java/api/overview/azure/ai-agents-persistent-readme?view=azure-java-stable
- https://central.sonatype.com/artifact/com.azure/azure-ai-agents-persistent
- https://github.com/Azure/azure-sdk-for-java/tree/main/sdk/ai/azure-ai-agents-persistent
