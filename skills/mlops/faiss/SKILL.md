---
name: faiss
description: 'Use when cari vektor mirip pada miliaran embedding.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, faiss, vector-search, similarity, ann]
triggers:
  - faiss.IndexFlatIP
  - index_factory
  - nprobe
  - faiss.read_index
dependencies:
  - python>=3.10
  - faiss-cpu>=1.16
  - numpy>=1.25
metadata:
  hermes:
    category: mlops
---

# FAISS — similarity search untuk jutaan sampai miliaran vektor

Library C++/Python dari Meta untuk ANN: indeks datar (exact), IVF, HNSW, dan product quantization.
Tidak punya metadata/filter bawaan — filter dan penyimpanan id bisnis dilakukan di luar (array
`ids` atau DB).

## When to use

- Embedding 1 juta++ harus dicari top-k dengan latensi rendah di satu mesin.
- Butuh kontrol penuh atas memori/recall: pilih Flat vs IVF vs HNSW vs PQ.
- Embedding dihitung offline (batch), lalu dicari berulang tanpa server vektor.
- Butuh indeks yang bisa disimpan ke satu berkas dan dipindahkan antar-mesin.

Bukan untuk: filter metadata kaya atau koleksi yang terus berubah (pakai `qdrant`, `chroma`,
`pinecone`), pencarian teks/full-text, atau layanan terkelola tanpa ops.

## Langkah kerja

1. Pasang: `pip install faiss-cpu` (versi 1.16.1, Python >=3.10) atau `pip install faiss-gpu`
   untuk CUDA. Cek: `python3 -c "import faiss; print(faiss.__version__)"`.
2. Embedding harus `float32` dan kontigu: `vectors = np.ascontiguousarray(vectors, dtype="float32")`.
3. Normalisasi bila ingin cosine: `faiss.normalize_L2(vectors)` lalu pakai `IndexFlatIP`; jarak
   `L2` pada vektor ternormalisasi ekuivalen dengan cosine.
4. Pilih indeks lewat `faiss.index_factory(d, "...")` atau kelas langsung. Aturan praktis:
   `<100k` → `Flat`; `100k–10M` → `IVF<nlist>,Flat`; kualitas tinggi → `HNSW32,Flat`;
   memori ketat → `IVF<nlist>,PQ<M>x8` (atau `SQ8`).
5. Indeks IVF/PQ **wajib `train()` sebelum `add()`**; `Flat`/`HNSW` tidak perlu train.
6. Cari: `D, I = index.search(q, k)`; `I` berisi posisi internal, bukan id dokumen — simpan
   `ids = np.arange(n)` atau id bisnis di array sejajar.
7. Setelah `add`, cek `index.ntotal`; simpan dengan `faiss.write_index` dan muat dengan `read_index`.
8. Tuning recall: `index.nprobe` (IVF) atau `index.hnsw.efSearch` (HNSW). Ukur recall terhadap
   `IndexFlat` pada 100 query sebelum menyebut "cukup akurat".

## Contoh

```python
import faiss, numpy as np

d, nb = 256, 200_000
xb = np.random.random((nb, d)).astype("float32")
faiss.normalize_L2(xb)                      # cosine

quantizer = faiss.IndexFlatIP(d)
index = faiss.IndexIVFFlat(quantizer, d, 256, faiss.METRIC_INNER_PRODUCT)
index.train(xb); index.add(xb); index.nprobe = 16

ids = np.arange(nb, dtype="int64")          # id bisnis sejajar posisi internal
q = np.random.random((5, d)).astype("float32"); faiss.normalize_L2(q)
D, I = index.search(q, 10)
print(ids[I[0]], D[0])

faiss.write_index(index, "idx.ivf"); index = faiss.read_index("idx.ivf")
```

Factory + HNSW + PQ:

```python
flat = faiss.index_factory(d, "Flat", faiss.METRIC_INNER_PRODUCT)
hnsw = faiss.index_factory(d, "HNSW32,Flat", faiss.METRIC_INNER_PRODUCT)   # tanpa train
ivfpq = faiss.index_factory(d, "IVF256,PQ32x8")                            # train wajib
ivfpq.train(xb); ivfpq.add(xb)
hnsw.hnsw.efSearch = 64
```

GPU:

```python
res = faiss.StandardGpuResources()
gpu_index = faiss.index_cpu_to_gpu(res, 0, faiss.read_index("idx.ivf"))
D, I = gpu_index.search(q, 10)
# banyak GPU: faiss.index_cpu_to_all_gpus(cpu_index)
```

## Pitfalls

- **"Index not trained"**: memanggil `add()` pada `IndexIVF*`/`IndexPQ` sebelum `train()`.
  Train butuh jumlah vektor ≥ `nlist` (idealnya puluhan× `nlist`); kalau tidak, galat atau
  kualitas hancur.
- **Cosine salah**: `IndexFlatL2` pada vektor yang belum dinormalisasi bukan cosine. Normalisasi
  dulu atau pakai `METRIC_INNER_PRODUCT`.
- **`I` bukan id dokumen**: indeks mengembalikan posisi internal. Setelah `remove_ids`, posisi
  bergeser — pakai `IndexIDMap2` (`faiss.index_factory(d, "IDMap2,HNSW32,Flat")`, lalu
  `add_with_ids(x, ids)`) bila id harus stabil.
- **Memori meledak**: `Flat` = 4 × d byte per vektor (1M × 768d ≈ 3 GB). Baru setelah itu
  pertimbangkan PQ/SQ8 dan ukur recall.
- **`nprobe` terlalu kecil** = recall rendah; terlalu besar = latensi Flat. Ukur di data nyata,
  jangan menebak dari artikel.
- **Menyimpan setelah `remove_ids`**: berkas tetap besar karena ruang tak diklaim ulang; rebuild
  indeks bila ukuran penting.
- **GPU dan CPU tidak selalu cocok**: `index_cpu_to_gpu` memerlukan `faiss-gpu` yang cocok dengan
  CUDA; error "no kernel image" = wheel CUDA salah, bukan bug kode.

## Verifikasi

- `index.ntotal == nb` setelah `add`; `index.is_trained` True untuk IVF/PQ.
- Bandingkan 100 query terhadap `IndexFlatIP`: hitung recall@10, catat angkanya.
- Simpan lalu muat ulang indeks: hasil `search` untuk query sama harus identik.
- Kasus salah: `add` sebelum `train` harus melempar error, bukan mengembalikan hasil kosong.

## Kriteria selesai

- [ ] `faiss.__version__` tercatat; `dtype` vektor `float32`.
- [ ] `ntotal` sesuai jumlah vektor yang dimasukkan.
- [ ] Recall@k diukur terhadap baseline exact (bukan klaim "cepat dan akurat").
- [ ] Berkas indeks tersimpan dan bisa dimuat ulang di proses baru.

## Sumber

- https://pypi.org/project/faiss-cpu — faiss-cpu 1.16.1, Python >=3.10, numpy>=1.25.
- https://github.com/facebookresearch/faiss/wiki/The-index-factory — string `index_factory`, `OPQ`, `IVF`, `PQ`, `Refine`.
- https://github.com/facebookresearch/faiss/wiki/Faiss-on-the-GPU — `StandardGpuResources`, multi-GPU.
- https://github.com/facebookresearch/faiss/wiki/Faiss-indexes — perbandingan tipe indeks.

## Referensi

- `references/index_types.md`
