---
name: nemo-curator
description: 'Use when curating LLM text data with NeMo Curator 1.x.'
vendor: impor
version: 1.2.0
author: kurasi-hermes
license: MIT
tags: [nemo-curator, data-curation, deduplication, filtering, pii, ray, gpu]
triggers:
  - "membersihkan data latih LLM: dedupe, filter kualitas, PII"
  - "butuh pipeline Ray/GPU untuk korpus besar"
  - "memigrasikan skrip NeMo Curator 0.x ke 1.x"
dependencies:
  - python 3.11-3.13, uv
  - nemo-curator 1.4.0 (per 2026-12-21)
  - GPU CUDA 12 (hanya untuk operasi GPU), Ray untuk dedup terdistribusi
metadata:
  hermes:
    category: mlops
---

# NeMo Curator - GPU-Accelerated Data Curation

NVIDIA's toolkit for preparing high-quality training data for LLMs.
**Versi kini 1.4.0** (dokumen 26.09; PyPI 1.4.0 per 2026-12-21) — pipeline-nya berbasis **stage + Ray**,
bukan API `DocumentDataset`/`ScoreFilter` top-level seperti 0.x.

## When to use

- Menyiapkan data latih dari web scrape (Common Crawl/JSONL/Parquet) dengan filter kualitas.
- Deduplikasi exact/fuzzy skala besar (MinHash+LSH) di GPU/Ray.
- Menghapus PII / blok konten berkualitas rendah sebelum SFT.
- Memigrasikan resep 0.x (`DocumentDataset`, `nemo_curator.filters`) ke 1.x.

Bukan untuk: pemrosesan data tabular non-teks (pakai pandas/Ray Data), pipeline training (lihat `mlops/training/trl-fine-tuning`), atau deduplikasi SQL sederhana.

## Langkah kerja

1. Siapkan Python 3.11–3.13 + `uv`; cek GPU (`nvidia-smi`) bila akan memakai modul CUDA.
2. Pasang NeMo Curator 1.4.0 dengan override dependensi `text_cuda12` (lihat bagian Installation).
3. Siapkan JSONL dengan field minimal `text` dan `id` di satu direktori.
4. Susun `Pipeline` 1.x: `JsonlReader` → `ScoreFilter(WordCountFilter(...))` → `JsonlWriter`; jalankan dan cek jumlah task.
5. Untuk dedupe, pakai `FuzzyDeduplicationWorkflow` + `TextDuplicatesRemovalWorkflow` dengan `RayClient`.
6. Baca hasil (`JsonlWriter`/metadata), bandingkan jumlah dokumen sebelum/sesudah, dan catat parameter (ngram/band/minhash).

## Installation

```bash
# 1.x: Python 3.11-3.13, uv
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env
uv venv && source .venv/bin/activate

# text_cuda12 butuh override (plain `pip install nemo-curator` tidak didukung untuk extra ini)
curl -O https://raw.githubusercontent.com/NVIDIA-NeMo/Curator/main/requirements/text_cuda12-overrides.txt
uv pip install \
  --override text_cuda12-overrides.txt \
  --torch-backend cu129 \
  --extra-index-url https://wheels.vllm.ai/0.22.0/cu129 \
  "nemo-curator[text_cuda12]"
```

## Quickstart 1.x (text filtering pipeline)

```python
from nemo_curator.pipeline import Pipeline
from nemo_curator.stages.text.io.reader import JsonlReader
from nemo_curator.stages.text.io.writer import JsonlWriter
from nemo_curator.stages.text.filters import ScoreFilter
from nemo_curator.stages.text.filters.heuristic import WordCountFilter, NonAlphaNumericFilter

pipeline = Pipeline(
    name="text_curation_pipeline",
    description="Basic text quality filtering pipeline",
)
pipeline.add_stage(
    JsonlReader(
        file_paths="~/nemo_curator/data/sample/",
        files_per_partition=4,
        fields=["text", "id"],
    )
)
pipeline.add_stage(
    ScoreFilter(
        filter_obj=WordCountFilter(min_words=50, max_words=100000),
        text_field="text",
        score_field="word_count",
    )
)
pipeline.add_stage(
    ScoreFilter(
        filter_obj=NonAlphaNumericFilter(max_non_alpha_numeric_to_text_ratio=0.25),
        text_field="text",
        score_field="non_alpha_score",
    )
)
pipeline.add_stage(JsonlWriter("~/nemo_curator/data/curated"))
results = pipeline.run()
print(f"Pipeline completed successfully! Processed {len(results) if results else 0} tasks.")
```

Jika mengunduh dataset/model dari Hugging Face, set `HF_TOKEN` untuk mengurangi rate limit.

## Deduplikasi fuzzy 1.x (MinHash + LSH)

