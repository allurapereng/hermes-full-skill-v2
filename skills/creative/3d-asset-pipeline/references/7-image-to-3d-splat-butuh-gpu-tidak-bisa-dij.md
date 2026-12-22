## 7. Image-to-3D & splat (butuh GPU — tidak bisa dijalankan di VPS ini)

| Model | Kebutuhan | Perintah inti |
|---|---|---|
| microsoft/TRELLIS | NVIDIA ≥16 GB, CUDA 11.8/12.2, Python ≥3.8 | repo menyediakan `example.py` + `app.py` |
| VAST-AI-Research/TripoSR | ±6 GB VRAM untuk 1 gambar | `python run.py examples/chair.png --output-dir output/` |
| Tencent-Hunyuan/Hunyuan3D-2 | 6 GB shape, 16 GB shape+texture | `python3 gradio_app.py --model_path tencent/Hunyuan3D-2mini ... --low_vram_mode` |
| nerfstudio-project/gsplat | CUDA (training splat) | library rasterizer, dipakai lewat nerfstudio |
| graphdeco-inria/gaussian-splatting | CUDA (training resmi) | `train.py -s <scene> -m <out>` |

Di VPS ini **tidak ada GPU**, jadi jalur ini hanya boleh ditawarkan sebagai rencana + biaya, bukan hasil.
Detail di `references/image-to-3d.md`.

