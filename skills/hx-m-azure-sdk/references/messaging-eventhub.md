# Event Hubs — streaming (py & java)

Event Hubs = pipa partisi berurutan. Produksi: `EventProcessorClient`/checkpoint store, bukan
receive manual. Checkpoint setelah pemrosesan **durable**; replay tetap mungkin → konsumen idempoten.

## Python

```bash
pip install azure-eventhub azure-identity
pip install azure-eventhub-checkpointstoreblob        # checkpoint (sync)
pip install azure-eventhub-checkpointstoreblob-aio    # varian async
```
```python
from azure.eventhub import EventHubProducerClient, EventHubConsumerClient, EventData
from azure.identity import DefaultAzureCredential

producer = EventHubProducerClient(fully_qualified_namespace=ns, eventhub_name=name,
                                  credential=DefaultAzureCredential())
with producer:
    batch = producer.create_batch()            # create_batch(partition_id="0") / (partition_key="user-1")
    for i in range(10):
        try: batch.add(EventData(f"Event {i}"))
        except ValueError:                     # batch penuh → kirim, buat baru
            producer.send_batch(batch); batch = producer.create_batch(); batch.add(EventData(f"Event {i}"))
    producer.send_batch(batch)
```
```python
def on_event(ctx, event):
    print(ctx.partition_id, event.body_as_str()); ctx.update_checkpoint(event)

with EventHubConsumerClient(fully_qualified_namespace=ns, eventhub_name=name,
        consumer_group="$Default", credential=cred) as consumer:
    consumer.receive(on_event=on_event, starting_position="-1")   # "-1" = awal stream
```
- Properti event: `event.properties` (set saat kirim, baca saat terima).
- Metadata: `get_eventhub_properties()`, `get_partition_properties(pid)`.
- Async client untuk throughput tinggi; pakai `with`/`async with` supaya resource bersih.
- Consumer group terpisah per aplikasi; checkpoint store Blob untuk produksi.

## Java

```xml
<dependency><groupId>com.azure</groupId><artifactId>azure-messaging-eventhubs</artifactId>
  <version>5.19.0</version></dependency>
<dependency><groupId>com.azure</groupId><artifactId>azure-messaging-eventhubs-checkpointstore-blob</artifactId>
  <version>1.20.0</version></dependency>
```
```java
EventHubProducerClient producer = new EventHubClientBuilder()
    .fullyQualifiedNamespace("<ns>.servicebus.windows.net").eventHubName("<hub>")
    .credential(new DefaultAzureCredentialBuilder().build()).buildProducerClient();
// connection string: .connectionString(cs, "<hub>") atau .connectionString(csWithEntityPath)

EventDataBatch batch = producer.createBatch(
    new CreateBatchOptions().setPartitionKey("customer-123"));   // atau .setPartitionId("0")
if (!batch.tryAdd(new EventData("x"))) throw new IllegalArgumentException("Event too large");
producer.send(batch);
if (batch.getCount() > 0) producer.send(batch);
```
Produksi:
```java
EventProcessorClient processor = new EventProcessorClientBuilder()
    .connectionString(cs, "<hub>").consumerGroup("$Default")
    .checkpointStore(new BlobCheckpointStore(blobContainerAsyncClient))
    .processEvent(ctx -> { System.out.println(ctx.getEventData().getBodyAsString());
                           ctx.updateCheckpoint(); })
    .processError(ctx -> System.err.println(ctx.getThrowable().getMessage()))
    .buildEventProcessorClient();
processor.start();    // processor.stop() saat selesai
```
- `EventHubConsumerClient`/`buildConsumerClient` untuk baca sederhana; posisi
  `fromOffset/fromSequenceNumber/fromEnqueuedTime`.
- Partisi berurutan per partition key; jangan berharap urutan global.
- 429/transient: retry; tutup producer/consumer (`close()`/try-with-resources).
