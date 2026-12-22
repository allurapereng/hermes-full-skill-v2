---
name: qdrant
description: 'Use when RAG butuh vector DB dengan filter payload.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, qdrant, vector-db, rag, search]
triggers:
  - QdrantClient
  - create_payload_index
  - ScalarQuantization
  - query_points
dependencies:
  - python>=3.10
  - qdrant-client>=1.14
metadata:
  hermes:
    category: mlops
---

# Qdrant — vector DB untuk RAG dengan filter payload

Qdrant menyimpan point (vektor + payload JSON) dan mencari dengan filter di sisi server. Bisa jalan
sebagai satu berkas lokal (`path=`) untuk pengembangan atau sebagai server dengan sharding/replikasi.

## When to use

- RAG yang filternya penting: `tenant_id`, `source`, tanggal, atau kategori dokumen.
- Butuh sparse+dense atau multi-vektor per record (hybrid search/rerank).
- Perlu on-premise dengan data tetap di mesin sendiri, atau Qdrant Cloud bila tidak mau ops.
- Koleksi tumbuh ke jutaan vektor dan butuh kuantisasi untuk menahan RAM.

Bukan untuk: pencarian exact pada embedding statis satu berkas (pakai `faiss`), koleksi
dokumen kecil yang cukup dengan NumPy, atau full-text search murni (Qdrant bukan pengganti
Elasticsearch/Meilisearch).

## Langkah kerja

1. Pasang: `pip install qdrant-client` (koleksi 1.14+; cek `python3 -c "import qdrant_client; print(qdrant_client.__version__)"`).
2. Mulai lokal dulu: `client = QdrantClient(path="./qdrant-data")` — tanpa server, cocok untuk uji.
   Untuk produksi: `QdrantClient(url="http://localhost:6333", prefer_grpc=True, timeout=30)`.
3. Buat koleksi: `vectors_config=VectorParams(size=384, distance=Distance.COSINE)`. `size` wajib
   sama dengan dimensi embedding; `distance` harus cocok dengan cara embedding dinormalisasi.
4. Buat payload index **untuk setiap field yang dipakai di filter** sebelum data banyak:
   `create_payload_index(..., field_schema=PayloadSchemaType.KEYWORD/INTEGER/.../DATETIME)`.
