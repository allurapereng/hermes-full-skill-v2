# Cosmos DB NoSQL — py & java

Tiga sumber digabung: SDK python dasar, SDK java, dan pola **service layer produksi** (py).
Aturan yang berlaku di semua bahasa: sebut partition key eksplisit untuk point read/query,
query terparameter, dan `CosmosClient` dibuat **sekali** lalu dipakai ulang.

## Python — klien & CRUD

```bash
pip install azure-cosmos azure-identity     # produksi: RBAC, bukan key
```
```python
from azure.cosmos import CosmosClient
from azure.identity import DefaultAzureCredential
client = CosmosClient(url=os.environ["COSMOS_ENDPOINT"], credential=DefaultAzureCredential())
# Emulator lokal saja: credential=os.environ["COSMOS_KEY"] + connection_verify=False
db = client.get_database_client(os.environ["COSMOS_DATABASE"])
c = db.get_container_client(os.environ["COSMOS_CONTAINER"])
```
```python
c.create_item({"id": "1", "pk": "a"})
c.read_item(item="1", partition_key="a")        # point read, bukan query
c.replace_item(item="1", body={...})            # ganti utuh
c.upsert_item({...})                            # buat-atau-ganti
c.delete_item(item="1", partition_key="a")
c.query_items("SELECT * FROM c WHERE c.pk = @pk", parameters=[{"name": "@pk", "value": "a"}],
              partition_key="a")                # PARTITION_KEY=... untuk cross-partition (mahal)
c.read_all_items(partition_key="a")
```
- `query_items` selalu `@parameter`, jangan sambung string (injeksi + cache buruk).
- Hierarchical partition key (preview) & throughput: `create_container_if_not_exists(id, pk,
  offer_throughput=400)`, `get_throughput()`, `replace_throughput(600)`.
- Error: `CosmosResourceNotFoundError`, `CosmosAccessConditionFailedError` (412), 429 punya
  `retry_after` — biarkan retry policy bawaan bekerja.
- Async client (`azure.cosmos.aio`) untuk throughput tinggi; bungkus operasi blocking di FastAPI
  dengan `run_in_threadpool`.

## Java

```xml
<dependency><groupId>com.azure</groupId><artifactId>azure-cosmos</artifactId>
  <version>{reviewed_exact_version}</version></dependency>
<!-- atau impor azure-sdk-bom lalu tanpa <version> -->
```
```java
CosmosClient client = new CosmosClientBuilder()
    .endpoint(endpoint).key(key)
    .consistencyLevel(ConsistencyLevel.SESSION)
    .contentResponseOnWriteEnabled(true)          // balikan item saat tulis
    .directMode()                                  // latensi terendah (produksi)
    .buildClient();
```
```java
container.createItem(user).flatMap(r -> container.readItem(
        r.getItem().getId(), new PartitionKey(r.getItem().getId()), User.class));
container.upsertItem(user);
container.deleteItem(id, new PartitionKey(pk));
container.queryItems(new SqlQuerySpec("SELECT * FROM c WHERE c.pk = @pk",
    Arrays.asList(new SqlParameter("@pk", pk))), User.class);
```
`CosmosAsyncClient` untuk konkurensi tinggi (pola `Mono`/`Flux`). `preferredRegions(...)` untuk
geo-distribusi; 429 ditangani retry bawaan. Reuse klien satu aplikasi.

## Pola service layer produksi (py, dari cosmos-db-py)

Lapisan wajib: modul klien singleton → model Pydantic 5 tingkat (`Base`, `Create`, `Update`,
`Response`, `InDB` dengan `docType`) → service yang memetakan dokumen.

```python
def get_container():
    global _c
    if _c is None:
        _c = (CosmosClient(url=..., credential=DefaultAzureCredential())
              .get_database_client(db).get_container_client(cid))
    return _c

class ProjectService:
    def _use_cosmos(self) -> bool: return get_container() is not None
    async def get_by_id(self, pid, wid) -> Project | None:
        if not self._use_cosmos(): return None
        return self._doc_to_model(await get_document(pid, partition_key=wid))
```

- Nama konsisten: `_doc_to_model`, `_model_to_doc`, `_use_cosmos`; alias `Field(alias="camelCase")`.
- Degradasi anggun: return `None`/`[]` bila Cosmos mati; retry backoff untuk kegagalan transien;
  DI lewat `get_container()` supaya mudah di-mock.
- **Partition key tidak mengotorisasi tenant**: cek keanggotaan/role sebelum menerima workspace ID.

## Partition key

Kardinalitas tinggi, distribusi merata, sering dipakai di query. Satu nilai = satu partisi logis;
cross-partition hanya bila perlu. `upsert` bukan jaminan dedup operasi logis — ID stabil tetap
menimpa isi.
