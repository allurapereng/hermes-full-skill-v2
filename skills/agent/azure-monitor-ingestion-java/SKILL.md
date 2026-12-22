---
name: azure-monitor-ingestion-java
description: 'Use when uploading custom logs to Azure Monitor via Java.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-monitor-ingestion-java

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-java/skills/azure-monitor-ingestion-java/SKILL.md` (sumber asli).

# Azure Monitor Ingestion SDK for Java

Client library for sending custom logs to Azure Monitor using the Logs Ingestion API via Data Collection Rules.

## Installation

```xml
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-monitor-ingestion</artifactId>
    <version>1.2.11</version>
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
        <artifactId>azure-monitor-ingestion</artifactId>
    </dependency>
</dependencies>
```

## Prerequisites

- Data Collection Endpoint (DCE)
- Data Collection Rule (DCR)
- Log Analytics workspace
- Target table (custom or built-in: CommonSecurityLog, SecurityEvents, Syslog, WindowsEvents)

## Environment Variables

```bash
DATA_COLLECTION_ENDPOINT=https://<dce-name>.<region>.ingest.monitor.azure.com  # Required for all auth methods
DATA_COLLECTION_RULE_ID=dcr-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx  # Required for log upload routing
STREAM_NAME=Custom-MyTable_CL  # Required for the target DCR stream
AZURE_TOKEN_CREDENTIALS=prod  # Required only if DefaultAzureCredential is used in production
```

## Client Creation

### Synchronous Client

```java
import com.azure.core.credential.TokenCredential;
import com.azure.identity.AzureIdentityEnvVars;
import com.azure.identity.DefaultAzureCredentialBuilder;
import com.azure.identity.ManagedIdentityCredentialBuilder;
import com.azure.monitor.ingestion.LogsIngestionClient;
import com.azure.monitor.ingestion.LogsIngestionClientBuilder;

// Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
TokenCredential credential = new DefaultAzureCredentialBuilder()
    .requireEnvVars(AzureIdentityEnvVars.AZURE_TOKEN_CREDENTIALS)
    .build();
// Or use a specific credential directly in production:
// See https://learn.microsoft.com/java/api/overview/azure/identity-readme?view=azure-java-stable#credential-classes
// TokenCredential credential = new ManagedIdentityCredentialBuilder().build();

LogsIngestionClient client = new LogsIngestionClientBuilder()
    .endpoint("<data-collection-endpoint>")
    .credential(credential)
    .buildClient();
```

### Asynchronous Client

```java
import com.azure.monitor.ingestion.LogsIngestionAsyncClient;

LogsIngestionAsyncClient asyncClient = new LogsIngestionClientBuilder()
    .endpoint("<data-collection-endpoint>")
    .credential(credential)
    .buildAsyncClient();
```

## Key Concepts

| Concept | Description |
|---------|-------------|
| Data Collection Endpoint (DCE) | Ingestion endpoint URL for your region |
| Data Collection Rule (DCR) | Defines data transformation and routing to tables |
| Stream Name | Target stream in the DCR (e.g., `Custom-MyTable_CL`) |
| Log Analytics Workspace | Destination for ingested logs |

## Core Operations

### Upload Custom Logs

```java
import java.util.List;
import java.util.ArrayList;

List<Object> logs = new ArrayList<>();
logs.add(new MyLogEntry("2024-01-15T10:30:00Z", "INFO", "Application started"));
logs.add(new MyLogEntry("2024-01-15T10:30:05Z", "DEBUG", "Processing request"));

client.upload("<data-collection-rule-id>", "<stream-name>", logs);
System.out.println("Logs uploaded successfully");
```

### Upload with Concurrency

For large log collections, enable concurrent uploads:

```java
import com.azure.monitor.ingestion.models.LogsUploadOptions;
import com.azure.core.util.Context;

List<Object> logs = getLargeLogs(); // Large collection

LogsUploadOptions options = new LogsUploadOptions()
    .setMaxConcurrency(3);

client.upload("<data-collection-rule-id>", "<stream-name>", logs, options, Context.NONE);
```

### Upload with Error Handling

Handle partial upload failures gracefully:

```java
LogsUploadOptions options = new LogsUploadOptions()
    .setLogsUploadErrorConsumer(uploadError -> {
        System.err.println("Upload error: " + uploadError.getResponseException().getMessage());
    });

client.upload(dcrId, streamName, logs, options, Context.NONE);
```

## When to Use

- Mengirim log kustom aplikasi ke Log Analytics lewat Data Collection Rule (DCR)
- Upload batch `LogsUploadOptions` dengan kontrol concurrency/error
- Menambahkan kolom kustom ke tabel `_CL` dari layanan Java
- **Bukan untuk:** query log (`azure-monitor-query-java`), pengumpulan agent/AMA dari VM, metrik kustom, atau klien Python/.NET.

## Alur kerja

1. Buat tabel kustom + DCR di Log Analytics; catat `immutableId` DCR dan nama stream (`Custom-<Tabel>_CL`).
2. `mvn` tambahkan `com.azure:azure-monitor-ingestion` + identity.
3. `LogsIngestionClientBuilder().endpoint(logsIngestionEndpoint).credential(...)`; endpoint dari `properties.logsIngestion.endpoint`.
4. Siapkan `List<Object>` berisi map/POJO yang field-nya **persis** cocok dengan schema DCR.
5. `options.setMaxConcurrency(n)`, opsional error consumer untuk kegagalan parsial.
6. `client.upload(dcrId, streamName, logs, options, Context.NONE)`.
7. Query tabel kustom untuk verifikasi.

## Perintah nyata

```bash
mvn -q dependency:tree -Dincludes=com.azure:azure-monitor-ingestion
az monitor data-collection rule show --name "$DCR" -g "$RG" \
  --query "properties.{endpoint:logsIngestion.endpoint,streams:logAnalyticsDestinationTable}" -o json
az monitor data-collection rule show --name "$DCR" -g "$RG" --query id -o tsv
az monitor log-analytics query -w "$WS_ID" \
  --analytics-query "MyTable_CL | where TimeGenerated > ago(15m) | take 5" -o table
mvn -q compile
```

## Jebakan

- `dcrId` adalah resource ID DCR (immutable id), bukan nama rule.
- Endpoint ingestion per-region (`https://<region>-1.ingest.monitor.azure.com`); salah region = 403/404.
- Nama stream harus `Custom-<Table>_CL` dan sudah didefinisikan di DCR.
- Bentuk objek harus cocok schema DCR; field ekstra di-drop atau ditolak, tipe salah bisa dibuang diam-diam.
- Upload punya batas ukuran/timeout; batch kecilkan dan beri retry. Kegagalan sebagian datang lewat `LogsUploadErrorConsumer`.
- Identity butuh role `Monitoring Metrics Publisher` pada DCR (atau scope yang tepat) — 403 bukan bug SDK.
- Field waktu `TimeGenerated` harus ISO-8601 UTC; kalau dikirim sebagai epoch, baris bisa ditolak.

## Verifikasi

- Upload 1 baris → query tabel harus mengembalikan baris dengan kolom yang sama.
- Jalankan upload 2× dengan batch identik; jumlah baris bertambah sesuai (atau catat duplikasi by design).
- Uji field salah → pastikan error consumer terpanggil, bukan sukses palsu.

## Sumber

- https://learn.microsoft.com/java/api/overview/azure/monitor-ingestion-readme
- https://learn.microsoft.com/azure/azure-monitor/logs/logs-ingestion-api-overview
- https://github.com/Azure/azure-sdk-for-java/tree/main/sdk/monitor/azure-monitor-ingestion
