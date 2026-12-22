# Alat 3D yang jalan di VPS tanpa GPU (status uji 2026-12-07)

Semua yang berlabel **teruji** sudah dijalankan di VPS ini pada aset nyata
(`/tmp/soccer-repo/game/soldier.glb`, 2.160.468 B). Yang berlabel **BATAS** butuh CUDA.

## Tanpa GPU — bisa dipasang & dipakai sekarang

| Alat | Pasang | Fungsi | Bukti uji |
|---|---|---|---|
| `@gltf-transform/cli` 4.5.1 | `npm i -g @gltf-transform/cli` (3 dtk) | optimize, validate, inspect, draco, meshopt, webp, simplify, dedup, weld, uvw | soldier.glb → 566 KB (3,82x), `validate` 0 error |
| `gltfpack` 1.3 (meshoptimizer) | `npm i -g gltfpack` | kompresi meshopt satu perintah | `gltfpack -cc` → 829.764 B (2,60x) |
| `trimesh` 5.2.2 | sudah di `/root/hermes3d/venv` | load, ukur, decimate, boolean, export | load soldier.glb (11.376 segitiga) |
| three.js + Chrome headless | npm + `/opt/google/chrome/chrome` | render PBR/HDRI (SwiftShader) | resep di skill `illustration-3d-master` |
| Pillow 13.0.0 | sudah ada | tekstur/decal prosedural 2D | — |
| Wiro/Seedream | `skills/creative/wiro-seedream/scripts/wiro_image.py` + `/root/.secrets/wiro.key` | **tekstur** & ilustrasi (bukan mesh) | API aktif |
| Leonardo | `/root/leonardo/leo.py` + `/root/.secrets/leonardo.key` | idem | cek `leo.py --cek` dulu |

Fokus *tanpa GPU*: **sumber aset → optimasi GLB → validasi → render web**. Membuat mesh dari
foto/prompt BUTUH GPU (lihat bawah).

## BATAS — butuh NVIDIA/CUDA (jangan dijanjikan di VPS ini)

| Model | Butuh | Perintah inti |
|---|---|---|
| microsoft/TRELLIS | NVIDIA ≥16 GB, CUDA 11.8/12.2 | `example.py` / `app.py` (repo) |
| Tencent-Hunyuan/Hunyuan3D-2 | 6 GB (shape 2.0) / 16–29 GB (shape+texture) | `python3 gradio_app.py ... --low_vram_mode` |
| TencentARC/InstantMesh | CUDA, torch 2.1.0 (asli), nvdiffrast | `python run.py configs/instant-mesh-large.yaml` |
| VAST-AI-Research/TripoSR | ~6 GB VRAM | `python run.py examples/chair.png --output-dir output/` |
| gaussian-splatting / gsplat | CUDA (training) | `train.py -s <scene> -m <out>` |

Alternatif saat butuh mesh dari gambar & tak ada GPU:
1. **Sumber aset CC0** (Poly Haven/Quaternius) lalu edit dengan trimesh/gltf-transform.
2. **API berbayar** (Wiro/Leonardo untuk tekstur/gambar; Meshy/Tripo untuk mesh dari prompt — berbayar).
3. **Blender manual** (jika Blender dipasang) — bukan otomatis, bukan headless-MCP tanpa Blender.

## Jebakan alat CPU (terukur)

- **trimesh tidak membaca GLB ber-Draco/meshopt.** `IndexError` di `_read_buffers` atau
  `No module named 'DracoPy'`. Obat: baca dengan `gltf-transform inspect|validate`, atau pakai
  varian `--compress false`.
- **`optimize` default menggabung mesh (`join`)** — pada model berulang bisa MENAMBAH byte.
  Matikan: `--join false --simplify false` lalu bandingkan.
- **Optimasi default memperbaiki error export lama** (byteStride pada skin/animasi) — jadi hasil
  bisa lebih valid dari input. Jangan heran kalau input error → output 0 error.
