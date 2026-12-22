---
name: scanpy
description: 'Use when analyzing single-cell RNA-seq with Scanpy.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Scanpy

## When to use

- Menganalisis data scRNA-seq dalam format `.h5ad`, 10X (`matrix.mtx` + barcodes/features, atau `.h5`), atau CSV: QC, normalisasi, HVG, PCA, clustering, UMAP.
- Perlu anotasi tipe sel berbasis marker gene, atau trajectory inference/pseudotime, dan plot siap publikasi.
- Ingin skrip analisis yang reproducible dari template, dengan `random_state` dan hasil antara tersimpan.
- Bukan untuk: data bulk RNA-seq/DESeq2, atau integrasi multi-batch besar (pakai `scvi-tools` / Harmony di luar skill ini).

## Alur kerja

1. Muat data dan periksa bentuk: `adata.shape`, `adata.var_names[:5]`, apakah `X` masih hitungan mentah.
2. **Preserve counts**: `adata.layers["counts"] = adata.X.copy()` sebelum normalisasi. `.raw` di sini menyimpan ekspresi log-normalized, bukan count mentah.
3. Hitung QC: `sc.pp.calculate_qc_metrics(adata, qc_vars=["mt"], percent_top=None, log1p=False, inplace=True)`; plot violin `n_genes_by_counts`, `total_counts`, `pct_counts_mt`.
4. Filter dengan ambang yang disesuaikan kualitas dataset — bukan angka default buta. Rentang lazim: `min_genes` 200–500, `min_cells` 3–10, `pct_counts_mt` 5–20%.
5. Simpan data mentah terfilter (`.layers["counts"]`), lalu normalisasi: `sc.pp.normalize_total(adata, target_sum=1e4)`, `sc.pp.log1p(adata)`, simpan `adata.raw = adata`.
6. Pilih HVG `sc.pp.highly_variable_genes(adata, n_top_genes=2000-3000, subset=True)`; batasi `min_mean`/`max_mean`/`min_disp` bila perlu.
7. Scale (`max_value=10`), PCA (`n_comps`), cek `variance_ratio` untuk memilih `n_pcs`.
8. Bangun neighbor graph (`n_neighbors` 10–30) + Leiden (`resolution` 0.4–1.2). Coba beberapa resolusi; jangan puas satu.
9. UMAP (`sc.tl.umap`), marker (`sc.tl.rank_genes_groups(..., method="wilcoxon")`), lalu anotasi dengan >1 marker gene per tipe sel.
10. Plot ekspresi gen pakai `use_raw=True` bila ingin snapshot log-normalized; simpan hasil antara (`adata.write_h5ad`) di tiap tahap panjang.

## Perintah kunci

```bash
# QC awal dari berkas h5ad/10X
python3 scripts/qc_analysis.py data/raw.h5ad --output qc_out.h5ad
# skrip QC memakai default: mt_threshold=5, min_genes=200, min_cells=3
```

```python
import scanpy as sc
import pandas as pd
import numpy as np

sc.settings.verbosity = 3
sc.settings.set_figure_params(dpi=80, facecolor='white')
sc.settings.figdir = './figures/'

# From 10X Genomics
adata = sc.read_10x_mtx('path/to/data/')
adata = sc.read_10x_h5('path/to/data.h5')
# From h5ad / CSV
adata = sc.read_h5ad('path/to/data.h5ad')
adata = sc.read_csv('path/to/data.csv')

adata.X          # Expression matrix (cells x genes)
adata.obs        # Cell metadata
adata.var        # Gene metadata
adata.uns        # Unstructured annotations
adata.obsm       # Multi-dimensional cell data (PCA, UMAP)
adata.raw        # Snapshot of X/var; contents depend on assignment time
adata.obs_names, adata.var_names
```

```python
# pipeline ringkas dari template
# salin assets/analysis_template.py lalu sesuaikan path & parameter
sc.pp.filter_cells(adata, min_genes=200)
sc.pp.filter_genes(adata, min_cells=3)
adata.layers["counts"] = adata.X.copy()
sc.pp.normalize_total(adata, target_sum=1e4)
sc.pp.log1p(adata)
sc.pp.highly_variable_genes(adata, n_top_genes=2000)
adata.raw = adata
sc.pp.scale(adata, max_value=10)
sc.tl.pca(adata, svd_solver='arpack')
sc.pp.neighbors(adata, n_neighbors=10, n_pcs=30)
sc.tl.leiden(adata, resolution=0.5)
sc.tl.umap(adata)
adata.write_h5ad("processed.h5ad")
```

## Jebakan

- **Lupa `layers["counts"]`** sebelum normalisasi membuat count mentah hilang; DE/pseduobulk berikutnya salah. `.raw` bukan pengganti count mentah.
- **Ambang QC default** bisa membuang tipe sel langka atau menyisakan sel mati; lihat violin plot dulu.
- **Leiden > Louvain** (lebih efisien dan lebih stabil), tapi tetap sebutkan `random_state`/`flavor` agar reproducible.
- **Satu resolusi saja** sering menyembunyikan sub-klaster; bandingkan minimal 3 resolusi.
- **Anotasi satu marker** rapuh (banyak gen marker tumpang tindih); validasi dengan panel minimal 3 gen.
- **`use_raw=True`** menampilkan snapshot saat `.raw` di-set (di sini log-normalized), bukan nilai `X` terkini setelah scale/subset.
- **PCA variance ratio** harus dicek sebelum memilih `n_pcs`; 30 bukan angka keramat.
- **Simpan hasil antara**: pipeline panjang gagal di tengah tanpa checkpoint berarti ulang dari awal.
- Level verbosity tinggi bisa membanjiri log; `sc.settings.verbosity = 1` untuk batch.

## Verifikasi

- Jalankan `python3 scripts/qc_analysis.py <file>.h5ad --output qc_out.h5ad`; cek exit 0 dan berkas keluaran >0 byte.
- Cek `adata.shape` sebelum/sesudah filter masuk akal dan `adata.layers` memuat `counts`.
- Jalankan ulang dengan `random_state` sama: jumlah cluster dan UMAP identik.
- Uji satu masukan salah (path tidak ada) — harus error jelas, bukan menghasilkan AnnData kosong.
- Catatan: `scanpy` belum terpasang di lingkungan ini (`ModuleNotFoundError`); pasang dulu `pip install scanpy` sebelum menjalankan verifikasi nyata.

## Sumber

- https://scanpy.readthedocs.io/en/stable/
- https://scanpy-tutorials.readthedocs.io/en/latest/pbmc3k.html
- https://www.sc-best-practices.org/
- https://anndata.readthedocs.io/en/latest/
