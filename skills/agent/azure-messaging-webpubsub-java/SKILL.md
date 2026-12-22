---
name: azure-messaging-webpubsub-java
description: 'Use when pushing realtime messages via Web PubSub.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-messaging-webpubsub-java

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-java/skills/azure-messaging-webpubsub-java/SKILL.md` (sumber asli).

# Azure Web PubSub SDK for Java

Build real-time web applications using the Azure Web PubSub SDK for Java.

## When to Use

- Mengirim pesan realtime dari backend Java ke semua koneksi, group, user, atau connection tertentu di Web PubSub.
- Butuh menerbitkan client access token (untuk browser/klien) atau mengelola group/connection di hub.
- Bukan untuk: WebSocket server sendiri dari nol, SignalR/Notification Hubs, atau provisioning resource tanpa `az`/ARM.

## Alur Kerja

1. Pastikan resource Web PubSub, hub (`chat`), dan koneksi klien ada.
2. Auth server-side: connection string / access key (lokal) atau `DefaultAzureCredential` (produksi, role Web PubSub Service Owner).
3. Buat `WebPubSubServiceClient` (hub tertentu) sekali, pakai ulang; pilih sync/async client.
4. Untuk klien browser: `generateClientAccessToken` dengan userId/groups/roles, kirim token ke klien untuk negotiate.
5. Kirim pesan (`sendToAll`, `sendToGroup`, `sendToUser`, `sendToConnection`) dengan content type benar.
6. Verifikasi hitungan koneksi/pesan di portal atau metrics; cek log error klien.

## Perintah Nyata

```bash
mvn dependency:get -Dartifact=com.azure:azure-messaging-webpubsub:1.5.0

# ekstensi az webpubsub (bila belum ada)
az extension add --name webpubsub --only-show-errors

az webpubsub create -n "$WPS" -g "$RG" --kind WebPubSub --sku Free --location "$LOCATION"
az webpubsub hub create -n "$WPS" -g "$RG" --hub-name chat
az webpubsub key show -n "$WPS" -g "$RG" --query primaryConnectionString -o tsv
```

```bash
export AZURE_WEBPUBSUB_CONNECTION_STRING="Endpoint=https://$WPS.webpubsub.azure.com;AccessKey=..."
export AZURE_TOKEN_CREDENTIALS=prod
```

## Installation

```xml
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-messaging-webpubsub</artifactId>
    <version>1.5.0</version>
</dependency>
```

## Client Creation

### With Connection String

```java
import com.azure.messaging.webpubsub.WebPubSubServiceClient;
import com.azure.messaging.webpubsub.WebPubSubServiceClientBuilder;

WebPubSubServiceClient client = new WebPubSubServiceClientBuilder()
    .connectionString("<connection-string>")
    .hub("chat")
    .buildClient();
```

### With Access Key

```java
import com.azure.core.credential.AzureKeyCredential;

WebPubSubServiceClient client = new WebPubSubServiceClientBuilder()
    .credential(new AzureKeyCredential("<access-key>"))
    .endpoint("<endpoint>")
    .hub("chat")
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

WebPubSubServiceClient client = new WebPubSubServiceClientBuilder()
    .credential(credential)
    .endpoint("<endpoint>")
    .hub("chat")
    .buildClient();
```

### Async Client

```java
import com.azure.messaging.webpubsub.WebPubSubServiceAsyncClient;

WebPubSubServiceAsyncClient asyncClient = new WebPubSubServiceClientBuilder()
    .connectionString("<connection-string>")
    .hub("chat")
    .buildAsyncClient();
```

## Key Concepts

- **Hub**: Logical isolation unit for connections
- **Group**: Subset of connections within a hub
- **Connection**: Individual WebSocket client connection
- **User**: Entity that can have multiple connections

## Core Patterns

### Send to All Connections

```java
import com.azure.messaging.webpubsub.models.WebPubSubContentType;

// Send text message
client.sendToAll("Hello everyone!", WebPubSubContentType.TEXT_PLAIN);

// Send JSON
String jsonMessage = "{\"type\": \"notification\", \"message\": \"New update!\"}";
client.sendToAll(jsonMessage, WebPubSubContentType.APPLICATION_JSON);
```

### Send to All with Filter

```java
import com.azure.core.http.rest.RequestOptions;
import com.azure.core.util.BinaryData;

BinaryData message = BinaryData.fromString("Hello filtered users!");

