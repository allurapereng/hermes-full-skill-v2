---
name: pinecone-research
description: "Use when building agent RAG memory on Pinecone."
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [research, rag, pinecone, vector-store, long-term-memory, langchain]
triggers: ["pinecone agent memory", "rag with pinecone", "vector store for agent sessions", "namespace per session pinecone"]
dependencies: [pinecone, langchain-pinecone, langchain-openai]
metadata:
  hermes:
    category: research
---

# Pinecone Research — Agent RAG & Long-Term Memory

Pinecone sebagai backend retrieval-augmented generation (RAG) untuk percakapan agen:
menyimpan embedding, mengambil konteks relevan dari sesi lalu, dan membangun memori
jangka panjang. Untuk referensi umum Pinecone (manajemen index, CRUD, hybrid search)
pakai skill `mlops/pinecone`.

## When to use

- Membangun pipeline RAG agen dengan Pinecone sebagai vector store.
- Butuh memori persisten lintas sesi agen (namespace per sesi/user).
- Menggabungkan retrieval dengan tool use atau pemanggilan model.
- Prototipe semantic search di atas korpus percakapan internal.

**Bukan untuk:** referensi infrastruktur Pinecone umum tanpa integrasi agen
(`mlops/pinecone`); database relasional/OLTP; pencarian keyword murni; penyimpanan
dokumen sumber (itu tugas Zotero/Obsidian/object storage).

## Langkah kerja

1. **Pasang paket yang benar.** `pinecone-client` sudah **deprecated** (rilis terakhir
   6.0.0, 2025-02-21); SDK aktif adalah `pinecone` (11.1.0 per 2026-12-18, butuh
   Python ≥3.10). `langchain-pinecone` 0.3.0 butuh Python ≥3.11,<3.14.
   ```bash
   pip install -U pinecone langchain-pinecone langchain-openai
   export PINECONE_API_KEY="..."
   ```
2. **Buat index serverless (SDK v11 / API 2026-10).** `pc.indexes.create` menerima
   `schema` + `deployment`; `deployment_type: "managed"` berarti serverless.
   ```python
   from pinecone import Pinecone

   pc = Pinecone(api_key=os.environ["PINECONE_API_KEY"])
   if "agent-memory" not in [i.name for i in pc.indexes.list()]:
       pc.indexes.create(
           name="agent-memory",
           schema={"fields": {"memory": {"type": "dense_vector",
                                         "dimension": 1536, "metric": "cosine"}}},
           deployment={"deployment_type": "managed",
                       "cloud": "aws", "region": "us-east-1"},
       )
   ```
   Di SDK lama (≤10) bentuknya `pc.create_index(name=..., dimension=1536,
   metric="cosine", spec=ServerlessSpec(...))`. Di v11 `create_index(name, dimension,
   metric)` masih ada sebagai shim, tetapi `ServerlessSpec`/`spec=` adalah bentuk
   pra-v11 — cek `pinecone --version` dan halaman migrasi sebelum menyalin contoh lama.
3. **Bangun vector store** dengan embedding yang wajib diberikan:
   ```python
   from langchain_pinecone import PineconeVectorStore
   from langchain_openai import OpenAIEmbeddings

   vectorstore = PineconeVectorStore(
       index=pc.Index("agent-memory"),        # atau index_name="agent-memory"
       embedding=OpenAIEmbeddings(),
       namespace=f"session-{session_id}",
   )
   vectorstore.add_documents(docs)
   hits = vectorstore.similarity_search("apa yang dibahas kemarin?", k=5,
                                        namespace=f"session-{session_id}")
   ```
4. **Namespace untuk memori per sesi/user.** Query lintas sesi = jangan set namespace
   (default `""`), atau iterasi namespace yang relevan.
5. **Jaga biaya dan relevansi:** batch upsert 100–200 vektor, isi metadata (session,
   timestamp, topik) untuk filter, dan hapus namespace basi secara berkala.

## Contoh

```python
# filter metadata: hanya memori dari user tertentu
hits = vectorstore.similarity_search(
    "keputusan arsitektur", k=8,
    filter={"user_id": "u-42", "kind": "decision"},
)
```

```text
[pinecone-research] index agent-memory · 12.480 vektor · ns session-7f3 (128)
  query k=5 -> 5 hits, top score 0.81 (session-7f3, 2026-12-20)
```

## Edge case

- **`pip install pinecone-client` masih di jalur lama** → paket deprecated; kode
  `from pinecone import Pinecone` memang dari SDK baru, jadi samakan instalasi dan
  impor; jangan mencampur `pinecone-client` 6.x dengan contoh v11.
- **`spec=ServerlessSpec(...)` error/AttributeError** → SDK v11; pakai
  `pc.indexes.create(name=, schema=, deployment=)` atau turunkan versi SDK secara
  sadar dan catat di requirements.
- **Dimensi tidak cocok** → embedding 1536 vs index 1024 akan ditolak saat upsert;
  dimensi tidak bisa diubah setelah index dibuat.
- **Namespace dipakai untuk isolasi, bukan keamanan** → API key yang sama bisa membaca
  semua namespace; jangan klaim multi-tenant aman hanya karena namespace.
- **`PineconeVectorStore` tanpa `embedding`** → ValueError; embedding wajib.
- **Hasil berulang/identik** → biasanya karena namespace/query sama atau metadata
  filter salah; cek `namespace` sebelum menyimpulkan bug.
- **Kuota free tier berubah** → jangan hard-code angka kuota; cek halaman pricing.

## Guardrail

- JANGAN menaruh data pribadi/rahasia di metadata atau teks vektor tanpa dasar hukum;
  embedding bisa dibalik sebagian.
- JANGAN mencetak API key; baca dari environment.
- JANGAN menghapus namespace/index tanpa konfirmasi user.
- JANGAN mengklaim namespace = isolasi keamanan multi-tenant.

## Kriteria selesai

- Index ada dengan dimensi yang cocok dan query mengembalikan hit relevan.
- Versi SDK dan bentuk API yang dipakai dicatat (`pinecone` 11.x vs bentuk lama).
- Kebijakan retensi (namespace basi dihapus, batch upsert) disebut.

## Detail references

- `scripts/memory_manager.py` — helper memori per sesi.
- `scripts/rag_pipeline.py` — contoh pipeline RAG.

## Sumber

- https://pypi.org/project/pinecone-client/ — 6.0.0, ringkasan "Pinecone client
  (DEPRECATED)", rilis terakhir 2025-02-21.
- https://pypi.org/project/pinecone/ — 11.1.0 (2026-12-18), requires Python ≥3.10.
- https://sdk.pinecone.io/python/how-to/indexes/serverless.html — `pc.indexes.create`
  dengan `schema` + `deployment` (`deployment_type: "managed"`).
- https://sdk.pinecone.io/python/migration/v11-migration.html — peta `create_index` →
  `indexes.create` (dipindah sejak 10.0).
- https://pypi.org/project/langchain-pinecone/ — 0.3.0, Python ≥3.11,<3.14.