5. Upsert batch (`client.upsert(collection_name=..., points=[PointStruct(id=..., vector=..., payload=...)]))`.
   Id harus int atau UUID; payload bebas JSON.
6. Cari dengan `client.query_points(collection_name=..., query=vector, query_filter=Filter(...), limit=10)`
   lalu baca `response.points`. API `search()` sudah digantikan `query_points` di client baru.
7. Bila RAM mahal: aktifkan `ScalarQuantization` (INT8, ~4× kompresi) dengan `rescore=True` agar
   hasil teratas dihitung ulang pada vektor asli. Ukur recall sebelum-sesudah.
8. Untuk koleksi >1M vektor: `on_disk_payload=True`, pertimbangkan sharding; ukur latensi
   sebelum menaikkan `hnsw_config.m/ef_construct`.

## Contoh

```python
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue,
    PayloadSchemaType, ScalarQuantization, ScalarQuantizationConfig, ScalarType,
)

client = QdrantClient(path="./qdrant-data")           # lokal tanpa server
client.create_collection(
    collection_name="docs",
    vectors_config=VectorParams(size=384, distance=Distance.COSINE),
    quantization_config=ScalarQuantization(
        scalar=ScalarQuantizationConfig(type=ScalarType.INT8, quantile=0.99, always_ram=True)
    ),
)
client.create_payload_index(collection_name="docs", field_name="tenant",
                            field_schema=PayloadSchemaType.KEYWORD)

client.upsert(collection_name="docs", points=[
    PointStruct(id=1, vector=[0.1] * 384, payload={"tenant": "acme", "text": "..."}),
])

res = client.query_points(
    collection_name="docs",
    query=[0.1] * 384,
    query_filter=Filter(must=[FieldCondition(key="tenant", match=MatchValue(value="acme"))]),
    limit=5,
)
for p in res.points:
    print(p.id, p.score, p.payload["text"])
```

Rescore kuantisasi lewat REST (body `params.quantization.rescore`):

```bash
curl -s localhost:6333/collections/docs/points/query -H 'Content-Type: application/json' \
  -d '{"query":[0.1,0.1],"params":{"quantization":{"rescore":true}},"limit":5,"with_payload":true}'
```

## Pitfalls

- **Filter lambat**: field yang difilter belum punya payload index. Buat index — Qdrant akan
  memindai seluruh payload bila tidak ada.
- **`query_points` vs `search`**: contoh lama memakai `search_params={"quantization": ...}` dan
  `client.search(...)`; di client baru pakai `query_points` dan `params=SearchParams(...)`
  (REST: `params.quantization.rescore`).
- **Dimensi salah**: `VectorParams(size=...)` harus persis dimensi model embedding; ganti model
  berarti buat koleksi baru dan re-embed, bukan mengubah `size` di tempat.
- **Distance tidak cocok**: `COSINE` untuk embedding ternormalisasi; `DOT` untuk model yang
  dilatih dengan inner product; `EUCLID` untuk jarak Euclidean. Salah pilih = skor tidak bermakna.
- **OOM**: aktifkan kuantisasi + `on_disk_payload=True`, atau `on_disk=True` pada vektor; jangan
  menaikkan `m`/`ef_construct` sebelum ukur latensi.
- **Id duplikat**: `upsert` menimpa point dengan id sama; `upload_points` batch besar jauh lebih
  cepat daripada satu per satu.
- **Mode lokal tidak untuk multi-proses**: `path=` mengunci berkas; satu proses saja. Untuk
  beberapa worker pakai server.

## Guardrail

- Jangan menghapus koleksi atau `delete_collection` tanpa snapshot/backup dan persetujuan.
- Jangan menaruh rahasia (token, PII) di payload tanpa enkripsi; payload bisa ikut terbaca di log.
- Jangan mengubah `size`/`distance` pada koleksi berisi data — buat koleksi baru lalu re-embed.
- Jangan mengklaim hemat memori dari kuantisasi tanpa angka recall; simpan pembanding tanpa kuantisasi.

## Verifikasi

- `client.count(collection_name="docs", exact=True)` sama dengan jumlah point yang diupsert.
- Filter `tenant=acme` mengembalikan hanya payload dengan tenant itu (uji juga tenant yang tidak ada → 0).
- Query yang sama 2× memberi id dan skor sama (tanpa kuantisasi nondeterministik).
- Bandingkan 20 query dengan/ tanpa kuantisasi: catat recall@10, bukan hanya "lebih hemat memori".

## Kriteria selesai

- [ ] `qdrant_client.__version__` dan versi server (bila ada) tercatat.
- [ ] Koleksi + payload index untuk semua field filter sudah dibuat.
- [ ] Satu query terfilter dan satu query tanpa hasil diuji.
- [ ] Kuantisasi (bila dipakai) disertai angka recall/latensi.

## Sumber

- https://qdrant.tech/documentation/manage-data/quantization.md — Scalar/Binary/TurboQuant, `rescore`.
- https://api.qdrant.tech/api-reference/collections/create-collection.md — `vectors.size`, `distance`, `hnsw_config`.
- https://qdrant.tech/documentation/manage-data/payload/ — payload index dan tipe field.
- https://qdrant.tech/documentation/ — dokumentasi utama dan quick start.

## Referensi

- `references/core-concepts.md`, `references/quick-start.md`, `references/rag-integration.md`
- `references/search-operations.md`, `references/multi-vector-support.md`
- `references/advanced-usage.md`, `references/troubleshooting.md`
