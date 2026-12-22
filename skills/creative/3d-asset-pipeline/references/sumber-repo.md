# Sumber repo — 3D

Diverifikasi lewat GitHub REST API pada **2026-12-07**. "Uji" = dijalankan di VPS ini.

| Repo | Bintang | Lisensi | Push terakhir | Fungsi | Uji |
|---|---:|---|---|---|---|
| mrdoob/three.js | 120.613 | MIT | 2026-12-07 | renderer/loader web (npm 0.187.0) | tidak (butuh browser) |
| mikedh/trimesh | 3.748 | MIT | 2026-12-02 | load/ekspor/analisis mesh, boolean, decimate | **ya** (5.2.2) |
| isl-org/Open3D | 14.303 | MIT (NOASSERTION di API) | 2026-12-02 | registrasi, rekonstruksi, point cloud | belum |
| blender/blender | 23.217 | GPL (NOASSERTION di API) | 2026-12-07 | modeling/render headless | belum (tidak terpasang) |
| donmccurdy/glTF-Transform | 2.127 | MIT | 2026-11-30 | optimize/validate glTF (CLI 4.5.1) | **ya** |
| KhronosGroup/glTF-Sample-Assets | 1.201 | campuran (per aset) | 2026-12-05 | aset uji resmi (DamagedHelmet dll.) | **ya** |
| google/draco | 7.581 | Apache-2.0 | 2026-12-02 | kompresi geometri | ya (via gltf-transform) |
| zeux/meshoptimizer | 9.208 | MIT | 2026-12-04 | kompresi mesh ringan (meshopt) | belum |
| f3d-app/f3d | 5.168 | BSD-3-Clause | 2026-12-07 | viewer 3D CLI + thumbnail | belum |
| assimp/assimp | 13.370 | BSD-3-Clause (NOASSERTION) | 2026-12-05 | impor 40+ format | belum |
| openscad/openscad | 10.829 | GPL-2.0 (NOASSERTION) | 2026-12-07 | CAD script parametrik | belum |
| microsoft/TRELLIS | 14.500 | MIT | 2026-10-27 | image/text → 3D (mesh, splat) | tidak (butuh GPU) |
| VAST-AI-Research/TripoSR | 7.617 | MIT | 2026-06-04 | image → mesh cepat | tidak (butuh GPU) |
| Tencent-Hunyuan/Hunyuan3D-2 | 15.698 | lihat LICENSE (NOASSERTION) | 2025-10-28 | image → mesh + tekstur | tidak (butuh GPU) |
| nerfstudio-project/gsplat | 6.023 | Apache-2.0 | 2026-12-03 | rasterizer Gaussian splat | tidak (CUDA) |
| graphdeco-inria/gaussian-splatting | 24.676 | lihat LICENSE (NOASSERTION) | 2025-10-17 | training splat resmi | tidak (CUDA) |

## Catatan lisensi

- **GPL** (Blender, OpenSCAD) mengikat kalau binary/kode didistribusikan. Memakai Blender untuk *membuat aset*
tidak membuat asetnya GPL, tapi mengirim build Blender ke klien membawa kewajiban GPL.
- **NOASSERTION** di API berarti file LICENSE ada tapi tidak dikenali GitHub — **baca LICENSE-nya** sebelum
  memakai untuk klien. Jangan menyebut "MIT" untuk repo yang tidak menyatakan MIT.
- Aset contoh Khronos punya lisensi per-aset (biasanya CC BY 4.0) — cantumkan atribusi kalau dipakai di publik.

## Kapan memilih apa

| Tugas | Pilihan | Alasan |
|---|---|---|
| periksa/konversi cepat | trimesh | Python murni, sudah terpasang, tidak butuh GUI |
| siapkan untuk web | gltf-transform | optimize + validate, terukur 2,82x lebih kecil |
| edit manual/UV/bake | Blender | butuh GUI/headless, paling lengkap |
| viewer/thumbnail headless | f3d | CLI, tapi belum terpasang di VPS |
| image → mesh | TripoSR (6 GB) / Hunyuan3D-2 (6–16 GB) / TRELLIS (16 GB) | sesuai VRAM yang tersedia |
| scene → splat | gsplat / gaussian-splatting | butuh CUDA |
