---
name: azure-servicebus-dotnet
description: 'Use when sending Service Bus messages from .NET.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-servicebus-dotnet

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-dotnet/skills/azure-servicebus-dotnet/SKILL.md` (sumber asli).

# Azure.Messaging.ServiceBus (.NET)

Enterprise messaging SDK for reliable message delivery with queues, topics, subscriptions, and sessions.

## When to Use

- Mengirim/menerima pesan Service Bus (queue, topic+subscription) dari .NET, termasuk batch dan background processor.
- Butuh kontrol settlement (`Complete`/`Abandon`/`Defer`/`DeadLetter`), session, atau dead-letter handling.
- Bukan untuk: Event Grid/Event Hubs (streaming event), antrean in-process (pakai Channel), atau provisioning resource lewat SDK (pakai `az`/ARM).

## Alur Kerja

1. Tentukan antitas: queue atau topic→subscription; pastikan sudah ada.
2. Buat `ServiceBusClient` sekali (singleton), sender/receiver/processor per entity.
3. Kirim: single atau `CreateMessageBatchAsync` + `TryAddMessage` sampai batas.
4. Terima: `ReceiveMode.PeekLock` default; selesaikan setiap pesan (`Complete`/`Abandon`/`DeadLetter`).
5. Background: `ServiceBusProcessor` dengan `AutoCompleteMessages=false` dan handler yang menangani exception.
6. Verifikasi dengan dead-letter count & jumlah pesan aktif (`az servicebus queue show`).

## Perintah Nyata

```bash
dotnet add package Azure.Messaging.ServiceBus --version 7.20.1
dotnet add package Azure.Identity

az servicebus namespace create -n "$SB_NS" -g "$RG" --sku Standard --location "$LOCATION"
az servicebus queue create -n "$QUEUE" --namespace-name "$SB_NS" -g "$RG"
az servicebus topic create -n "$TOPIC" --namespace-name "$SB_NS" -g "$RG"
az servicebus topic subscription create -n "$SUB" --topic-name "$TOPIC" \
  --namespace-name "$SB_NS" -g "$RG"

# cek jumlah pesan aktif / dead-letter
az servicebus queue show -n "$QUEUE" --namespace-name "$SB_NS" -g "$RG" \
  --query "{active:countDetails.activeMessageCount,dead:countDetails.deadLetterMessageCount}" -o json
```

```bash
export AZURE_SERVICEBUS_FULLY_QUALIFIED_NAMESPACE="$SB_NS.servicebus.windows.net"
export AZURE_TOKEN_CREDENTIALS=prod
```

## Installation

```bash
dotnet add package Azure.Messaging.ServiceBus
dotnet add package Azure.Identity
```

**Current Version**: v7.20.1 (stable)

## Environment Variables

```bash
AZURE_SERVICEBUS_FULLY_QUALIFIED_NAMESPACE=<namespace>.servicebus.windows.net  # Required: Service Bus fully qualified namespace
AZURE_TOKEN_CREDENTIALS=prod  # Required only if DefaultAzureCredential is used in production
AZURE_SERVICEBUS_CONNECTION_STRING=Endpoint=sb://...  # Alternative to Entra ID auth
```

## Authentication

### Microsoft Entra Token Credential

```csharp
using Azure.Identity;
using Azure.Messaging.ServiceBus;

string fullyQualifiedNamespace = "<namespace>.servicebus.windows.net";
// Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
var credential = new DefaultAzureCredential(
    DefaultAzureCredential.DefaultEnvironmentVariableName
);
// Or use a specific credential directly in production:
// See https://learn.microsoft.com/dotnet/api/overview/azure/identity-readme?view=azure-dotnet#credential-classes
// var credential = new ManagedIdentityCredential();
await using ServiceBusClient client = new(fullyQualifiedNamespace, credential);
```

### Connection String

```csharp
string connectionString = "<connection_string>";
await using ServiceBusClient client = new(connectionString);
```

### ASP.NET Core Dependency Injection

```csharp
services.AddAzureClients(builder =>
{
    builder.AddServiceBusClientWithNamespace("<namespace>.servicebus.windows.net");
    builder.UseCredential(new DefaultAzureCredential());
});
```

## Client Hierarchy

```
ServiceBusClient
├── CreateSender(queueOrTopicName)      → ServiceBusSender
├── CreateReceiver(queueName)           → ServiceBusReceiver
├── CreateReceiver(topicName, subName)  → ServiceBusReceiver
├── AcceptNextSessionAsync(queueName)   → ServiceBusSessionReceiver
├── CreateProcessor(queueName)          → ServiceBusProcessor
└── CreateSessionProcessor(queueName)   → ServiceBusSessionProcessor

ServiceBusAdministrationClient (separate client for CRUD)
```

## Core Workflows

### 1. Send Messages

```csharp
await using ServiceBusClient client = new(fullyQualifiedNamespace, new DefaultAzureCredential());
ServiceBusSender sender = client.CreateSender("my-queue");

// Single message
ServiceBusMessage message = new("Hello world!");
await sender.SendMessageAsync(message);

