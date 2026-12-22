# Gerbang mutu (angka, bukan selera)

## Gerbang mutu (angka, bukan selera)

| Gerbang | Ambang | Cara ukur |
|---|---|---|
| Ukuran halaman publik | GLB < 5 MB; mobile < 2 MB | `stat -c %s` |
| Segitiga mobile | < 100k | `gltf-transform inspect` (glPrimitives) |
| Tekstur | ≤ 2048², ideal 1024² | `inspect` → TEXTURES.resolution |
| Validasi | **0 error** (warning `UNSUPPORTED_EXTENSION` boleh) | `gltf-transform validate` |
| Klaim hemat | byte sebelum→sesudah + sha256, bukan "lebih ringan" | `sha256sum` |
| Integritas | output berbeda dari input (kalau sha sama = tak ada yang dikerjakan) | `sha256sum` |

Angka nyata pada `soldier.glb` (2.160.468 B, 11.376 segitiga, 2 tekstur 1024², 4 animasi):

| keluaran | byte | ratio | sha256[:12] | validate | trimesh baca? |
|---|---|---|---|---|---|
| asli `soldier.glb` | 2.160.468 | 1,00x | dfb230fc1f94 | **error** (byteStride) | ya |
| `optimize --compress draco --texture-compress webp` | 566.068 | **3,82x** | 8ce8dcd3f2ef | 0 error | **tidak** (butuh DracoPy) |
| `optimize --compress meshopt` | 782.112 | 2,76x | 74255a4cccbd | 0 error | **tidak** (IndexError) |
| `optimize --compress false --texture-compress false` | 1.360.088 | 1,59x | 9a3943862efd | error (WEIGHTS_NON_NORMALIZED) | ya |
| `gltf-transform meshopt --level high` | 993.908 | 2,17x | b5eb007cf582 | 0 error | tidak |
| `gltfpack -cc` | 829.764 | 2,60x | 66b0e05bc55e | 0 error | tidak |

Kesimpulan terukur: **draco+webp = paling kecil (3,82x)**, meshopt = decode lebih cepat & dikompresi
animasi+morph-nya juga. Optimasi default **memperbaiki** error byteStride milik asli → hasil justru
lebih bersih dari input. Kompresi apapun menuntut decoder di runtime (three.js `DRACOLoader` / `MeshoptDecoder`).

