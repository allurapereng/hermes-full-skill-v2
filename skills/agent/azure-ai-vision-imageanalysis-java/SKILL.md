---
name: azure-ai-vision-imageanalysis-java
description: 'Use when Java calls Azure AI Vision image analysis.'
vendor: impor-microsoft
version: 1.1.0
author: hermes
license: MIT
tags: [azure, vision, imageanalysis, java, ocr, caption]
triggers: [azure ai vision java, image analysis java, ocr gambar java, caption gambar azure]
dependencies: [azure-identity]
metadata:
  hermes:
    category: agent
    tags: [azure, vision, imageanalysis, java, ocr, caption]
    related_skills: [azure-ai-vision-imageanalysis-py, azure-ai-contentunderstanding-py]
---

# azure-ai-vision-imageanalysis-java

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-java/skills/azure-ai-vision-imageanalysis-java/SKILL.md` (sumber asli).

# Azure AI Vision Image Analysis SDK for Java

Build image analysis applications using the Azure AI Vision Image Analysis SDK for Java.

## Installation

```xml
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-ai-vision-imageanalysis</artifactId>
    <version>1.1.0-beta.1</version>
</dependency>
```

## Client Creation

### With API Key

```java
import com.azure.ai.vision.imageanalysis.ImageAnalysisClient;
import com.azure.ai.vision.imageanalysis.ImageAnalysisClientBuilder;
import com.azure.core.credential.KeyCredential;

String endpoint = System.getenv("VISION_ENDPOINT");
String key = System.getenv("VISION_KEY");

ImageAnalysisClient client = new ImageAnalysisClientBuilder()
    .endpoint(endpoint)
    .credential(new KeyCredential(key))
    .buildClient();
```

### Async Client

```java
import com.azure.ai.vision.imageanalysis.ImageAnalysisAsyncClient;

ImageAnalysisAsyncClient asyncClient = new ImageAnalysisClientBuilder()
    .endpoint(endpoint)
    .credential(new KeyCredential(key))
    .buildAsyncClient();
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

ImageAnalysisClient client = new ImageAnalysisClientBuilder()
    .endpoint(endpoint)
    .credential(credential)
    .buildClient();
```

## Visual Features

| Feature | Description |
|---------|-------------|
| `CAPTION` | Generate human-readable image description |
| `DENSE_CAPTIONS` | Captions for up to 10 regions |
| `READ` | OCR - Extract text from images |
| `TAGS` | Content tags for objects, scenes, actions |
| `OBJECTS` | Detect objects with bounding boxes |
| `SMART_CROPS` | Smart thumbnail regions |
| `PEOPLE` | Detect people with locations |

## Core Patterns

### Generate Caption

```java
import com.azure.ai.vision.imageanalysis.models.*;
import com.azure.core.util.BinaryData;
import java.io.File;
import java.util.Arrays;

// From file
BinaryData imageData = BinaryData.fromFile(new File("image.jpg").toPath());

ImageAnalysisResult result = client.analyze(
    imageData,
    Arrays.asList(VisualFeatures.CAPTION),
    new ImageAnalysisOptions().setGenderNeutralCaption(true));

System.out.printf("Caption: \"%s\" (confidence: %.4f)%n",
    result.getCaption().getText(),
    result.getCaption().getConfidence());
```

### Generate Caption from URL

```java
ImageAnalysisResult result = client.analyzeFromUrl(
    "https://example.com/image.jpg",
    Arrays.asList(VisualFeatures.CAPTION),
    new ImageAnalysisOptions().setGenderNeutralCaption(true));

System.out.printf("Caption: \"%s\"%n", result.getCaption().getText());
```

### Extract Text (OCR)

```java
ImageAnalysisResult result = client.analyze(
    BinaryData.fromFile(new File("document.jpg").toPath()),
    Arrays.asList(VisualFeatures.READ),
    null);

for (DetectedTextBlock block : result.getRead().getBlocks()) {
    for (DetectedTextLine line : block.getLines()) {
        System.out.printf("Line: '%s'%n", line.getText());
        System.out.printf("  Bounding polygon: %s%n", line.getBoundingPolygon());
        
        for (DetectedTextWord word : line.getWords()) {
            System.out.printf("  Word: '%s' (confidence: %.4f)%n",
                word.getText(),
                word.getConfidence());
        }
    }
}
```

### Detect Objects

```java
ImageAnalysisResult result = client.analyzeFromUrl(
    imageUrl,
    Arrays.asList(VisualFeatures.OBJECTS),
    null);