```python
from nemo_curator.core.client import RayClient
from nemo_curator.stages.deduplication.fuzzy.workflow import FuzzyDeduplicationWorkflow
from nemo_curator.stages.text.deduplication.removal_workflow import TextDuplicatesRemovalWorkflow

ray_client = RayClient()
ray_client.start()

input_blocksize = "1GiB"   # harus sama untuk identifikasi dan removal
fuzzy_workflow = FuzzyDeduplicationWorkflow(
    input_path="input_data/",
    cache_path="./cache",
    output_path="./results",
    text_field="text",
    perform_removal=False,
    input_filetype="parquet",
    input_blocksize=input_blocksize,
    char_ngrams=24,
    num_bands=20,
    minhashes_per_band=13,
)
result = fuzzy_workflow.run()
# result.metadata: total_time, num_duplicates, minhash_time, lsh_time, ...

removal_workflow = TextDuplicatesRemovalWorkflow(
    input_path="input_data/",
    ids_to_remove_path="./results/FuzzyDuplicateIds",
    output_path="./deduplicated",
    input_filetype="parquet",
    input_blocksize=input_blocksize,
    id_field="_curator_dedup_id",
    duplicate_id_field="_curator_dedup_id",
    id_generator_path="./results/fuzzy_id_generator.json",
)
result = removal_workflow.run()
# result.metadata: total_time, num_duplicates_removed
```

Kebutuhan: Ray cluster dengan GPU (untuk fuzzy), ID dokumen stabil, dan `input_blocksize` yang sama di kedua tahap.
Di container: jalankan dengan `--gpus all` dan `source /opt/venv/env.sh`, kalau tidak muncul `CUDARuntimeError`.

## 0.x → 1.x: yang berubah

| 0.x (lama) | 1.x (sekarang) |
|---|---|
| `DocumentDataset.read_parquet(...)` | `JsonlReader`/`ParquetReader` sebagai stage pipeline |
| `nemo_curator.filters.*` | `nemo_curator.stages.text.filters.*` |
| `ScoreFilter(...)(dataset)` | `pipeline.add_stage(ScoreFilter(...)); pipeline.run()` |
| `FuzzyDuplicates(...)(dataset)` | `FuzzyDeduplicationWorkflow(...).run()` + removal workflow |
| `get_client(cluster_type="gpu")` | `RayClient()` dari `nemo_curator.core.client` |

Contoh 0.x di bawah dipertahankan sebagai referensi konsep, **bukan** untuk dijalankan apa adanya di 1.4.0:

```python
# LEGACY 0.x — hanya untuk memahami konsep; API sudah pindah ke stages/*.
from nemo_curator import ScoreFilter
from nemo_curator.datasets import DocumentDataset
from nemo_curator.filters import WordCountFilter, RepeatedLinesFilter

dataset = DocumentDataset.read_parquet("common_crawl/*.parquet")
pipeline = [
    WordCountFilter(min_words=100, max_words=50000),
    RepeatedLinesFilter(max_repeated_line_fraction=0.2),
]
for stage in pipeline:
    dataset = stage(dataset)
dataset.to_parquet("curated_common_crawl/")
```

## GPU acceleration

### GPU vs CPU performance (angka proyek, bukan diukur ulang di box ini)

| Operation | CPU (16 cores) | GPU (A100) | Speedup |
|-----------|----------------|------------|---------|
| Fuzzy dedup (8TB) | 120 hours | 7.5 hours | 16× |
| Exact dedup (1TB) | 8 hours | 0.5 hours | 16× |
| Quality filtering | 2 hours | 0.2 hours | 10× |

Klaim performa diambil dari dokumen proyek (README/paper); perlakukan sebagai klaim vendor sampai diukur di
korpus sendiri. 1.x tetap mendukung modul teks tanpa GPU; GPU hanya untuk operasi yang ditandai CUDA.

## Multi-modal curation (contoh 0.x — verifikasi API 1.x sebelum dipakai)

```python
from nemo_curator.image import AestheticFilter, NSFWFilter, CLIPEmbedder

aesthetic_filter = AestheticFilter(threshold=5.0)
filtered_images = aesthetic_filter(image_dataset)
nsfw_filter = NSFWFilter(threshold=0.9)
safe_images = nsfw_filter(filtered_images)
clip_embedder = CLIPEmbedder(model="openai/clip-vit-base-patch32")
image_embeddings = clip_embedder(safe_images)
```

Modul image/video/audio ada di repo, tetapi nama kelas dan pemanggilannya berubah di 1.x; cek
`https://docs.nvidia.com/nemo/curator/latest/` bagian multimodal sebelum menyalin.

## Common patterns

### Web scrape curation (Common Crawl)

- Filter kualitas: `WordCountFilter`, `RepeatedLinesFilter`, `SymbolToWordRatioFilter`, `UrlRatioFilter`.
- Bahasa: `LanguageIdentificationFilter(target_languages=["en"])`.
- Dedupe: exact lalu fuzzy (MinHash/LSH) — urutan ini menghemat biaya fuzzy.
- PII: redactor/classifier (modul berubah antar versi; cek docs).

### Distributed processing

