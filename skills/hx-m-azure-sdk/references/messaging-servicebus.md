# Service Bus — antrean & pub/sub (py & dotnet)

Pola sama di kedua bahasa: klien singleton, sender/receiver/processor di-dispose, settlement
eksplisit (`complete`/`abandon`/`dead_letter`/`defer`), sesi untuk FIFO, batch aman untuk throughput.
Produksi: `DefaultAzureCredential`, bukan connection string.

## Python

```bash
pip install azure-servicebus azure-identity aiohttp
```
```python
import asyncio
from azure.servicebus.aio import ServiceBusClient
from azure.servicebus import ServiceBusMessage, ServiceBusSubQueue, NEXT_AVAILABLE_SESSION
from azure.identity.aio import DefaultAzureCredential

async def main():
    async with ServiceBusClient(fully_qualified_namespace=ns,
                                credential=DefaultAzureCredential()) as client:
        sender = client.get_queue_sender("myqueue")
        async with sender:
            await sender.send_messages(ServiceBusMessage("Hello"))
            mb = await sender.create_message_batch()      # batas ukuran aman
            for i in range(10):
                try: mb.add_message(ServiceBusMessage(f"m{i}"))
                except ValueError: break                  # penuh → kirim, buat baru
            await sender.send_messages(mb)

        async with client.get_queue_receiver("myqueue", max_wait_time=5) as rx:
            for msg in await rx.receive_messages(max_message_count=1):
                try:
                    ...; await rx.complete_message(msg)
                except TransientError:
                    await rx.abandon_message(msg)          # lock dilepas, dicoba lagi
                except PermanentError:
                    await rx.dead_letter_message(msg, reason="ProcessingFailed",
                                                 error_description="...")
asyncio.run(main())
```

| Aksi | Efek |
|---|---|
| `complete_message` | hapus dari antrean (sukses) |
| `abandon_message` | lepas lock, retry segera |
| `dead_letter_message` | pindah ke DLQ |
| `defer_message` | sisihkan, terima via sequence number |

- Sesi/FIFO: `message.session_id = "order-123"`; terima `session_id="order-123"` atau
  `session_id=NEXT_AVAILABLE_SESSION`.
- Terjadwal: `seq = await sender.schedule_messages(msg, when)`; batal
  `await sender.cancel_scheduled_messages(seq)`.
- DLQ: `sub_queue=ServiceBusSubQueue.DEAD_LETTER`; baca `msg.dead_letter_reason`.
- Topik: `get_topic_sender(topic)` / `get_subscription_receiver(topic, sub)`.
- Selalu `max_wait_time` supaya tidak blokir selamanya; klien sync (`azure.servicebus`) hanya untuk
  skrip sederhana.

## .NET

```bash
dotnet add package Azure.Messaging.ServiceBus
dotnet add package Azure.Identity
```
```csharp
await using ServiceBusClient client = new(ns, new DefaultAzureCredential());   // singleton
ServiceBusSender sender = client.CreateSender("my-queue");
await sender.SendMessageAsync(new ServiceBusMessage("Hello"));

using ServiceBusMessageBatch batch = await sender.CreateMessageBatchAsync();
if (!batch.TryAddMessage(new ServiceBusMessage("m1")))
    throw new InvalidOperationException("m1 melebihi kapasitas batch");
await sender.SendMessagesAsync(batch);
```
```csharp
ServiceBusProcessor p = client.CreateProcessor("my-queue",
    new ServiceBusProcessorOptions { AutoCompleteMessages = false, MaxConcurrentCalls = 2 });
p.ProcessMessageAsync += async a => {
    try { await a.CompleteMessageAsync(a.Message); }
    catch (Exception ex) { Console.WriteLine(ex.Message); await a.AbandonMessageAsync(a.Message); } };
p.ProcessErrorAsync += a => { Console.WriteLine(a.ErrorSource); return Task.CompletedTask; };
await p.StartProcessingAsync();
```

- Settlement: `CompleteMessageAsync`, `AbandonMessageAsync`, `DeadLetterMessageAsync`,
  `DeferMessageAsync`; sesi `AcceptSessionAsync`/`AcceptNextSessionAsync` + `GetSessionStateAsync`.
- Transien: cek `ServiceBusException.Reason` (`IsTransient`), jangan telan exception.
- Port 5671/5672 diblokir → transport `AmqpWebSockets`; lock duration default 30 dtk.
- Urutan buang: sender/receiver/processor dulu, klien terakhir. Processor menangani renewal lock
  otomatis — pakai untuk kerja latar.
- Admin CRUD: `CreateQueueAsync`, `CreateTopicAsync`, `CreateSubscriptionAsync`, `DeleteQueueAsync`.
- ASP.NET Core DI: `AddServiceBusClientWithNamespace(ns)` + `AddAzureClients`.
