---
name: azure-ai-contentsafety-java
description: 'Use when moderating harmful user content in Java.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-ai-contentsafety-java

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-java/skills/azure-ai-contentsafety-java/SKILL.md` (sumber asli).

# Azure AI Content Safety SDK for Java

Build content moderation applications using the Azure AI Content Safety SDK for Java.

## Installation

```xml
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-ai-contentsafety</artifactId>
    <version>1.1.0-beta.1</version>
</dependency>
```

## Client Creation

### With API Key

```java
import com.azure.ai.contentsafety.ContentSafetyClient;
import com.azure.ai.contentsafety.ContentSafetyClientBuilder;
import com.azure.ai.contentsafety.BlocklistClient;
import com.azure.ai.contentsafety.BlocklistClientBuilder;
import com.azure.core.credential.KeyCredential;

String endpoint = System.getenv("CONTENT_SAFETY_ENDPOINT");
String key = System.getenv("CONTENT_SAFETY_KEY");

ContentSafetyClient contentSafetyClient = new ContentSafetyClientBuilder()
    .credential(new KeyCredential(key))
    .endpoint(endpoint)
    .buildClient();

BlocklistClient blocklistClient = new BlocklistClientBuilder()
    .credential(new KeyCredential(key))
    .endpoint(endpoint)
    .buildClient();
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

ContentSafetyClient client = new ContentSafetyClientBuilder()
    .credential(credential)
    .endpoint(endpoint)
    .buildClient();
```

## Key Concepts

### Harm Categories
| Category | Description |
|----------|-------------|
| Hate | Discriminatory language based on identity groups |
| Sexual | Sexual content, relationships, acts |
| Violence | Physical harm, weapons, injury |
| Self-harm | Self-injury, suicide-related content |

### Severity Levels
- Text: 0-7 scale (default outputs 0, 2, 4, 6)
- Image: 0, 2, 4, 6 (trimmed scale)

## Core Patterns

### Analyze Text

```java
import com.azure.ai.contentsafety.models.*;

AnalyzeTextResult result = contentSafetyClient.analyzeText(
    new AnalyzeTextOptions("This is text to analyze"));

for (TextCategoriesAnalysis category : result.getCategoriesAnalysis()) {
    System.out.printf("Category: %s, Severity: %d%n",
        category.getCategory(),
        category.getSeverity());
}
```

### Analyze Text with Options

```java
AnalyzeTextOptions options = new AnalyzeTextOptions("Text to analyze")
    .setCategories(Arrays.asList(
        TextCategory.HATE,
        TextCategory.VIOLENCE))
    .setOutputType(AnalyzeTextOutputType.EIGHT_SEVERITY_LEVELS);

AnalyzeTextResult result = contentSafetyClient.analyzeText(options);
```

### Analyze Text with Blocklist

```java
AnalyzeTextOptions options = new AnalyzeTextOptions("I h*te you and want to k*ll you")
    .setBlocklistNames(Arrays.asList("my-blocklist"))
    .setHaltOnBlocklistHit(true);

AnalyzeTextResult result = contentSafetyClient.analyzeText(options);

if (result.getBlocklistsMatch() != null) {
    for (TextBlocklistMatch match : result.getBlocklistsMatch()) {
        System.out.printf("Blocklist: %s, Item: %s, Text: %s%n",
            match.getBlocklistName(),
            match.getBlocklistItemId(),
            match.getBlocklistItemText());
    }
}
```

### Analyze Image

```java
import com.azure.ai.contentsafety.models.*;
import com.azure.core.util.BinaryData;
import java.nio.file.Files;
import java.nio.file.Paths;

// From file
byte[] imageBytes = Files.readAllBytes(Paths.get("image.png"));
ContentSafetyImageData imageData = new ContentSafetyImageData()
    .setContent(BinaryData.fromBytes(imageBytes));

AnalyzeImageResult result = contentSafetyClient.analyzeImage(
    new AnalyzeImageOptions(imageData));

for (ImageCategoriesAnalysis category : result.getCategoriesAnalysis()) {
    System.out.printf("Category: %s, Severity: %d%n",
        category.getCategory(),
        category.getSeverity());
}

// Analyze image from URL
ContentSafetyClient contentSafetyClient = new ContentSafetyClientBuilder()
    .endpoint(endpoint)
    .credential(new DefaultAzureCredentialBuilder().build())
    .buildClient();

AnalyzeImageResult urlResult = contentSafetyClient.analyzeImage(
    new AnalyzeImageOptions(new ImageData().setUrl("https://example.com/image.jpg")));
for (ImageCategoriesAnalysis category : urlResult.getCategoriesAnalysis()) {
    System.out.printf("Category: %s, Severity: %d%n", category.getCategory(), category.getSeverity());
}
```

## When to Use

- Memoderasi teks atau gambar pengguna dari layanan Java
- Membaca `AnalyzeTextResult`/`AnalyzeImageResult` dan memetakan severity 0/2/4/6 ke kebijakan sendiri
- Memakai blocklist kustom lewat `ContentSafetyClient`
- **Bukan untuk:** memanggil Azure OpenAI content filter, mendeteksi prompt injection, atau klien Python/.NET.

## Alur kerja

1. `mvn` tambahkan `com.azure:azure-ai-contentsafety`; ambil endpoint dari `az cognitiveservices account show`.
2. Bangun `ContentSafetyClient` dengan `DefaultAzureCredentialBuilder().requireEnvVars(AZURE_TOKEN_CREDENTIALS)` untuk produksi.
3. `analyzeText(new AnalyzeTextOptions(text))` → iterasi `getCategoriesAnalysis()`.
4. Gambar: `AnalyzeImageOptions(new ImageData().setContent(base64))` atau `setUrl(...)`.
5. Terapkan ambang di kode; catat severity mentah untuk audit.
6. Untuk blocklist: `addBlocklistItems`, lalu analisis teks yang sama untuk memastikan hit.

## Perintah nyata

```bash
mvn -q dependency:tree -Dincludes=com.azure:azure-ai-contentsafety
az cognitiveservices account show -n "$CS_ACCOUNT" -g "$RG" --query properties.endpoint -o tsv
az cognitiveservices account keys list -n "$CS_ACCOUNT" -g "$RG" -o table
mvn -q compile
```

## Jebakan

- `AnalyzeTextOptions` menerima satu teks; tidak ada batch multi-dokumen — loop di klien.
- `ImageData` hanya boleh punya `content` **atau** `url`, bukan keduanya.
- Severity tidak dikembalikan sebagai boolean "blokir"; kebijakan ambang ada di aplikasi.
- Java SDK butuh Java 8+ dan `azure-core` yang sesuai; konflik versi `azure-core` bikin `NoSuchMethodError`.
- Endpoint resource OpenAI tidak berlaku; harus resource Content Safety.
- Timeout default pendek untuk gambar besar — set `ClientOptions`/retry bila perlu.

## Verifikasi

- Satu teks aman vs satu teks keras → severity berbeda; cetak keduanya.
- Bandingkan hasil `content` (base64) dan `url` untuk gambar yang sama.
- `mvn -q compile` exit 0 dan panggilan nyata mengembalikan `getCategoriesAnalysis()` tidak kosong.

## Sumber

- https://learn.microsoft.com/java/api/overview/azure/ai-contentsafety-readme
- https://learn.microsoft.com/azure/ai-services/content-safety/overview
- https://github.com/Azure/azure-sdk-for-java/tree/main/sdk/contentsafety/azure-ai-contentsafety
