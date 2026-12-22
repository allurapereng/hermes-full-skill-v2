---
name: matplotlib
description: "Plot and save charts with Matplotlib."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [matplotlib, plotting, python, charts, visualization]
triggers:
  - membuat line/scatter/bar/histogram/heatmap atau multi-panel plot dengan Matplotlib
  - export gambar PNG/PDF/SVG atau mengatur DPI, layout, dan gaya sumbu
  - memperbaiki warning font, elemen tumpang tindih, atau figure yang tidak muncul di server
dependencies:
  - Python 3.9+ dan matplotlib
  - numpy (untuk data array), pandas opsional
  - matplotlib>=3.7 disarankan; backend Agg untuk server headless
metadata:
  hermes:
    category: software-development
    tags: [matplotlib, plotting, visualization]
    related_skills: [data-storytelling, sympy]
---

# Matplotlib — grafik, layout, dan ekspor yang andal

Gunakan **OO interface** (`fig, ax = plt.subplots()`) untuk hampir semua kasus.
Di server headless, set backend `Agg` sebelum `pyplot` diimpor, lalu
selalu `fig.savefig(...)` dan `plt.close(fig)`.

## When to use

- Membuat grafik line, scatter, bar, histogram, heatmap, contour, pie, atau 3D.
- Visualisasi ilmiah/statistik, multi-panel dengan subplots, atau animasi/interaktif sederhana.
- Mengekspor gambar ke PNG/PDF/SVG dengan ukuran, DPI, label, legend, dan layout yang terkontrol.
- Memperbaiki problem umum: font warning, label tumpang tindih, memori bocor, atau plot kosong di Jupyter/headless.

**Bukan untuk:** dashboard interaktif kompleks (pakai Plotly/Bokeh/Altair); rendering HTML report
(pakai notebook/slide tool); memilih cerita/insight dari data (pakai `data-storytelling`).

## Alur kerja

1. Pilih backend: `Agg` untuk file/headless; `module://matplotlib_inline.backend_inline` di Jupyter.
2. Buat `fig, axes = plt.subplots(...)` dengan `constrained_layout=True` sejak awal.
3. Plot di `ax` (bukan `plt.*`), beri label sumbu, judul, satuan, dan legend.
4. Kalibrasi ukuran: `figsize=(inches)` dan `dpi`; ukuran piksel = inci × dpi.
5. Simpan: `fig.savefig(path, dpi=300, bbox_inches='tight')`; tutup figure.
6. Verifikasi file ada dan tidak kosong; di Jupyter tampilkan dengan `fig`.

## Contoh

```python
import matplotlib
matplotlib.use("Agg")          # headless: harus sebelum import pyplot
import matplotlib.pyplot as plt
import numpy as np

fig, ax = plt.subplots(figsize=(10, 6), constrained_layout=True)
x = np.linspace(0, 2 * np.pi, 200)
ax.plot(x, np.sin(x), label="sin(x)")
ax.plot(x, np.cos(x), label="cos(x)", linestyle="--")
ax.set_xlabel("x (radian)")
ax.set_ylabel("nilai")
ax.set_title("Trigonometric Functions")
ax.legend()
ax.grid(True, alpha=0.3)
fig.savefig("plot.png", dpi=300, bbox_inches="tight")
plt.close(fig)
```

```python
# Multi-panel + kategori
fig, axes = plt.subplots(1, 2, figsize=(12, 4), constrained_layout=True)
axes[0].bar(["A", "B", "C"], [3, 7, 5], color="steelblue")
axes[0].set_title("Kategori")
axes[1].hist(np.random.default_rng(0).normal(size=1000), bins=30, color="seagreen")
axes[1].set_title("Distribusi")
fig.savefig("panel.pdf")       # PDF vektor untuk laporan
```

```python
# Heatmap dengan colormap perceptually uniform
import matplotlib.pyplot as plt
import numpy as np
data = np.random.default_rng(0).random((10, 10))
fig, ax = plt.subplots(figsize=(6, 5), constrained_layout=True)
im = ax.imshow(data, cmap="viridis", aspect="auto")
fig.colorbar(im, ax=ax, label="nilai")
fig.savefig("heatmap.png", dpi=200)
plt.close(fig)
```

## Perintah nyata

```bash
python -c "import matplotlib; print(matplotlib.__version__, matplotlib.get_backend())"
MPLBACKEND=Agg python plot.py
python -c "from PIL import Image; im=Image.open('plot.png'); print(im.size, im.mode)"
ls -lh plot.png plot.pdf

# Cek daftar style yang tersedia
python -c "import matplotlib.style as s; print(s.available)"
```

```python
# Gaya & siklus warna yang aman
plt.style.use("seaborn-v0_8-whitegrid")
# atau set rcParams lokal: plt.rc_context({"font.size": 11, "axes.titlesize": 14})
```

## Konsep inti

- **Figure** — kanvas utama; **Axes** — area plot (satu Figure bisa banyak Axes).
- **Artist** — semua yang terlihat (line, text, tick); **Axis** — sumbu dengan tick/label.
- `plt.*` memakai state machine global; `ax.*` eksplisit dan lebih aman untuk banyak figure.
- `constrained_layout=True` atau `fig.tight_layout()` mengatasi overlap; panggil **sebelum** `savefig`, jangan setelah `show()`.

## Jebakan

- **Backend terlalu lambat diimpor**: panggil `matplotlib.use("Agg")` sebelum `import matplotlib.pyplot`.
- **State confusion**: mencampur `plt.plot` dan `ax.plot` di banyak figure; gunakan OO interface.
- **Memori bocor**: figure yang tidak ditutup menumpuk; `plt.close(fig)` di loop (atau `plt.close("all")`).
- **Font warning** (glyph hilang): pasang font (mis. Noto Sans CJK untuk CJK) atau set `plt.rcParams["font.sans-serif"]`; jangan hanya menyembunyikan warning.
- **DPI vs figsize**: `figsize` dalam inci; `pixels = dpi * inches`. 10×6 inci @300 dpi = 3000×1800 px.
- **`bbox_inches='tight'` memotong label di luar area** jika dipanggil dengan `pad_inches=0`; beri margin.
- **Colormap rainbow/jet** tidak perceptually uniform; pakai `viridis`, `plasma`, `cividis`, atau `magma`.
- **Kategori string di sumbu numerik**: `ax.plot(["a","b"], ...)` bisa mengubah skala; gunakan `bar`/`scatter` atau plotting kategorikal eksplisit.
- **`plt.show()` di server** tidak menampilkan apa pun (dan bisa hang); simpan file, jangan andalkan show.
- **Tick terlalu padat**: `ax.tick_params(axis='x', rotation=45)` atau `MaxNLocator`.
- **Subplot tanpa `sharex/sharey`** membuat skala tidak sebanding.

## Verifikasi

- File keluaran ada, ukuran > 0, dan dimensi sesuai `figsize*dpi`.
- Render ulang dua kali; buka gambar untuk memastikan tidak ada label terpotong/overlap.
- Untuk PDF/SVG: cek teks tetap vektor (bukan raster) bila diminta.
- Jalankan skrip dengan `MPLBACKEND=Agg` dan exit code 0.

## Sumber

- https://matplotlib.org/stable/users/index.html
- https://matplotlib.org/stable/users/explain/quick_start.html
- https://matplotlib.org/stable/tutorials/index.html

## Referensi lokal

- `references/api_reference.md`, `references/plot_types.md`, `references/styling_guide.md`
- `references/common_issues.md`, `references/asli.md`
- `scripts/plot_template.py`, `scripts/style_configurator.py`
