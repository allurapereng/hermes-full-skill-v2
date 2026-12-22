---
name: weaviate
description: "Use when querying or importing Weaviate collections."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- weaviate
- vector-db
- rag
- search
triggers:
- inspeksi collection/schema Weaviate
- semantic/hybrid/keyword/ask query
- import CSV/JSON/PDF ke collection
dependencies:
- python3/uv
- WEAVIATE_URL
- WEAVIATE_API_KEY
metadata:
  hermes:
    category: software-development
---

# Weaviate

## When to Use

Gunakan skill ini untuk bekerja dengan data di koleksi Weaviate yang sudah ada (atau membuat koleksi baru untuk diisi).

- Melihat koleksi, schema, properti, dan distribusi data (`list_collections.py`, `get_collection.py`, `explore_collection.py`).
- Menjalankan pencarian semantic, hybrid, keyword, filter, atau Query Agent (`ask.py`) pada satu/beberapa koleksi.
- Mengimpor CSV, JSON, JSONL, atau PDF ke koleksi, atau membuat data contoh untuk koleksi kosong.

- Bukan untuk: instalasi/operasi cluster Weaviate, migrasi dari vector DB lain, atau membangun pipeline embedding/vectorizer di luar Weaviate; bukan juga untuk sekadar memanggil LLM tanpa data Weaviate (pakai SDK provider langsung).

## Alur kerja

1. Pastikan `WEAVIATE_URL` dan `WEAVIATE_API_KEY` tersedia di environment (jangan tulis di file repo).
2. Mulai dari daftar koleksi bila belum tahu isinya: `uv run scripts/list_collections.py`.
3. Ambil schema: `uv run scripts/get_collection.py --name "COLLECTION_NAME"`; catat properti dan nama vector.
4. Jelajahi distribusi nilai: `uv run scripts/explore_collection.py --name ...`.
5. Untuk impor file baru, koleksi harus ada dulu: `create_collection.py`, lalu `import.py`; minta konfirmasi sebelum menulis.
6. Pilih jenis pencarian: hybrid (default), semantic (konsep), keyword (token), fetch_filter (UUID/filter tepat), ask (jawaban + sitasi multi-koleksi).
7. Verifikasi: jumlah objek sesuai, properti yang diminta muncul, dan `--json` bisa diparse.

## Perintah kunci

```bash
uv run scripts/list_collections.py
uv run scripts/get_collection.py --name "COLLECTION_NAME"
uv run scripts/explore_collection.py --name "COLLECTION_NAME"
uv run scripts/hybrid_search.py --query "cara reset password" --collection "Docs" --limit 5
uv run scripts/semantic_search.py --query "environmental impact of urbanization" \
  --collection "Research" --distance 0.3 --json
uv run scripts/keyword_search.py --query "invoice" --collection "Docs"
uv run scripts/fetch_filter.py --collection "Docs" --id "<uuid>"
uv run scripts/ask.py --query "How do refunds work?" --collections "Docs,FAQ"
uv run scripts/import.py --collection "Docs" --file data.jsonl
```

## Aturan kerja

- `WEAVIATE_URL` - Your Weaviate Cloud cluster URL
- `WEAVIATE_API_KEY` - Your Weaviate API key
- [Semantic Search](references/semantic_search.md): Use for finding **conceptually similar content** regardless of exact wording. Best when the intent matters more than specific keywords.
- [Fetch and Filter](references/fetch_filter.md): Use to **retrieve specific objects by ID** or **strictly filtered subsets** of data. Best for precise data retrieval rather than search.
- [Import Data](references/import_data.md): **Use this when the user asks to import, load, or ingest a file (CSV, JSON, JSONL, PDF) into a collection.**
- [Create Example Data](references/example_data.md): Use to create example data for immediate use of other skills, if no data is available or user requests some toy data.
- Get AI-powered answers with source citations across multiple collections → `ask.py`
- Get raw objects from multiple collections → `query_search.py`
- General search → `hybrid_search.py` (default)
- Conceptual similarity → `semantic_search.py`
- Ranked token relevance → `keyword_search.py`; exact UUID → `fetch_filter.py --id`, exact property value → equality filter
- Search/schema/import scripts provide Markdown or JSON (`--json`).
- `example_data.py` emits progress and does not support `--json`.
- `WEAVIATE_URL not set` → Set the environment variable
- `Collection not found` → Use `list_collections.py` to see available collections
- `Authentication error` → Check API keys for both Weaviate and vectorizer providers

## Rujukan

- references/ask.md
- references/asli.md
- references/create_collection.md
- references/environment_requirements.md
- references/example_data.md
- references/explore_collection.md
- references/fetch_filter.md
- references/get_collection.md
- scripts/ask.py
- scripts/create_collection.py
- scripts/example_data.py
- scripts/explore_collection.py
- scripts/fetch_filter.py
- scripts/get_collection.py
- scripts/hybrid_search.py
- scripts/import.py

## Jebakan

- Nama koleksi dan properti case-sensitive; ambil dari `get_collection.py`, jangan dikira-kira.
- Koleksi harus sudah ada sebelum impor; `import.py` tidak membuat schema.
- `--json` didukung search/schema/import, tetapi tidak untuk `example_data.py`.
- Koleksi dengan named vector butuh `--target-vector`; tanpa itu hasil bisa kosong/error.
- `--distance` terlalu kecil menyaring semua hasil; mulai dari default lalu perketat.
- `fetch_filter.py` untuk UUID/filter tepat, bukan pencarian konsep; sebaliknya `semantic_search` tidak menjamin filter.
- Error auth bisa berasal dari API key Weaviate *atau* penyedia vectorizer; periksa keduanya.
- `example_data.py` menulis data: jangan jalankan di koleksi nyata tanpa `--allow-write` dan izin pengguna.

## Guardrail

- Jangan mencetak `WEAVIATE_API_KEY` atau kredensial vectorizer ke jawaban/log.
- Jangan menghapus koleksi atau objek tanpa persetujuan eksplisit; cek nama koleksi dua kali.
- Batasi `--limit` untuk query eksploratif agar tidak menarik seluruh koleksi.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan mengubah schema koleksi yang sedang dipakai aplikasi tanpa rencana migrasi.

## Kriteria selesai

- `list_collections.py`/`get_collection.py` berhasil dan schema yang relevan dicatat.
- Query mengembalikan objek dengan properti yang diharapkan; jumlah dan jarak/skor wajar.
- Impor (bila ada) melaporkan jumlah objek dan bisa diverifikasi lewat `explore_collection.py`/`fetch_filter.py`.
- Tidak ada kredensial di keluaran; tidak ada mutasi tanpa izin.

## Sumber

- https://docs.weaviate.io/weaviate/manage-collections/collection-operations
- https://docs.weaviate.io/weaviate/starter-guides/managing-collections
- https://docs.weaviate.io/weaviate/search/hybrid
- https://docs.weaviate.io/weaviate/manage-data/import