for (DetectedObject obj : result.getObjects()) {
    System.out.printf("Object: %s (confidence: %.4f)%n",
        obj.getTags().get(0).getName(),
        obj.getTags().get(0).getConfidence());
    
    ImageBoundingBox box = obj.getBoundingBox();
    System.out.printf("  Location: x=%d, y=%d, w=%d, h=%d%n",
```

## When to Use
- Menulis atau memperbaiki kode Java yang memanggil `ImageAnalysisClient` (caption, OCR, tag, objek, people, smart crops).
- Butuh contoh auth `KeyCredential` vs `DefaultAzureCredential` dengan `requireEnvVars(AZURE_TOKEN_CREDENTIALS)`.
- Mengerjakan dependency `com.azure:azure-ai-vision-imageanalysis` (1.1.0-beta.1).

Bukan untuk: pemrosesan gambar lokal tanpa Azure (ImageMagick/OpenCV), Azure AI Document Intelligence untuk form/tabel, atau Vision Face API yang sudah dipensiunkan.

## Alur kerja
1. Tambah dependency; set `VISION_ENDPOINT` + `VISION_KEY` (API key) atau `az login` lalu `DefaultAzureCredential`.
2. Pilih fitur yang dipakai dan kirim di list `VisualFeatures`; getter hanya terisi untuk fitur yang diminta.
3. `client.analyze(BinaryData.fromFile(...))` atau `analyzeFromUrl(url)`.
4. Baca `getCaption()`, `getRead().getBlocks()`, `getObjects()`, `getTags()`, `getPeople()`; null-check.
5. Batasi ukuran input dan tangani `HttpResponseException` (400/429).

## Perintah nyata
```bash
mvn -q -DskipTests package
mvn -q compile exec:java -Dexec.mainClass=com.example.VisionDemo
echo "$VISION_ENDPOINT"; test -n "$VISION_KEY" && echo key-set
```
```java
ImageAnalysisResult result = client.analyze(
    BinaryData.fromFile(Path.of("image.jpg")),
    Arrays.asList(VisualFeatures.CAPTION, VisualFeatures.READ, VisualFeatures.OBJECTS),
    new ImageAnalysisOptions().setGenderNeutralCaption(true));
System.out.println(result.getCaption().getText());
for (DetectedTextBlock b : result.getRead().getBlocks())
    for (DetectedTextLine l : b.getLines()) System.out.println(l.getText());
```

## Jebakan
- Minta `READ` tanpa menyertakannya di list → `result.getRead()` null; selalu null-check.
- Batas input: berkas ≤4 MB, dimensi 50x50 s/d 16000x16000 px; OCR praktis ≤2000x2000 px. Lewat batas → 400.
- `analyzeFromUrl` butuh URL publik yang bisa dijangkau Azure, bukan localhost atau SAS kedaluwarsa.
- SDK masih beta: API bisa berubah antar versi; kunci versi di pom.
- `DefaultAzureCredential` produksi tanpa `AZURE_TOKEN_CREDENTIALS=prod` bisa memilih kredensial dev (CLI/VS Code).
- Jangan cetak `VISION_KEY` ke log; pakai env atau Key Vault.
- `genderNeutralCaption` default false; set true bila caption dipakai untuk konten user-facing.

## Verifikasi
- `mvn -q -DskipTests package` → BUILD SUCCESS.
- Jalankan contoh pada satu gambar → caption dan teks terbaca tidak null, confidence tercetak.
- Ulang 2× pada gambar sama; caption/teks stabil.

## Sumber
- https://learn.microsoft.com/en-us/java/api/overview/azure/ai-vision-imageanalysis-readme
- https://github.com/Azure/azure-sdk-for-java/tree/main/sdk/vision/azure-ai-vision-imageanalysis
- https://learn.microsoft.com/en-us/azure/ai-services/computer-vision/overview-image-analysis
- https://central.sonatype.com/artifact/com.azure/azure-ai-vision-imageanalysis
