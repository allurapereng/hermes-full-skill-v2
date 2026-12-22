# Pitfalls (GEJALA + OBAT)

## Pitfalls (GEJALA + OBAT)

- **GEJALA** trimesh gagal: `IndexError: list index out of range` di `_read_buffers` (atau
  `No module named 'DracoPy'`). **OBAT** ini bukan berkas rusak — trimesh tidak bisa membongkar
  `EXT_meshopt_compression`/`KHR_draco_mesh_compression` tanpa decoder. Baca/validasi dengan
  `gltf-transform inspect|validate`, atau pakai varian `--compress false` bila hasil wajib dibaca Python.
- **GEJALA** hasil `optimize` justru **lebih besar** dari asli (dilaporkan pihak ketiga pada model
  berulang). **OBAT** `optimize` default menjalankan `join` (menggabung mesh) yang bisa menghapus
  pengulangan; matikan bila model punya banyak salinan: `--join false --simplify false`, lalu bandingkan byte.
- **GEJALA** validator bilang "No errors found" tapi loader web tetap blank. **OBAT** error ≠ jalan:
  cek `extensionsRequired` (draco/meshopt) dan pastikan decoder diset sebelum `loader.load()`
  (`DRACOLoader.setDecoderPath`, `setMeshoptDecoder`).
- **GEJALA** asli tidak lolos `validate` (SKIN_IBM / ANIMATION_SAMPLER byteStride). **OBAT** jangan
  panik & jangan salahkan tool; ini cacat exporter lama. `optimize` memperbaikinya (terukur: keluaran
  kompresi → 0 error).
- **GEJALA** wajib dibaca trimesh tapi `--compress false` masih error `ACCESSOR_WEIGHTS_NON_NORMALIZED`.
  **OBAT** sadari penurunan presisi bobot skin; kalau target butuh skor ketat, ambil varian `meshopt`
  (bobot dinormalisasi lagi) dan baca lewat gltf-transform, bukan trimesh.
- **GEJALA** menjanjikan model dari foto dalam hitungan menit. **OBAT** TRELLIS/Hunyuan3D/InstantMesh
  semuanya butuh NVIDIA ≥6–16 GB VRAM (lihat `references/sumber-repo.md`) — di VPS ini **BATAS**;
  tawarkan jalur API berbayar (Wiro/Leonardo) atau sumber aset CC0, jangan hasil fiktif.
- **GEJALA** "ahujasid/blender-mcp" dianggap bisa dipakai headless. **OBAT** repo itu (kini
  `mcp-for-blender`, GPL-3.0) mengendalikan Blender lewat **socket + addon**, butuh Blender hidup;
  Blender tidak ada di VPS ini → jalur mati kecuali Blender dipasang.

