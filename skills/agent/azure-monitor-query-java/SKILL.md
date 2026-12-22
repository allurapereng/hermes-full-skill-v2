---
name: azure-monitor-query-java
description: 'Use when querying Azure Monitor logs or metrics from Java.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-monitor-query-java

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-java/skills/azure-monitor-query-java/SKILL.md` (sumber asli).

# Azure Monitor Query SDK for Java

> **DEPRECATION NOTICE**: This package is deprecated in favor of:
> - `azure-monitor-query-logs` — For Log Analytics queries
> - `azure-monitor-query-metrics` — For metrics queries
>
> See migration guides: [Logs Migration](https://github.com/Azure/azure-sdk-for-java/blob/main/sdk/monitor/azure-monitor-query-logs/migration-guide.md) | [Metrics Migration](https://github.com/Azure/azure-sdk-for-java/blob/main/sdk/monitor/azure-monitor-query-metrics/migration-guide.md)

Client library for querying Azure Monitor Logs and Metrics.

## Installation

```xml
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-monitor-query</artifactId>
    <version>1.5.9</version>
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
        <artifactId>azure-monitor-query</artifactId>
    </dependency>
</dependencies>
```

## Prerequisites

- Log Analytics workspace (for logs queries)
- Azure resource (for metrics queries)
- TokenCredential with appropriate permissions

## Environment Variables

```bash
LOG_ANALYTICS_WORKSPACE_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx  # Required for Log Analytics workspace queries
AZURE_RESOURCE_ID=/subscriptions/{sub}/resourceGroups/{rg}/providers/{provider}/{resource}  # Required for metrics queries against a resource
AZURE_TOKEN_CREDENTIALS=prod  # Required only if DefaultAzureCredential is used in production
```

## Client Creation

### LogsQueryClient (Sync)

```java
import com.azure.core.credential.TokenCredential;
import com.azure.identity.AzureIdentityEnvVars;
import com.azure.identity.DefaultAzureCredentialBuilder;
import com.azure.identity.ManagedIdentityCredentialBuilder;
import com.azure.monitor.query.LogsQueryClient;
import com.azure.monitor.query.LogsQueryClientBuilder;

// Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
TokenCredential credential = new DefaultAzureCredentialBuilder()
    .requireEnvVars(AzureIdentityEnvVars.AZURE_TOKEN_CREDENTIALS)
    .build();
// Or use a specific credential directly in production:
// See https://learn.microsoft.com/java/api/overview/azure/identity-readme?view=azure-java-stable#credential-classes
// TokenCredential credential = new ManagedIdentityCredentialBuilder().build();

LogsQueryClient logsClient = new LogsQueryClientBuilder()
    .credential(credential)
    .buildClient();
```

### LogsQueryAsyncClient

```java
import com.azure.monitor.query.LogsQueryAsyncClient;

LogsQueryAsyncClient logsAsyncClient = new LogsQueryClientBuilder()
    .credential(credential)
    .buildAsyncClient();
```

### MetricsQueryClient (Sync)

```java
import com.azure.monitor.query.MetricsQueryClient;
import com.azure.monitor.query.MetricsQueryClientBuilder;

MetricsQueryClient metricsClient = new MetricsQueryClientBuilder()
    .credential(credential)
    .buildClient();
```

### MetricsQueryAsyncClient

```java
import com.azure.monitor.query.MetricsQueryAsyncClient;

MetricsQueryAsyncClient metricsAsyncClient = new MetricsQueryClientBuilder()
    .credential(credential)
    .buildAsyncClient();
```

### Sovereign Cloud Configuration

```java
// Azure China Cloud - Logs
LogsQueryClient logsClient = new LogsQueryClientBuilder()
    .credential(credential)
    .endpoint("https://api.loganalytics.azure.cn/v1")
    .buildClient();

// Azure China Cloud - Metrics
MetricsQueryClient metricsClient = new MetricsQueryClientBuilder()
    .credential(credential)
    .endpoint("https://management.chinacloudapi.cn")
    .buildClient();
```

## Key Concepts

| Concept | Description |
|---------|-------------|
| Logs | Log and performance data from Azure resources via Kusto Query Language |
| Metrics | Numeric time-series data collected at regular intervals |
| Workspace ID | Log Analytics workspace identifier |
| Resource ID | Azure resource URI for metrics queries |

## Query Logs (KQL)

```java
import com.azure.monitor.query.models.LogsQueryResult;
import com.azure.monitor.query.models.LogsQueryResultTable;
import com.azure.monitor.query.models.LogsTableRow;
import com.azure.monitor.query.models.QueryTimeInterval;
import java.time.Duration;