// Filter by userId
client.sendToAllWithResponse(
    message,
    WebPubSubContentType.TEXT_PLAIN,
    message.getLength(),
    new RequestOptions().addQueryParam("filter", "userId ne 'user1'"));

// Filter by groups
client.sendToAllWithResponse(
    message,
    WebPubSubContentType.TEXT_PLAIN,
    message.getLength(),
    new RequestOptions().addQueryParam("filter", "'GroupA' in groups and not('GroupB' in groups)"));
```

### Send to Group

```java
// Send to all connections in a group
client.sendToGroup("java-developers", "Hello Java devs!", WebPubSubContentType.TEXT_PLAIN);

// Send JSON to group
String json = "{\"event\": \"update\", \"data\": {\"version\": \"2.0\"}}";
client.sendToGroup("subscribers", json, WebPubSubContentType.APPLICATION_JSON);
```

### Send to Specific Connection

```java
// Send to a specific connection by ID
client.sendToConnection("connectionId123", "Private message", WebPubSubContentType.TEXT_PLAIN);
```

### Send to User

```java
// Send to all connections for a specific user
client.sendToUser("andy", "Hello Andy!", WebPubSubContentType.TEXT_PLAIN);
```

### Manage Groups

```java
// Add connection to group
client.addConnectionToGroup("premium-users", "connectionId123");

// Remove connection from group
client.removeConnectionFromGroup("premium-users", "connectionId123");

// Add user to group (all their connections)
client.addUserToGroup("premium-users", "andy");

// Remove user from group
client.removeUserFromGroup("premium-users", "andy");

// Check membership
System.out.println(client.checkUserInGroup("premium-users", "andy"));
```

### Client Access Token and Negotiate

```java
import com.azure.messaging.webpubsub.models.WebPubSubClientAccessToken;

// token untuk browser: userId + groups + roles (join/leave untuk dynamic groups)
WebPubSubClientAccessToken token = client.getClientAccessToken(
    new com.azure.messaging.webpubsub.models.GetClientAccessTokenOptions()
        .setUserId("user-123")
        .addGroup("premium-users")
        .setExpiresAfter(java.time.Duration.ofHours(1)));

System.out.println(token.getUrl());      // wss://... untuk klien
System.out.println(token.getToken());    // JWT, jangan log di produksi
```

## Verifikasi

```bash
mvn -q compile
# cek koneksi & metrics di resource
az webpubsub show -n "$WPS" -g "$RG" --query "{host:hostName,sku:sku.name}" -o json
```

- Kirim pesan uji dari Java ke group; klien yang join harus menerima, klien di luar group tidak.
- Jalankan 2×; `addUserToGroup` idempoten, `checkUserInGroup` harus berubah true/false sesuai aksi.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Jebakan

- Connection string mengandung **access key** — hanya untuk server, jangan pernah dikirim ke browser. Klien memakai `getClientAccessToken`/negotiate.
- Hub harus dibuat dulu (`az webpubsub hub create`); mengirim ke hub yang tidak ada akan error/404.
- Nama group bersifat case-sensitive dan tidak dibuat eksplisit; group muncul saat connection/user ditambahkan.
- `sendToAllWithResponse` membutuhkan `BinaryData` + panjang byte; memakai `String.length()` salah untuk UTF-8 multibyte.
- `addUserToGroup` menambahkan semua koneksi user; untuk satu connection pakai `addConnectionToGroup`.
- Token klien default kedaluwarsa terbatas; set `setExpiresAfter` dan izin `roles` minimal (mis. `webpubsub.joinLeaveGroup`).
- Resource membutuhkan role `Web PubSub Service Owner` untuk data-plane dengan Entra ID; Contributor saja tidak cukup.
- Batas ukuran pesan per kirim (1 MB) dan kuota koneksi bergantung tier; pesan besar harus dipecah/streaming.
- `DefaultAzureCredentialBuilder().requireEnvVars(...)` gagal bila `AZURE_TOKEN_CREDENTIALS` tidak diset.
- Jangan log access key/token JWT; bersihkan dari output CLI.

## Sumber

- https://learn.microsoft.com/java/api/overview/azure/messaging-webpubsub-readme?view=azure-java-stable
- https://learn.microsoft.com/azure/azure-web-pubsub/
- https://learn.microsoft.com/azure/azure-web-pubsub/overview
- https://github.com/Azure/azure-sdk-for-java/tree/main/sdk/webpubsub/azure-messaging-webpubsub