// Safe batching (recommended)
using ServiceBusMessageBatch batch = await sender.CreateMessageBatchAsync();
if (batch.TryAddMessage(new ServiceBusMessage("Message 1")))
{
    // Message added successfully
}
if (batch.TryAddMessage(new ServiceBusMessage("Message 2")))
{
    // Message added successfully
}
await sender.SendMessagesAsync(batch);
```

### 2. Receive Messages

```csharp
ServiceBusReceiver receiver = client.CreateReceiver("my-queue");

// Single message
ServiceBusReceivedMessage message = await receiver.ReceiveMessageAsync();
string body = message.Body.ToString();
Console.WriteLine(body);

// Complete the message (removes from queue)
await receiver.CompleteMessageAsync(message);

// Batch receive
IReadOnlyList<ServiceBusReceivedMessage> messages = await receiver.ReceiveMessagesAsync(maxMessages: 10);
foreach (var msg in messages)
{
    Console.WriteLine(msg.Body.ToString());
    await receiver.CompleteMessageAsync(msg);
}
```

### 3. Message Settlement

```csharp
// Complete - removes message from queue
await receiver.CompleteMessageAsync(message);

// Abandon - releases lock, message can be received again
await receiver.AbandonMessageAsync(message);

// Defer - prevents normal receive, use ReceiveDeferredMessageAsync
await receiver.DeferMessageAsync(message);

// Dead Letter - moves to dead letter subqueue
await receiver.DeadLetterMessageAsync(message, "InvalidFormat", "Message body was not valid JSON");
```

### 4. Background Processing with Processor

```csharp
ServiceBusProcessor processor = client.CreateProcessor("my-queue", new ServiceBusProcessorOptions
{
    AutoCompleteMessages = false,
    MaxConcurrentCalls = 2,
    MaxAutoLockRenewalDuration = TimeSpan.FromMinutes(5)
});

processor.ProcessMessageAsync += async (args) =>
{
    try
    {
        Console.WriteLine($"Received: {args.Message.Body}");
        await args.CompleteMessageAsync(args.Message);
    }
    catch (Exception ex)
    {
        Console.WriteLine($"Failed: {ex.Message}");
        await args.AbandonMessageAsync(args.Message);
    }
};

processor.ProcessErrorAsync += (args) =>
{
    Console.WriteLine($"Error: {args.Exception.Message}");
    return Task.CompletedTask;
};

await processor.StartProcessingAsync();
// ... on shutdown
await processor.StopProcessingAsync();
```

### 5. Receive from a Subscription

```csharp
ServiceBusReceiver subReceiver = client.CreateReceiver("my-topic", "my-subscription");
var msg = await subReceiver.ReceiveMessageAsync(TimeSpan.FromSeconds(5));
if (msg != null) await subReceiver.CompleteMessageAsync(msg);
```

### 6. Sessions and Dead Letters

```csharp
// Session queue: terima berdasarkan session id
ServiceBusSessionReceiver session = await client.AcceptNextSessionAsync("my-session-queue");
var sessMsg = await session.ReceiveMessageAsync();
if (sessMsg != null) await session.CompleteMessageAsync(sessMsg);

// Baca dead-letter queue
ServiceBusReceiver dlq = client.CreateReceiver("my-queue", new ServiceBusReceiverOptions
{
    SubQueue = SubQueue.DeadLetter
});
var dead = await dlq.ReceiveMessageAsync();
```

## Verifikasi

```bash
dotnet build
az servicebus queue show -n "$QUEUE" --namespace-name "$SB_NS" -g "$RG" \
  --query "countDetails" -o json
```

- Kirim 1 pesan uji: `activeMessageCount` naik lalu kembali 0 setelah complete.
- Uji handler melempar exception: pesan masuk dead-letter (bukan hilang) setelah max delivery count.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Jebakan

- Default `ReceiveMode` adalah `PeekLock`; tanpa `Complete` pesan kembali ke antrean setelah lock (default 30 detik).
- Processor dengan `AutoCompleteMessages=false` wajib memanggil `Complete`/`Abandon`/`DeadLetter`; kalau tidak, lock habis dan pesan diulang.
- `ServiceBusClient` thread-safe dan mahal — buat sekali, jangan per pesan; `await using` untuk menutup.
- `CreateReceiver("topic")` tidak cukup: topik butuh nama subscription.
- `ServiceBusMessage` ukuran dibatasi (256 KB Standard / 100 MB Premium); batch yang melebihi batas gagal saat `TryAddMessage`.
- `MaxConcurrentCalls` default 1; naikkan sadar biaya lock & downstream.
- Entra ID butuh role `Azure Service Bus Data Sender`/`Data Receiver`; connection string hanya untuk lokal/dev.
- Antrean/topik harus sudah ada; SDK messaging tidak membuat entity (pakai `ServiceBusAdministrationClient` atau `az`).
- `ReceiveMessagesAsync` mengembalikan list kosong saat timeout, bukan null; jangan loop ketat tanpa delay.
- Jangan deploy dengan `AcceptNextSessionAsync` tanpa `MaxConcurrentSessions` yang sesuai; session bisa kelaparan.

## Sumber

- https://learn.microsoft.com/dotnet/api/overview/azure/messaging.servicebus-readme
- https://learn.microsoft.com/azure/service-bus-messaging/
- https://learn.microsoft.com/azure/service-bus-messaging/service-bus-messaging-overview
- https://www.nuget.org/packages/Azure.Messaging.ServiceBus
