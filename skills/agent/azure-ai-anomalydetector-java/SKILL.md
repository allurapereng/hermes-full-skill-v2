---
name: azure-ai-anomalydetector-java
description: 'Use when detecting anomalies with Java SDK.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-ai-anomalydetector-java

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-java/skills/azure-ai-anomalydetector-java/SKILL.md` (sumber asli).

# Azure AI Anomaly Detector SDK for Java

Build anomaly detection applications using the Azure AI Anomaly Detector SDK for Java.

## When to Use

- Mendeteksi anomali pada satu metrik deret waktu (univariate batch, streaming/last point, change point) dari Java.
- Mendeteksi anomali pada banyak sinyal berkorelasi (multivariate) dengan model train → inference → hasil.
- Bukan untuk: forecasting/analitik deret waktu umum, atau mendeteksi anomali log/teks (pakai KQL/ML lain).

## Alur Kerja

1. Siapkan resource `AnomalyDetector` dan ambil endpoint + key (atau pakai `DefaultAzureCredential`).
2. Susun `List<TimeSeriesPoint>` terurut waktu, granularity sesuai interval (minimal 12 titik untuk univariate).
3. Pilih pola: batch (`detectUnivariateEntireSeries`), streaming (`detectUnivariateLastPoint`), change point, atau multivariate.
4. Kirim, periksa `isAnomaly`/`isChangePoint` bersama nilai & margin; simpan index/waktu.
5. Verifikasi dengan data yang jelas normal dan satu outlier buatan; hasil harus konsisten 2×.

## Perintah Nyata

```bash
# dependency (versi beta saat ini)
mvn dependency:get -Dartifact=com.azure:azure-ai-anomalydetector:3.0.0-beta.6

# resource + kredensial
az cognitiveservices account create -n "$AD_NAME" -g "$RG" \
  --kind AnomalyDetector --sku S0 --location "$LOCATION" --yes
az cognitiveservices account keys list -n "$AD_NAME" -g "$RG" -o table
az cognitiveservices account show -n "$AD_NAME" -g "$RG" --query properties.endpoint -o tsv
```

```bash
export AZURE_ANOMALY_DETECTOR_ENDPOINT="https://$AD_NAME.cognitiveservices.azure.com/"
export AZURE_ANOMALY_DETECTOR_API_KEY="<key>"
```

## Installation

```xml
<dependency>
  <groupId>com.azure</groupId>
  <artifactId>azure-ai-anomalydetector</artifactId>
  <version>3.0.0-beta.6</version>
</dependency>
```

## Client Creation

### Sync and Async Clients

```java
import com.azure.ai.anomalydetector.AnomalyDetectorClientBuilder;
import com.azure.ai.anomalydetector.MultivariateClient;
import com.azure.ai.anomalydetector.UnivariateClient;
import com.azure.core.credential.AzureKeyCredential;

String endpoint = System.getenv("AZURE_ANOMALY_DETECTOR_ENDPOINT");
String key = System.getenv("AZURE_ANOMALY_DETECTOR_API_KEY");

// Multivariate client for multiple correlated signals
MultivariateClient multivariateClient = new AnomalyDetectorClientBuilder()
    .credential(new AzureKeyCredential(key))
    .endpoint(endpoint)
    .buildMultivariateClient();

// Univariate client for single variable analysis
UnivariateClient univariateClient = new AnomalyDetectorClientBuilder()
    .credential(new AzureKeyCredential(key))
    .endpoint(endpoint)
    .buildUnivariateClient();
```

### With DefaultAzureCredential

```java
import com.azure.core.credential.TokenCredential;
import com.azure.identity.AzureIdentityEnvVars;
import com.azure.identity.DefaultAzureCredentialBuilder;
import com.azure.identity.ManagedIdentityCredentialBuilder;

TokenCredential credential = new DefaultAzureCredentialBuilder()
    .requireEnvVars(AzureIdentityEnvVars.AZURE_TOKEN_CREDENTIALS)
    .build();
// Or use a specific credential directly in production:
// See https://learn.microsoft.com/java/api/overview/azure/identity-readme?view=azure-java-stable#credential-classes
// TokenCredential credential = new ManagedIdentityCredentialBuilder().build();

MultivariateClient client = new AnomalyDetectorClientBuilder()
    .credential(credential)
    .endpoint(endpoint)
    .buildMultivariateClient();