```python
from nemo_curator.core.client import RayClient

ray_client = RayClient()
ray_client.start()
# ... pipeline/workflow ...
# ray_client.stop()  # saat selesai
```

## Performance benchmarks (dari dokumen proyek)

- **Fuzzy deduplication (8TB RedPajama v2)**: CPU (256 cores) 120 jam → GPU (8× A100) 7,5 jam, 16×.
- **Exact deduplication (1TB)**: CPU (64 cores) 8 jam → GPU (4× A100) 0,5 jam.
- **Quality filtering (100GB)**: CPU (32 cores) 2 jam → GPU (2× A100) 0,2 jam.

## Cost comparison (estimasi dokumen proyek)

| Pendekatan | Biaya/jam | Waktu 8TB | Total |
|---|---|---|---|
| CPU (10× c5.18xlarge) | $36 | 120 jam | $4.320 |
| GPU (2× p4d.24xlarge) | $65,54 | 7,5 jam | $491,55 |

Selisih ~89% menurut dokumen proyek; angka harga berubah — hitung ulang dengan harga region sendiri.

## Supported data formats

- **Input**: Parquet, JSONL, CSV
- **Output**: Parquet (recommended), JSONL
- **WebDataset**: TAR archives for multi-modal

## Pitfalls

- **API 0.x sudah tidak ada di 1.4.0.** `DocumentDataset`, `nemo_curator.filters`, `ScoreFilter` top-level, `get_client(cluster_type=...)` → pakai `nemo_curator.stages.*`, `Pipeline`, `RayClient`.
- **`text_cuda12` butuh override**: plain `pip install nemo-curator` / `uv pip install` tanpa `--override` tidak didukung; ikuti quickstart 1.4.0.
- **Python harus 3.11–3.13**; 3.10 atau 3.14 gagal di resolusi dependensi.
- **`input_blocksize` beda antara identifikasi dan removal** → ID tidak cocok, duplikat tidak terhapus.
- **Tanpa `--gpus all` di container** → `CUDARuntimeError`/`AttributeError: 'CUDARuntimeError' object has no attribute 'msg'`; aktifkan venv `/opt/venv/env.sh`.
- **Fuzzy butuh ID stabil**; kalau ID dibuat otomatis, pakai file `id_generator` yang sama untuk removal.
- **Contoh multimodal 0.x** bisa error di 1.x; jangan menganggapnya jalan tanpa cek docs.
- **Filter terlalu agresif** (min_words besar) membuang data valid; cek jumlah sebelum/sesudah per filter.

## Guardrail

- Jangan menjalankan pipeline pada data produksi tanpa salinan; `JsonlWriter` ke direktori baru, bukan menimpa input.
- Jangan mengklaim speedup 16× sebagai hasil sendiri tanpa mengukur di korpus dan GPU yang dipakai.
- Jangan memakai modul GPU di mesin tanpa CUDA 12 / compute capability ≥ 7.0.
- Catat versi `nemo-curator`, parameter dedupe, dan jumlah dokumen sebelum/sesudah di laporan.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Kriteria selesai

- [ ] `python -c "import nemo_curator; print(nemo_curator.__version__)"` menunjukkan 1.4.x.
- [ ] Pipeline quickstart mencetak `Pipeline completed successfully!` dengan jumlah task.
- [ ] `JsonlWriter` menghasilkan berkas di direktori output dan jumlah dokumen tercatat.
- [ ] Untuk dedupe: `num_duplicates` dan `num_duplicates_removed` dari metadata dilaporkan.
- [ ] Versi Python, CUDA, dan keberadaan GPU dicatat.

## References

- **[Filtering Guide](references/filtering.md)** - 30+ quality filters, heuristics
- **[Deduplication Guide](references/deduplication.md)** - Exact, fuzzy, semantic methods
- `references/data-curation-pipeline.md` — Data curation pipeline
- `references/quick-start.md` — Quick start

## Resources

- **GitHub**: https://github.com/NVIDIA-NeMo/Curator
- **Docs**: https://docs.nvidia.com/nemo/curator/latest/
- **Version**: 1.4.0 (26.09) per 2026-12-21 (0.x → 1.x = Ray/stage pipeline rewrite)
- **License**: Apache 2.0

## Sumber

- https://docs.nvidia.com/nemo/curator/get-started/text — quickstart 1.4.0, Python 3.11–3.13, `text_cuda12` override, API `Pipeline`/`JsonlReader`/`ScoreFilter`/`JsonlWriter`.
- https://docs.nvidia.com/nemo/curator/v26.09/curate-text/process-data/deduplication/fuzzy.md — `FuzzyDeduplicationWorkflow`, `TextDuplicatesRemovalWorkflow`, parameter MinHash/LSH, catatan `--gpus all`.
- https://pypi.org/project/nemo-curator — versi 1.4.0 (dicek 2026-12-21).
- https://docs.nvidia.com/nemo/curator/home/welcome — indeks versi: 1.4.0 (26.09), 1.3.0 (26.07), 1.2.0 (26.04).
