---
name: azure-storage-blob-java
description: 'Use when Java uploads or reads Azure Blob containers.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-storage-blob-java

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-java/skills/azure-storage-blob-java/SKILL.md` (sumber asli).

# Azure Storage Blob SDK for Java

Build blob storage applications using the Azure Storage Blob SDK for Java.

## Installation

```xml
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-storage-blob</artifactId>
    <version>12.33.0</version>
</dependency>
```

## Client Creation

### BlobServiceClient

```java
import com.azure.storage.blob.BlobServiceClient;
import com.azure.storage.blob.BlobServiceClientBuilder;

// With SAS token
BlobServiceClient serviceClient = new BlobServiceClientBuilder()
    .endpoint("<storage-account-url>")
    .sasToken("<sas-token>")
    .buildClient();

// With connection string
BlobServiceClient serviceClient = new BlobServiceClientBuilder()
    .connectionString("<connection-string>")
    .buildClient();
```

### With DefaultAzureCredential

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

BlobServiceClient serviceClient = new BlobServiceClientBuilder()
    .endpoint("<storage-account-url>")
    .credential(credential)
    .buildClient();
```

### BlobContainerClient

```java
import com.azure.storage.blob.BlobContainerClient;

// From service client
BlobContainerClient containerClient = serviceClient.getBlobContainerClient("mycontainer");

// Direct construction
BlobContainerClient containerClient = new BlobContainerClientBuilder()
    .connectionString("<connection-string>")
    .containerName("mycontainer")
    .buildClient();
```

### BlobClient

```java
import com.azure.storage.blob.BlobClient;

// From container client
BlobClient blobClient = containerClient.getBlobClient("myblob.txt");

// With directory structure
BlobClient blobClient = containerClient.getBlobClient("folder/subfolder/myblob.txt");

// Direct construction
BlobClient blobClient = new BlobClientBuilder()
    .connectionString("<connection-string>")
    .containerName("mycontainer")
    .blobName("myblob.txt")
    .buildClient();
```

## Core Patterns

### Create Container

```java
// Create container
serviceClient.createBlobContainer("mycontainer");

// Create if not exists
BlobContainerClient container = serviceClient.createBlobContainerIfNotExists("mycontainer");

// From container client
containerClient.create();
containerClient.createIfNotExists();
```

### Upload Data

```java
import com.azure.core.util.BinaryData;

// Upload string
String data = "Hello, Azure Blob Storage!";
blobClient.upload(BinaryData.fromString(data));

// Upload with overwrite
blobClient.upload(BinaryData.fromString(data), true);
```

### Upload from File

```java
blobClient.uploadFromFile("local-file.txt");

// With overwrite
blobClient.uploadFromFile("local-file.txt", true);
```

### Upload from Stream

```java
import com.azure.storage.blob.specialized.BlockBlobClient;

BlockBlobClient blockBlobClient = blobClient.getBlockBlobClient();

try (ByteArrayInputStream dataStream = new ByteArrayInputStream(data.getBytes())) {
    blockBlobClient.upload(dataStream, data.length());
}
```

### Upload with Options

```java
import com.azure.storage.blob.models.BlobHttpHeaders;
import com.azure.storage.blob.options.BlobParallelUploadOptions;

BlobHttpHeaders headers = new BlobHttpHeaders()
    .setContentType("text/plain")
    .setCacheControl("max-age=3600");

Map<String, String> metadata = Map.of("author", "john", "version", "1.0");

try (InputStream stream = new FileInputStream("large-file.bin")) {
    BlobParallelUploadOptions options = new BlobParallelUploadOptions(stream)
        .setHeaders(headers)
        .setMetadata(metadata);
    
    blobClient.uploadWithResponse(options, null, Context.NONE);
}
```

### Upload if Not Exists

```ja

## When to Use

- Membuat `BlobServiceClient`/`BlobContainerClient`/`BlobClient` di Java (SAS, connection string, atau `DefaultAzureCredential`).
- Upload file/stream/block blob, termasuk opsi overwrite, metadata, header HTTP, dan `ParallelTransferOptions`.
- Membuat container, list blob, cek `exists()`/`getProperties()`.

- Bukan untuk: Azure Files/Queue/Table (pakai SDK masing-masing) atau upload dari browser (SAS URL ditangani terpisah).

## Alur kerja

1. Tambahkan `com.azure:azure-storage-blob:12.33.0`.
2. Bangun client: `BlobServiceClientBuilder().endpoint(...).sasToken(...)` / `.connectionString(...)` / `.credential(...)`; turunkan `getBlobContainerClient(name)` → `getBlobClient(name)`.
3. `createIfNotExists()` pada container sebelum upload.
4. Upload: `blobClient.uploadFromFile(path, true)` untuk overwrite, atau `uploadWithResponse` dengan stream + `ParallelTransferOptions` untuk file besar.
5. Verifikasi dengan `exists()`, `getProperties()` (ukuran, metadata), atau `listBlobs()`.

## Perintah nyata

```bash
az storage container list --account-name <acct> --auth-mode login -o table
az storage blob list --container-name <c> --account-name <acct> --auth-mode login -o table
az storage blob show --name <blob> --container-name <c> --account-name <acct> --auth-mode login --query '{size:properties.contentLength,etag:properties.etag}' -o json
mvn -q -DskipTests compile
```

## Jebakan

- `uploadFromFile(path)` tanpa flag overwrite gagal `BlobAlreadyExists` (409) bila blob sudah ada.
- File besar tanpa `ParallelTransferOptions` (block size/paralel) lambat atau kena batas single put.
- `DefaultAzureCredential` butuh role `Storage Blob Data Contributor` pada account/container, bukan sekadar login.
- Jangan menempelkan nama container/blob dua kali di endpoint; hasilnya 404/400 yang menyesatkan.

## Verifikasi

- `getProperties()` setelah upload: ukuran sama dengan file lokal; metadata/header sesuai opsi.
- `az storage blob show` mengonfirmasi blob ada di container yang benar.
- Uji upload ulang tanpa overwrite (harus gagal) dan dengan `overwrite=true` (harus sukses).

## Sumber

Sumber asli: `microsoft/skills` — `.github/plugins/azure-sdk-java/skills/azure-storage-blob-java/SKILL.md`

- https://learn.microsoft.com/java/api/overview/azure/storage-blob-readme
- https://learn.microsoft.com/azure/storage/blobs/storage-quickstart-blobs-java
- https://github.com/Azure/azure-sdk-for-java/tree/main/sdk/storage/azure-storage-blob
- https://github.com/microsoft/skills