```

## Key Concepts

### Univariate Anomaly Detection
- **Batch Detection**: Analyze entire time series at once
- **Streaming Detection**: Real-time detection on latest data point
- **Change Point Detection**: Detect trend changes in time series

### Multivariate Anomaly Detection
- Detect anomalies across 300+ correlated signals
- Uses Graph Attention Network for inter-correlations
- Three-step process: Train → Inference → Results

## Core Patterns

### Univariate Batch Detection

```java
import com.azure.ai.anomalydetector.models.*;
import java.time.OffsetDateTime;
import java.util.List;

List<TimeSeriesPoint> series = List.of(
    new TimeSeriesPoint(OffsetDateTime.parse("2023-01-01T00:00:00Z"), 1.0),
    new TimeSeriesPoint(OffsetDateTime.parse("2023-01-02T00:00:00Z"), 2.5),
    // ... more data points (minimum 12 points required)
);

UnivariateDetectionOptions options = new UnivariateDetectionOptions(series)
    .setGranularity(TimeGranularity.DAILY)
    .setSensitivity(95);

UnivariateEntireDetectionResult result = univariateClient.detectUnivariateEntireSeries(options);

// Check for anomalies
for (int i = 0; i < result.getIsAnomaly().size(); i++) {
    if (result.getIsAnomaly().get(i)) {
        System.out.printf("Anomaly detected at index %d with value %.2f%n",
            i, series.get(i).getValue());
    }
}
```

### Univariate Last Point Detection (Streaming)

```java
UnivariateLastDetectionResult lastResult = univariateClient.detectUnivariateLastPoint(options);

if (lastResult.isAnomaly()) {
    System.out.println("Latest point is an anomaly!");
    System.out.printf("Expected: %.2f, Upper: %.2f%n",
        lastResult.getExpectedValue(), lastResult.getUpperMargin());
    System.out.printf("Lower: %.2f%n", lastResult.getLowerMargin());
}
```

### Change Point Detection

```java
UnivariateChangePointDetectionOptions changeOptions =
    new UnivariateChangePointDetectionOptions(series, TimeGranularity.DAILY);

UnivariateChangePointDetectionResult changeResult =
    univariateClient.detectUnivariateChangePoint(changeOptions);

for (int i = 0; i < changeResult.getIsChangePoint().size(); i++) {
    if (changeResult.getIsChangePoint().get(i)) {
        System.out.printf("Change point at index %d with confidence %.2f%n",
            i, changeResult.getConfidenceScores().get(i));
    }
}
```

### Multivariate (train → infer → results)

```java
// 1) Train: kirim data historis multi-kolom (timestamp + values[]) lewat form/JSON sesuai kontrak beta.
//    Simpan modelId; cek status sampai READY (bukan langsung infer).
// 2) Inference: kirim batch data baru dengan modelId, tunggu hasil async.
// 3) Results: baca isAnomaly + severity per timestamp.
// Signature method berubah antar beta — pakai contoh resmi MultivariateSample.java
// di https://github.com/Azure/azure-sdk-for-java/tree/main/sdk/anomalydetector
```

## Verifikasi

```bash
mvn -q compile
mvn -q exec:java -Dexec.mainClass=com.example.DetectAnomalies
```

- Jalankan 2×; index anomali & nilai `expectedValue` harus sama untuk input sama.
- Uji deret normal murni: `isAnomaly` harus false (bukan semua true karena sensitivity).
- Uji satu outlier buatan di index 20: hanya sekitar index itu yang ditandai.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Jebakan

- Univariate batch mensyaratkan **minimal 12 titik** dan timestamp terurut; duplikat/interval tidak seragam → error validasi.
- `setSensitivity(95)` bukan persentase akurasi; rentang 0–99, makin tinggi makin agresif menandai anomali.
- `Granularity` harus cocok dengan jarak antar titik (`DAILY`, `HOURLY`, `MINUTELY`, dll.); salah granularitas = silent mismatch.
- Array hasil sejajar dengan input; selalu simpan timestamp asli, jangan hanya index.
- Multivariate: model harus `READY` sebelum inference; data inferensi harus punya variabel & urutan kolom sama dengan training.
- Library masih **beta** (`3.0.0-beta.6`): signature bisa berubah; pin versi di `pom.xml` dan cek sample upstream.
- `DefaultAzureCredential` butuh role Cognitive Services User; API key lebih simpel untuk lokal, simpan di env.
- Jangan log key/endpoint mentah ke output publik.

## Sumber

- https://learn.microsoft.com/java/api/overview/azure/ai-anomalydetector-readme
- https://learn.microsoft.com/azure/ai-services/anomaly-detector/
- https://learn.microsoft.com/azure/ai-services/anomaly-detector/concepts/anomaly-detection-best-practices
- https://central.sonatype.com/artifact/com.azure/azure-ai-anomalydetector
