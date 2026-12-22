# Image-to-3D dan Gaussian splatting

**Status jujur: tidak ada GPU di VPS ini (`nvidia-smi` tidak ada).** Semua perintah di bawah berasal dari
README repo (diverifikasi 2026-12-07) dan **belum dijalankan di sini**. Jangan melaporkan hasil 3D dari model
ini sebagai "sudah jadi" sebelum benar-benar dijalankan di mesin ber-GPU.

## 1. TripoSR — paling ringan (≈6 GB VRAM)

Sumber: `VAST-AI-Research/TripoSR` (MIT). README menyebut <0,5 detik per gambar di A100.

```bash
git clone --depth 1 https://github.com/VAST-AI-Research/TripoSR
cd TripoSR
pip install -r requirements.txt
python run.py examples/chair.png --output-dir output/
```

Jebakan dari README: `AttributeError: module 'torchmcubes_module' has no attribute 'mcubes_cuda'` —
artinya ekstensi CUDA `torchmcubes` tidak ter-build untuk arsitektur GPU/CUDA yang dipakai. Build ulang
atau pakai environment resmi repo.

## 2. Hunyuan3D-2 — shape + tekstur (6 GB / 16 GB)

Sumber: `Tencent-Hunyuan/Hunyuan3D-2`. README: 6 GB VRAM untuk shape, 16 GB untuk shape+texture total.

```bash
pip install -r requirements.txt && pip install -e .
python3 gradio_app.py --model_path tencent/Hunyuan3D-2mini \
  --subfolder hunyuan3d-dit-v2-mini --texgen_model_path tencent/Hunyuan3D-2 --low_vram_mode
```

`--low_vram_mode` ada khusus untuk GPU kecil; tanpa itu, 16 GB adalah batas praktis.

## 3. TRELLIS — kualitas tinggi (≥16 GB)

Sumber: `microsoft/TRELLIS` (MIT). README: NVIDIA ≥16 GB, CUDA 11.8 atau 12.2, Python ≥3.8, disarankan
conda; `flash-attn` default, GPU yang tidak mendukungnya pakai `ATTN_BACKEND=xformers`.

```bash
. ./setup.sh --new-env --basic --xformers --flash-attn --diffoctreerast --spconv --mipgaussian --kaolin --nvdiffrast
python example.py --input_image assets/example_image/T.png --output_dir output
```

Instalasi berat (submodule CUDA dikompilasi). Jangan menjanjikan waktu selesai sebelum `setup.sh` benar-benar
lolos di mesin target.

## 4. Gaussian splatting

- `nerfstudio-project/gsplat` (Apache-2.0) — rasterizer/library, biasanya lewat nerfstudio.
- `graphdeco-inria/gaussian-splatting` — implementasi training resmi: `python train.py -s <scene> -m <out>`.

Hasil splat bukan mesh; untuk dipakai di web butuh viewer khusus (mis. `antimatter15/splat`) dan file `.ply`
besar. Konversi ke mesh hanya lewat ekstraksi permukaan dan hasilnya kasar — sebutkan itu di laporan.

## Gerbang sebelum menawarkan jalur ini

1. `nvidia-smi` menunjukkan GPU dengan VRAM cukup; kalau tidak, tawarkan sewa GPU/CPU-only alternatif.
2. Hitung unduhan model + bobot (GB) dan waktu, bukan hanya "bisa".
3. Hasil image-to-3D selalu **perlu inspeksi**: watertight, jumlah face, tekstur, orientasi. Model generatif
   sering menghasilkan mesh non-manifold.
4. Lisensi model (MIT/Apache/Tencent community license) dicek sebelum dipakai komersial.
