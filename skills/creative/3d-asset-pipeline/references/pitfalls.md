# Pitfalls

## Pitfalls

- **GEJALA** GLB hasil trimesh ditolak validator/loader. **OBAT** jalankan `gltf-transform optimize` setelah
  ekspor (terbukti menghapus warning bufferView), lalu `validate` sampai bersih.
- **GEJALA** hasil decimate jadi putih/hitam tanpa tekstur. **OBAT** decimate trimesh membuang material; pakai
  `gltf-transform simplify` atau Blender + bake, dan cek `inspect` sebelum kirim.
- **GEJALA** model terlihat 1000x terlalu besar/kecil di three.js. **OBAT** cek `bounds` dan satuan; glTF meter,
  Blender unit default bisa 1 m tapi scene bisa diskalakan.
- **GEJALA** `THREE.GLTFLoader: No DRACOLoader instance provided`. **OBAT** set `draco.setDecoderPath()` sebelum load.
- **GEJALA** model menghadap ke atas padahal harusnya ke depan. **OBAT** glTF Y-up vs Blender Z-up; rotasi -90° X
  saat ekspor (`export_yup=True`) atau di scene, dan verifikasi dengan bounds.
- **GEJALA** `validate` melaporkan `MESH_PRIMITIVE_GENERATED_TANGENT_SPACE`. **OBAT** bukan error: material
  memakai normal map tanpa atribut TANGENT. Biarkan runtime generate, atau bake tangent di Blender/gltf-transform
  (`tangents`) kalau target butuh normal map yang portabel.
- **GEJALA** `npx @gltf-transform/cli` lambat/butuh jaringan. **OBAT** `npm i -g @gltf-transform/cli` sekali,
  lalu panggil `gltf-transform` langsung (teruji: terpasang di `/usr/bin/gltf-transform`).
- **GEJALA** trimesh melempar `IndexError: list index out of range` di `_read_buffers` atau
  `No module named 'DracoPy'` saat memuat hasil optimize. **OBAT** ini GEJALA normal, bukan berkas rusak:
  trimesh tidak bisa membongkar `EXT_meshopt_compression`/`KHR_draco_mesh_compression` tanpa decoder.
  Baca/validasi dengan `gltf-transform inspect|validate`, atau ekspor varian `--compress false` bila
  hasilnya WAJIB dibaca Python. (terukur)
- **GEJALA** hasil `optimize` justru lebih besar dari asli. **OBAT** `optimize` default menggabung mesh
  (`join`); pada model berulang join menghapus pengulangan. Coba `--join false --simplify false` lalu
  bandingkan byte sebelum menyalahkan kompresi.
- **GEJALA** ingin mesh dari foto/prompt ("Blender MCP", "Kiri 3D") di VPS tanpa GPU. **OBAT** TRELLIS/
  Hunyuan3D/InstantMesh butuh NVIDIA 6–16 GB VRAM (BATAS di sini); `mcp-for-blender` (GPL-3.0) butuh
  Blender hidup yang juga tak ada. Tawarkan sumber CC0 (Poly Haven/Quaternius) atau API berbayar.
  Detail: skill `3d-design-arsenal` → `references/sumber-repo.md`.

