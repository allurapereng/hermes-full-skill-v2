---
name: azure-communication-chat-java
description: 'Use when creating chat threads and messages with ACS Java.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-communication-chat-java

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-java/skills/azure-communication-chat-java/SKILL.md` (sumber asli).

# Azure Communication Chat (Java)

Build real-time chat applications with thread management, messaging, participants, and read receipts.

## Installation

```xml
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-communication-chat</artifactId>
    <version>1.6.0</version>
</dependency>
```

## Client Creation

```java
import com.azure.communication.chat.ChatClient;
import com.azure.communication.chat.ChatClientBuilder;
import com.azure.communication.chat.ChatThreadClient;
import com.azure.communication.common.CommunicationTokenCredential;

// ChatClient requires a CommunicationTokenCredential (user access token)
String endpoint = "https://<resource>.communication.azure.com";
String userAccessToken = "<user-access-token>";

CommunicationTokenCredential credential = new CommunicationTokenCredential(userAccessToken);

ChatClient chatClient = new ChatClientBuilder()
    .endpoint(endpoint)
    .credential(credential)
    .buildClient();

// Async client
ChatAsyncClient chatAsyncClient = new ChatClientBuilder()
    .endpoint(endpoint)
    .credential(credential)
    .buildAsyncClient();
```

## Key Concepts

| Class | Purpose |
|-------|---------|
| `ChatClient` | Create/delete chat threads, get thread clients |
| `ChatThreadClient` | Operations within a thread (messages, participants, receipts) |
| `ChatParticipant` | User in a chat thread with display name |
| `ChatMessage` | Message content, type, sender info, timestamps |
| `ChatMessageReadReceipt` | Read receipt tracking per participant |

## Create Chat Thread

```java
import com.azure.communication.chat.models.*;
import com.azure.communication.common.CommunicationUserIdentifier;
import java.util.ArrayList;
import java.util.List;

// Define participants
List<ChatParticipant> participants = new ArrayList<>();

ChatParticipant participant1 = new ChatParticipant()
    .setCommunicationIdentifier(new CommunicationUserIdentifier("<user-id-1>"))
    .setDisplayName("Alice");

ChatParticipant participant2 = new ChatParticipant()
    .setCommunicationIdentifier(new CommunicationUserIdentifier("<user-id-2>"))
    .setDisplayName("Bob");

participants.add(participant1);
participants.add(participant2);

// Create thread
CreateChatThreadOptions options = new CreateChatThreadOptions("Project Discussion")
    .setParticipants(participants);

CreateChatThreadResult result = chatClient.createChatThread(options);
String threadId = result.getChatThread().getId();

// Get thread client for operations
ChatThreadClient threadClient = chatClient.getChatThreadClient(threadId);
```

## Send Messages

```java
// Send text message
SendChatMessageOptions messageOptions = new SendChatMessageOptions()
    .setContent("Hello, team!")
    .setSenderDisplayName("Alice")
    .setType(ChatMessageType.TEXT);

SendChatMessageResult sendResult = threadClient.sendMessage(messageOptions);
String messageId = sendResult.getId();

// Send HTML message
SendChatMessageOptions htmlOptions = new SendChatMessageOptions()
    .setContent("<strong>Important:</strong> Meeting at 3pm")
    .setType(ChatMessageType.HTML);

threadClient.sendMessage(htmlOptions);
```

## Get Messages

```java
import com.azure.core.util.paging.PagedIterable;

// List all messages
PagedIterable<ChatMessage> messages = threadClient.listMessages();

for (ChatMessage message : messages) {
    System.out.println("ID: " + message.getId());
    System.out.println("Type: " + message.getType());
    System.out.println("Content: " + message.getContent().getMessage());
    System.out.println("Sender: " + message.getSenderDisplayName());
    System.out.println("Created: " + message.getCreatedOn());
    
    // Check if edited or deleted
    if (message.getEditedOn() != null) {
        System.out.println("Edited: " + message.getEditedOn());
    }
    if (message.getDeletedOn() != null) {
        System.out.println("Deleted: " + message.getDeletedOn());
    }
}

