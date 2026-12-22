---
name: chroma
description: 'Use when building local RAG vector search with Chroma.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: mlops
---

# Chroma - Open-Source Embedding Database

The AI-native database for building LLM applications with memory.

## When to use Chroma

**Use Chroma when:**
- Building RAG (retrieval-augmented generation) applications
- Need local/self-hosted vector database
- Want open-source solution (Apache 2.0)
- Prototyping in notebooks
- Semantic search over documents
- Storing embeddings with metadata

**Metrics**:
- **24,300+ GitHub stars**
- **1,900+ forks**
- **v1.3.3** (stable, weekly releases)
- **Apache 2.0 license**

**Use alternatives instead**:
- **Pinecone**: Managed cloud, auto-scaling
- **FAISS**: Pure similarity search, no metadata
- **Weaviate**: Production ML-native database
- **Qdrant**: High performance, Rust-based

- Bukan untuk: pencarian teks penuh/BM25 → skill database (`software-development/postgres-readonly-queries`); indeks vektor tanpa server/metadata → `mlops/faiss`; vector DB terkelola → `mlops/pinecone`.

**Pemicu tambahan:**
- Repo sudah memakai `chromadb` dan muncul error dimensi embedding atau collection tidak ketemu.
- Butuh filter metadata (`where`) atau mengecek jumlah dokumen (`count()`) sebelum/sesudah impor.
- Perlu menjalankan Chroma sebagai server HTTP agar beberapa worker berbagi koleksi.

## Quick start

### Installation

```bash
# Python
pip install chromadb

# JavaScript/TypeScript
npm install chromadb @chroma-core/default-embed
```

### Basic usage (Python)

```python
import chromadb

# Create client
client = chromadb.Client()

# Create collection
collection = client.create_collection(name="my_collection")

# Add documents
collection.add(
    documents=["This is document 1", "This is document 2"],
    metadatas=[{"source": "doc1"}, {"source": "doc2"}],
    ids=["id1", "id2"]
)

# Query
results = collection.query(
    query_texts=["document about topic"],
    n_results=2
)

print(results)
```

## Persistent storage

```python
# Persist to disk
client = chromadb.PersistentClient(path="./chroma_db")

collection = client.create_collection("my_docs")
collection.add(documents=["Doc 1"], ids=["id1"])

# Data persisted automatically
# Reload later with same path
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_collection("my_docs")
```

## Embedding functions

### Default (Sentence Transformers)

```python
# Uses sentence-transformers by default
collection = client.create_collection("my_docs")
# Default model: all-MiniLM-L6-v2
```

### OpenAI

```python
from chromadb.utils import embedding_functions

openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key="your-key",
    model_name="text-embedding-3-small"
)

collection = client.create_collection(
    name="openai_docs",
    embedding_function=openai_ef
)
```

### HuggingFace

```python
huggingface_ef = embedding_functions.HuggingFaceEmbeddingFunction(
    api_key="your-key",
    model_name="sentence-transformers/all-mpnet-base-v2"
)

collection = client.create_collection(
    name="hf_docs",
    embedding_function=huggingface_ef
)
```

### Custom embedding function

```python
from chromadb import Documents, EmbeddingFunction, Embeddings

class MyEmbeddingFunction(EmbeddingFunction):
    def __call__(self, input: Documents) -> Embeddings:
        # Your embedding logic
        return embeddings

my_ef = MyEmbeddingFunction()
collection = client.create_collection(
    name="custom_docs",
    embedding_function=my_ef
)
```

## Metadata filtering

```python
# Exact match
results = collection.query(
    query_texts=["query"],
    where={"category": "tutorial"}
)

# Comparison operators
results = collection.query(
    query_texts=["query"],
    where={"page": {"$gt": 10}}  # $gt, $gte, $lt, $lte, $ne
)

# Logical operators
results = collection.query(
    query_texts=["query"],
    where={
        "$and": [
            {"category": "tutorial"},
            {"difficulty": {"$lte": 3}}
        ]
    }  # Also: $or
)

# Contains
results = collection.query(
    query_texts=["query"],
    where={"tags": {"$in": ["python", "ml"]}}
)
```

## LangChain integration

```python
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter

# Split documents
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000)
docs = text_splitter.split_documents(documents)

# Create Chroma vector store
vectorstore = Chroma.from_documents(
    documents=docs,
    embedding=OpenAIEmbeddings(),
    persist_directory="./chroma_db"
)

# Query
results = vectorstore.similarity_search("machine learning", k=3)

# As retriever
retriever = vectorstore.as_retriever(search_kwargs={"k": 5})
```

## LlamaIndex integration

