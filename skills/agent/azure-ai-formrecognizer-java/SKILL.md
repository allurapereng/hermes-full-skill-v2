---
name: azure-ai-formrecognizer-java
description: 'Use when extracting fields with Document AI Java.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-ai-formrecognizer-java

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-java/skills/azure-ai-formrecognizer-java/SKILL.md` (sumber asli).

# Azure AI Document Intelligence SDK for Java

> **Rebranding:** Azure AI Form Recognizer is now **Azure AI Document Intelligence**.
> New projects should use `com.azure:azure-ai-documentintelligence`. The legacy `azure-ai-formrecognizer` package targets API version 2023-07-31 only.
> See [Migration Guide](https://github.com/Azure/azure-sdk-for-java/blob/main/sdk/documentintelligence/azure-ai-documentintelligence/MIGRATION_GUIDE.md).

## Before Implementation

Search `microsoft-docs` MCP for current API patterns:
- Query: `"azure-ai-documentintelligence Java SDK"`
- Verify: Parameters match installed SDK version (latest GA: 1.0.7)

## Installation

```xml
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-ai-documentintelligence</artifactId>
    <version>1.0.0</version>
</dependency>

<!-- For DefaultAzureCredential -->
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-identity</artifactId>
    <version>1.14.2</version>
</dependency>
```

## Environment Variables

```bash
DOCUMENT_INTELLIGENCE_ENDPOINT=https://<resource>.cognitiveservices.azure.com/ # Required for all auth methods
AZURE_TOKEN_CREDENTIALS=prod  # Required only if DefaultAzureCredential is used in production
```

## Authentication

### DefaultAzureCredential (Recommended)

```java
import com.azure.ai.documentintelligence.DocumentIntelligenceClient;
import com.azure.ai.documentintelligence.DocumentIntelligenceClientBuilder;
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
DocumentIntelligenceClient client = new DocumentIntelligenceClientBuilder()
    .endpoint(endpoint)
    .credential(credential)
    .buildClient();
```

## When to Use

- Ekstraksi field dari invoice, receipt, ID, atau formulir dengan model prebuilt
- Memanggil model kustom (`modelId`) dari backend Java dan polling hasil LRO
- Migrasi kode `azure-ai-formrecognizer` lama ke `azure-ai-documentintelligence`
- **Bukan untuk:** OCR mentah saja (Computer Vision Read), terjemahan, atau klien Python/.NET.

## Alur kerja

1. `mvn` tambahkan `com.azure:azure-ai-documentintelligence` (pengganti `azure-ai-formrecognizer` yang deprecated).
2. Ambil endpoint + key/credential; `DocumentIntelligenceClientBuilder().endpoint(...).credential(...)`.
3. `beginAnalyzeDocument("prebuilt-invoice", new AnalyzeDocumentOptions(InputStream, ...))` atau `beginAnalyzeDocumentFromUrl(modelId, url)`.
4. Simpan `SyncPoller`/`operationId`; `poll()` sampai `getFinalResult()`.
5. Baca `result.getDocuments().get(0).getFields()` → `getFieldStringValue()`/`getConfidence()`.
6. Untuk model kustom, latih dulu (`beginBuildDocumentModel`) dan gunakan `modelId` hasilnya.

## Perintah nyata

```bash
mvn -q dependency:tree -Dincludes=com.azure:azure-ai-documentintelligence
export DI_ENDPOINT=$(az cognitiveservices account show -n "$DI_ACCOUNT" -g "$RG" --query properties.endpoint -o tsv)
az cognitiveservices account keys list -n "$DI_ACCOUNT" -g "$RG" -o table
mvn -q compile
```

## Jebakan

- Nama paket sudah berubah: `azure-ai-formrecognizer` → `azure-ai-documentintelligence`; API `beginRecognize*` → `beginAnalyzeDocument*`.
- `beginAnalyzeDocument` adalah long-running operation — jangan panggil `.poll()` tanpa cek status; `getFinalResult()` bisa melempar bila model gagal.
- Model prebuilt harus nama persis: `prebuilt-invoice`, `prebuilt-receipt`, `prebuilt-idDocument`, `prebuilt-layout`.
- Endpoint harus diakhiri `/` untuk sebagian operasi; tanpa itu path bisa salah.
- Batas halaman/ukuran dokumen berbeda per model; PDF besar kena 400.
- Tier gratis punya batas halaman per bulan; 429 = throttle.
- Field bersarang (line items) berupa list of `DocumentField`; jangan panggil `getFieldStringValue()` untuk tipe array.

## Verifikasi

- Jalankan pada 1 invoice contoh: field `VendorName`/`InvoiceTotal` harus terisi dengan confidence > 0.
- Ulangi 2× pada dokumen sama; field & confidence harus konsisten.
- Uji modelId salah → error jelas (tidak didahului sukses palsu).

## Sumber

- https://learn.microsoft.com/java/api/overview/azure/ai-documentintelligence-readme
- https://learn.microsoft.com/azure/ai-services/document-intelligence/overview
- https://github.com/Azure/azure-sdk-for-java/tree/main/sdk/formrecognizer/azure-ai-formrecognizer