String workspaceId = System.getenv("LOG_ANALYTICS_WORKSPACE_ID");
LogsQueryResult res = logsClient.queryWorkspace(
    workspaceId,
    "Heartbeat | summarize count() by bin(TimeGenerated, 1h)",
    new QueryTimeInterval(Duration.ofHours(24)));

for (LogsQueryResultTable table : res.getTables()) {
    for (LogsTableRow row : table.getRows()) {
        System.out.println(row.getColumnValue("TimeGenerated") + " -> " + row.getColumnValue("count_"));
    }
}
```

## Query Metrics

```java
import com.azure.monitor.query.models.MetricsQueryResult;
import com.azure.monitor.query.models.MetricsQueryOptions;
import java.util.List;

MetricsQueryResult metrics = metricsClient.queryResource(
    System.getenv("AZURE_RESOURCE_ID"),
    List.of("Percentage CPU"),
    new MetricsQueryOptions().setGranularity(Duration.ofMinutes(5)));

metrics.getMetrics().forEach(m ->
    m.getTimeSeries().forEach(ts ->
        ts.getValues().forEach(v -> System.out.println(v.getTimeStamp() + " " + v.getAverage()))));
```

## When to Use

- Query Log Analytics workspaces (KQL) from a Java service or CLI
- Read Azure Monitor metrics for a resource ID (CPU, memory, throttling)
- Migrate code off the deprecated `azure-monitor-query` artifact to the logs/metrics split packages
- **Bukan untuk:** mengirim custom log ke Log Analytics (pakai `azure-monitor-ingestion-java`), membuat alert rule/dashboard (ARM/CLI), atau klien .NET/Python — pakai SDK bahasa lain.

## Alur kerja

1. Pastikan environment: `LOG_ANALYTICS_WORKSPACE_ID` adalah **customerId (GUID)** workspace, bukan resource ID ARM.
2. Di produksi pakai `ManagedIdentityCredential`; `DefaultAzureCredential` hanya untuk lokal (set `AZURE_TOKEN_CREDENTIALS`).
3. Jalankan KQL yang sama lewat `az monitor log-analytics query` dulu supaya yakin query valid dan biayanya wajar.
4. Pindahkan query ke `queryWorkspace(...)` dan baca `getTables()`; periksa baris per tabel, jangan asumsikan satu tabel.
5. Untuk metrik, isi `AZURE_RESOURCE_ID` lengkap (`/subscriptions/.../providers/...`) dan nama metrik persis seperti di portal.

## Perintah nyata

```bash
mvn -q dependency:tree -Dincludes=com.azure:azure-monitor-query
az login
az account set --subscription "$AZURE_SUBSCRIPTION_ID"
WS=$(az monitor log-analytics workspace show -g "$RG" -n "$WS_NAME" --query customerId -o tsv)
az monitor log-analytics query -w "$WS" \
  --analytics-query "Heartbeat | summarize c=count() by bin(TimeGenerated, 1h)" -o table
az monitor metrics list --resource "$AZURE_RESOURCE_ID" --metric "Percentage CPU" --interval PT5M -o table
mvn -q compile
```

## Jebakan

- Paket `azure-monitor-query` sudah **deprecated**; artefak pengganti adalah `azure-monitor-query-logs` dan `azure-monitor-query-metrics`. Jangan campur API lama dan baru dalam satu modul.
- Workspace ID untuk KQL = `customerId` (GUID). Mengirim ARM resource ID membuat query gagal 400.
- KQL case-sensitive untuk nama tabel/kolom; `Heartbeat` bukan `heartbeat`.
- `queryWorkspace` membatasi rentang waktu dan jumlah baris; query besar kena 429/throttle — perkecil `QueryTimeInterval`, tambahkan `| take`.
- Hasil bisa **parsial**: periksa status/error per tabel (`table.getError()`), jangan hanya menghitung baris.
- Token tanpa role `Log Analytics Reader` di workspace akan 403 walaupun `az login` sukses.

## Verifikasi

- Jalankan query yang sama 2× lewat `az` dan via Java; jumlah baris/agregat harus sama.
- Uji satu resource ID salah → harus error jelas, bukan hasil kosong yang disangka "tidak ada data".
- Cek `mvn -q compile` exit 0 sebelum klaim selesai.

## Sumber

- https://learn.microsoft.com/java/api/overview/azure/monitor-query-readme
- https://learn.microsoft.com/azure/azure-monitor/logs/get-started-queries
- https://github.com/Azure/azure-sdk-for-java/tree/main/sdk/monitor/azure-monitor-query
- https://learn.microsoft.com/azure/azure-monitor/overview