```python
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.core import VectorStoreIndex, StorageContext
import chromadb

# Initialize Chroma
db = chromadb.PersistentClient(path="./chroma_db")
collection = db.get_or_create_collection("my_collection")

# Create vector store
vector_store = ChromaVectorStore(chroma_collection=collection)
storage_context = StorageContext.from_defaults(vector_store=vector_store)

# Create index
index = VectorStoreIndex.from_documents(
    documents,
    storage_context=storage_context
)

# Query
query_engine = index.as_query_engine()
response = query_engine.query("What is machine learning?")
```

## Server mode

```python
# Run Chroma server
# Terminal: chroma run --path ./chroma_db --port 8000

# Connect to server
import chromadb
from chromadb.config import Settings

client = chromadb.HttpClient(
    host="localhost",
    port=8000,
    settings=Settings(anonymized_telemetry=False)
)

# Use as normal
collection = client.get_or_create_collection("my_docs")
```

## Best practices

1. **Use persistent client** - Don't lose data on restart
2. **Add metadata** - Enables filtering and tracking
3. **Batch operations** - Add multiple docs at once
4. **Choose right embedding model** - Balance speed/quality
5. **Use filters** - Narrow search space
6. **Unique IDs** - Avoid collisions
7. **Regular backups** - Copy chroma_db directory
8. **Monitor collection size** - Scale up if needed
9. **Test embedding functions** - Ensure quality
10. **Use server mode for production** - Better for multi-user

## Performance

| Operation | Latency | Notes |
|-----------|---------|-------|
| Add 100 docs | ~1-3s | With embedding |
| Query (top 10) | ~50-200ms | Depends on collection size |
| Metadata filter | ~10-50ms | Fast with proper indexing |

## Resources

- **GitHub**: https://github.com/chroma-core/chroma ⭐ 24,300+
- **Docs**: https://docs.trychroma.com
- **Discord**: https://discord.gg/MMeYNTmh3x
- **Version**: 1.5.x (cek terbaru di PyPI)
- **License**: Apache 2.0

## Detail references
- `references/core-operations.md` — Core operations (batch, upsert, delete, collection config)
- `references/integration.md` — berkas pendukung skill ini

## Alur Kerja

1. **Pilih mode.** `PersistentClient(path=...)` untuk satu proses/satu VPS; `HttpClient(host, port)` untuk banyak worker; `Client()` ephemeral hanya untuk uji.
2. **Tetapkan embedding function sekali.** Buat satu objek `ef` di modul bersama; pakai di `create_collection` DAN `get_collection`.
3. **Impor idempoten.** `upsert(ids=..., documents=..., metadatas=...)`; id harus stabil (hash sumber + nomor chunk).
4. **Query.** `query(query_texts=[...], n_results=5, where={...})`; periksa `distances` dan `documents`, bukan hanya `ids`.
5. **Uji.** `count()` bertambah sesuai jumlah dokumen, query mengembalikan id yang diharapkan, `get(ids=[...])` mengembalikan metadata.

## Perintah

```bash
pip install chromadb
python -c "import chromadb; print(chromadb.__version__)"     # 1.5.x
chroma run --path ./chroma_db --port 8000                    # server HTTP
curl -s http://localhost:8000/api/v2/heartbeat               # cek hidup
```

```python
# smoke test 30 detik
import chromadb
c = chromadb.PersistentClient(path="./chroma_db")
col = c.get_or_create_collection("smoke")
col.upsert(ids=["a", "b"], documents=["alpha", "beta"],
           metadatas=[{"src": "t1"}, {"src": "t2"}])
print(col.count())                                             # harus 2
print(col.query(query_texts=["alpha"], n_results=1)["ids"])     # harus berisi 'a'
```

## Jebakan

- Model default (`all-MiniLM-L6-v2`/ONNX) diunduh saat pertama dipakai; mesin tanpa jaringan gagal di `add`. Sediakan `embedding_function=` eksplisit atau hangatkan cache lebih dulu.
- `get_collection(name)` tanpa `embedding_function` yang sama → error dimensi ("Collection expecting embedding with dimension of 384"). Simpan `ef` di satu modul.
- `ids` wajib string unik; batch berisi id duplikat ditolak. Untuk impor ulang pakai `upsert`, bukan `add`.
- Metadata hanya `str`/`int`/`float`/`bool`; list/dict ditolak.
- `where` pada field yang tidak ada memberi hasil kosong, bukan error — untuk filter substring pakai `where_document={"$contains": "..."}`.
- Jarak default `l2`; untuk cosine set `configuration={"hnsw": {"space": "cosine"}}` saat create (1.x), jangan di `get_collection`.
- `chroma run` memakai SQLite di `--path`; dua proses menulis path yang sama → `database is locked`.
- `delete(where={...})` dengan filter kosong ditolak; pakai `delete(ids=[...])` atau `where` eksplisit.

## Sumber

- https://docs.trychroma.com/docs/overview/introduction
- https://docs.trychroma.com/docs/collections/configure
- https://github.com/chroma-core/chroma
- https://pypi.org/project/chromadb/

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
