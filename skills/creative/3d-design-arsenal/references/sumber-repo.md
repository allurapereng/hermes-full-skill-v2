# Sumber repo & aset 3D (riset 2026-12-07)

Status diuji di VPS TANPA GPU (node 26, Python 3.14, Chrome headless). "BATAS" = tidak bisa
dijalankan di sini; tetap dicatat supaya tidak dijanjikan sebagai hasil.

## Repo / tool

| Repo | Bintang | Lisensi | Push/last | Butuh GPU? | Catatan |
|---|---|---|---|---|---|
| `ahujasid/mcp-for-blender` (dulu `blender-mcp`) | ~36k | **GPL-3.0** (bagian MIT) | 2025-2026 | tak (server), tapi butuh **Blender GUI** | Kendali Blender lewat socket + addon; install via `uvx mcp-for-blender setup` atau `pipx`. Di VPS ini **BATAS** (Blender tak ada). |
| `donmccurdy/glTF-Transform` (`@gltf-transform/cli`) | — | **MIT** | aktif | **tidak** | **Terpasang & teruji** 4.5.1: optimize/validate/inspect/draco/meshopt. |
| `zeux/meshoptimizer` (`gltfpack`) | ~6k+ | **MIT** | aktif | **tidak** | **Terpasang & teruji** gltfpack 1.3 via `npm i -g gltfpack`. |
| `mikedh/trimesh` | ~3k+ | **MIT** | aktif | tidak | **Terpasang** 5.2.2 di `/root/hermes3d/venv`. Tak bisa baca draco/meshopt tanpa decoder. |
| `microsoft/TRELLIS` | ~14,5k | **MIT** | 2025 | **YA** ≥16 GB CUDA | image/text-to-3D SOTA. BATAS di sini. |
| `Tencent-Hunyuan/Hunyuan3D-2` | ~15,7k | **Other** (Tencent Hunyuan 3D Community License; **excludes EU/UK/KR**) | 2025 | **YA** 6 GB shape / 16–29 GB +texture | BATAS di sini + lisensi harus dicek per wilayah. |
| `TencentARC/InstantMesh` | ~4,6k | **Apache-2.0** (kode+weight sendiri) — **tapi** pipeline default pakai weight CC-BY-NC (Zero123++) & lib nvdiffrast non-komersial | 2025-01 | **YA** (CUDA, torch 2.1.0) | BATAS di sini; komersial wajib cek weight/library. |
| `VAST-AI-Research/TripoSR` | — | **MIT** | 2024 | **YA** ~6 GB | BATAS di sini. |
| `mrdoob/three.js` | ~100k | **MIT** | aktif | tidak | Runtime web: `GLTFLoader` + `DRACOLoader` + `MeshoptDecoder`. |
| `KhronosGroup/glTF-Sample-Assets` | — | **per-model** (agregat CC-BY-4.0; banyak CC0, sebagian CC-BY, ada CC-BY-NC) | aktif | tidak | Aset uji resmi glTF. Lihat `references/lisensi.md` (DamagedHelmet = CC-BY-NC!). |
| `microsoft/TRELLIS` (lihat atas) | — | MIT | — | YA | — |

MCP ala-3D lain (perlu API key berbayar, bukan CPU-lokal): `meshy-dev/meshy-mcp-server`
(MIT, butuh kunci Meshy berbayar), `FishWoWater/trellis_mcp` (pembungkus TRELLIS, tetap butuh GPU),
`kevinten-ai/mcp-3d-gen` (Tripo3D/Meshy, berbayar).

**Catatan jujur soal "Kiri MCP":** `github.com/kiri-ai/kiri` adalah library AI **NLP/klasifikasi
teks** milik "Backprop" (**GPL-3.0**), **bukan** 3D. Platform 3D yang mirip nama adalah
**KIRI Engine** (`github.com/Kiri-Innovation`, photogrammetry/3DGS via app + SDK API) — bukan
tool 3D CPU-open-source. Jadi "Kiri MCP untuk 3D" tidak ada sebagai repo terbuka; yang nyata
adalah `mcp-for-blender`, `trellis_mcp`, dan MCP berbayar (Meshy/Tripo).

## Sumber aset (bebas, dari bank)

| Sumber | Lisensi | Format | Catatan |
|---|---|---|---|
| **Poly Haven** (polyhaven.com) | **CC0** (100% seluruh aset) | GLB/OBJ, HDRI `.hdr`/`.exr`, tekstur PBR | Bebas komersial, tanpa atribusi. HDRI ideal untuk render PBR three.js/Blender. Ada API. |
| **Quaternius** (quaternius.com) | pack lama **CC0-1.0**; rilis baru pakai **QAL v1.0** (2026-08-28) | GLB/FBX, rigged + animasi | QAL: gratis komersial, **tanpa atribusi**, TAPI **dilarang menjual ulang aset mentah**. Cek lisensi **per pack**. |
| **Khronos glTF-Sample-Assets** | per-model (banyak CC0; **DamagedHelmet CC-BY-NC**) | GLB | Uji viewer/loader, jangan asal jual. |
| **Poly Pizza** / **Kenney** | Kenney = **CC0**; Poly Pizza campuran CC0/CC-BY | GLB | Cek per aset. |

## Contoh perintah mengambil aset (uji/ilustrasi)

```bash
# Poly Haven CC0 HDRI (API publik)
curl -sL "https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/1k/venice_sunset_1k.hdr" -o venice_sunset_1k.hdr

# Khronos sample (GLB)
curl -sL "https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/DamagedHelmet/glTF-Binary/DamagedHelmet.glb" -o DamagedHelmet.glb
```