// Get specific message
ChatMessage message = threadClient.getMessage(messageId);
```

## Update and Delete Messages

```java
// Update message
UpdateChatMessageOptions updateOptions = new UpdateChatMessageOptions()
    .setContent("Updated message content");

threadClient.updateMessage(messageId, updateOptions);

// Delete message
threadClient.deleteMessage(messageId);
```

##
## Thread Lifecycle and Pagination

```java
// Create thread with initial participants
CreateChatThreadOptions createOptions = new CreateChatThreadOptions(
    new CreateChatThreadRequest("Topik obrolan"))
    .setParticipants(List.of(new ChatParticipant(participantId)
        .setDisplayName("Budi")));
CreateChatThreadResult created = chatClient.createChatThread(createOptions);
String threadId = created.getChatThread().getId();

// List threads newest-first, paged
PagedIterable<ChatThreadItem> threads = chatClient.listChatThreads();
for (ChatThreadItem item : threads) {
    System.out.println(item.getId() + " " + item.getTopic());
}
```

## When to Use

- Membuat thread chat, menambah/menghapus peserta, mengirim pesan dari backend Java
- Edit/hapus pesan dan membaca riwayat dengan paging
- Menerbitkan token ACS ber-scope `chat` untuk klien
- **Bukan untuk:** UI chat di browser/mobile (pakai ChatComposite JS/Android/iOS), SMS/voice, atau email.

## Alur kerja

1. Buat resource Communication Services + connection string; siapkan `ChatClientBuilder`.
2. Buat identitas ACS (`ChatClient` butuh user-id ACS atau `CommunicationUserIdentifier`).
3. `chatClient.createChatThread(new CreateChatThreadOptions(new CreateChatThreadRequest(topic)).setParticipants(...))`.
4. Simpan `threadId`; operasi pesan pakai `chatThreadClient = chatClient.getChatThreadClient(threadId)`.
5. `sendMessage`, `listMessages`, `updateMessage`, `deleteMessage`; hasil list berupa `PagedIterable`.
6. Untuk klien: issue token ACS dengan scope `chat` (`az communication identity token issue ... --scopes chat`).

## Perintah nyata

```bash
mvn -q dependency:tree -Dincludes=com.azure:azure-communication-chat
az communication identity user create --connection-string "$ACS_CONNECTION_STRING"
az communication identity token issue --connection-string "$ACS_CONNECTION_STRING" \
  --user "$USER_ID" --scopes chat
mvn -q compile
```

## Jebakan

- Thread harus punya minimal satu peserta saat dibuat; peserta butuh identifier ACS, bukan email biasa.
- Token scope harus `chat`; token `voip`/`sms` akan 401 di Chat.
- `listMessages` berpaginasi; jangan asumsikan satu panggilan mengambil semua.
- Mengedit pesan hanya untuk pengirim yang sama dan dalam batas waktu; `deleteMessage` butuh izin yang sama.
- Pesan sistem (participant added/removed) ikut muncul di list — filter `type` bila perlu.
- `ChatThreadClient` tidak bisa dibuat tanpa `threadId`; simpan di DB, jangan di memori.
- Endpoint `https://<res>.communication.azure.com`; jangan pakai endpoint email/SMS.

## Verifikasi

- Buat thread → kirim 1 pesan → `listMessages` harus memuat pesan itu dengan content sama.
- Tambah peserta → cek `listParticipants`; jumlah harus bertambah.
- Terbitkan token baru dan panggil `listChatThreads`; harus 200 dan memuat thread yang dibuat.

## Sumber

- https://learn.microsoft.com/java/api/overview/azure/communication-chat-readme
- https://learn.microsoft.com/azure/communication-services/quickstarts/chat/get-started
- https://github.com/Azure/azure-sdk-for-java/tree/main/sdk/communication/azure-communication-chat
