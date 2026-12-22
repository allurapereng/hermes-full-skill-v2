# Alat terpasang & terverifikasi (diperbarui 2026-12-07 dari uji nyata)

## Alat terpasang & terverifikasi (diperbarui 2026-12-07 dari uji nyata)

Diuji pada `/tmp/soccer-repo/game/soldier.glb` (Khronos "Soldier", 2.160.468 B; 2 mesh,
11.376 segitiga, 2 tekstur 1024² JPEG, 4 animasi Idle/Run/TPose/Walk, rigged). Tanpa GPU.

| Alat | Versi | Status | Pasang |
|---|---|---|---|
| `gltf-transform` | 4.5.1 | **terpasang global** `/usr/bin/gltf-transform` | `npm i -g @gltf-transform/cli` |
| `gltfpack` (meshoptimizer) | 1.3 | **terpasang** `/usr/bin/gltfpack` | `npm i -g gltfpack` |
| trimesh | 5.2.2 | terpasang di `/root/hermes3d/venv` | — |

Hasil optimasi nyata (byte sebelum→sesudah + sha256[:12] + `validate`):

| keluaran | byte | ratio | sha | validate | trimesh baca? |
|---|---|---|---|---|---|
| asli `soldier.glb` | 2.160.468 | 1,00x | dfb230fc1f94 | **error** byteStride (skin+animasi) | ya |
| `optimize --compress draco --texture-compress webp` | 566.068 | **3,82x** | 8ce8dcd3f2ef | 0 error | **tidak** (butuh DracoPy) |
| `optimize --compress meshopt` | 782.112 | 2,76x | 74255a4cccbd | 0 error | **tidak** (IndexError) |
| `optimize --compress false --texture-compress false` | 1.360.088 | 1,59x | 9a3943862efd | error (WEIGHTS_NON_NORMALIZED) | ya |
| `meshopt --level high` | 993.908 | 2,17x | b5eb007cf582 | 0 error | tidak |
| `gltfpack -cc` | 829.764 | 2,60x | 66b0e05bc55e | 0 error | tidak |

```bash
npm i -g @gltf-transform/cli gltfpack
gltf-transform optimize in.glb out.glb --compress draco --texture-compress webp   # paling kecil
gltf-transform optimize in.glb out.glb --compress meshopt                          # decode cepat, animasi dikompresi
gltf-transform optimize in.glb out.glb --compress false --texture-compress false    # tetap bisa dibaca trimesh
gltf-transform validate out.glb                                                     # bar: "No errors found"
```

**Pelajaran baru (terukur):**
1. Aset nyata sering **sudah error sebelum disentuh**: `soldier.glb` punya 2 error
   `SKIN_IBM_ACCESSOR_WITH_BYTESTRIDE` + banyak `ANIMATION_SAMPLER_ACCESSOR_WITH_BYTESTRIDE`. Validasi
   input dulu, dan ketahui bahwa `optimize` default **memperbaiki** error itu (output → 0 error).
2. `--compress false` **bukan berarti bebas error**: hasilnya masih `ACCESSOR_WEIGHTS_NON_NORMALIZED`
   (weld menurunkan presisi bobot skin). Bar 0 error hanya tercapai dengan varian kompresi (draco/meshopt).
3. **trimesh tidak bisa membaca GLB ber-Draco/meshopt** (`IndexError: list index out of range` atau
   `No module named 'DracoPy'`). Ini bukan berkas rusak — pakai `gltf-transform inspect|validate`
   sebagai pembaca, atau varian `--compress false`. Alat ukur harus cocok dengan format keluaran.
4. `optimize` default menjalankan `join` (gabung mesh); pada model berulang ini bisa MENAMBAH byte —
   matikan dengan `--join false --simplify false` bila perlu, lalu bandingkan.
5. Arsenal sumber/tool/lisensi 3D lengkap ada di skill **`3d-design-arsenal`**.

