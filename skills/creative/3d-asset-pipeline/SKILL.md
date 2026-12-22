---
name: 3d-asset-pipeline
description: 'Use when building, optimizing and validating 3D meshes.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
    tags: [3d, gltf, glb, trimesh, blender, threejs, mesh]
    triggers: [file glb, optimasi glTF, decimate mesh, validasi 3D, model 3D]
    related_skills: [blender-modeler, blender-supreme, threejs-web3d-arsenal, illustration-3d-master]
---

# 3D Asset Pipeline

Alur kerja berkas 3D dari mentah ke siap-pakai: **intake → perbaiki → optimasi → validasi → render/kirim**.
Fokusnya file mesh (glTF/GLB/OBJ/STL), bukan menggambar ilusi 3D di gambar (itu `illustration-3d-master`)
dan bukan kode game (itu `online-game-build`).

## When to Use

- User memberi `.glb/.gltf/.obj/.stl/.ply` dan minta diperiksa, dikecilkan, dikonversi, atau diperbaiki.
- User minta aset 3D dibuat/diedit secara terprogram (primitive, boolean, transform, merge, decimate).
- User minta render headless (Blender) atau aset dimuat di web (three.js/`<model-viewer>`).
- User minta foto → model 3D (image-to-3D) atau scene → Gaussian splat.
- Bukan untuk: sekadar "bikin gambar terlihat 3D" (pakai skill ilustrasi), atau membuat game playable (`online-game-build`).

## Alur kerja

1. **Intake & ukur** dulu: jumlah geometry, vertex, face, watertight, bounds, byte. Jangan menebak.
2. **Perbaiki** (bila perlu): satuan/sumbu (glTF meter Y-up, Blender Z-up), skala, normals, material.
3. **Optimasi** ke nama baru: `gltf-transform optimize` (Draco + WebP) atau `simplify`.
4. **Validasi**: `validate` 0 error; buka ulang, hitung material/tekstur (jangan hilang).
5. **Render/verifikasi visual** headless (bila diminta), lalu kirim dengan angka sebelum→sesudah.

## Alat (status 2026-12-07)

| Alat | Versi | Status |
|---|---|---|
| trimesh | 5.2.2 | **terpasang** di `/root/hermes3d/venv` |
| numpy | 2.5.4 | **terpasang** |
| @gltf-transform/cli | 4.5.1 | **teruji** via `npx --yes` (tanpa install global) |
| three.js | 0.187.0 (npm) | tersedia; loader di browser |
| Blender | 5.3 (rilis terbaru) | **tidak terpasang** di VPS |
| GPU | tidak ada (`nvidia-smi` absent) | semua model neural 3D = CPU/tidak jalan di sini |
| ffmpeg | 4.4.2 | untuk frame render → MP4 |

Semua perintah Python memakai **`/root/hermes3d/venv/bin/python`**.

## Perintah nyata

```bash
# intake
/root/hermes3d/venv/bin/python - <<'PY'
import trimesh
s = trimesh.load("model.glb")
print(type(s).__name__, "geometries:", len(s.geometry))
for name, g in s.geometry.items():
    print(name, "verts", len(g.vertices), "faces", len(g.faces),
          "watertight", g.is_watertight, "volume", round(float(g.volume), 4) if g.is_watertight else "-")
print("bounds", s.bounds.round(3).tolist())
PY
npx --yes @gltf-transform/cli@latest inspect model.glb | head -40
npx --yes @gltf-transform/cli@latest validate model.glb | tail -20

# optimasi ke nama baru
npx --yes @gltf-transform/cli@latest optimize in.glb out.glb --compress draco --texture-compress webp

# ukur penghematan nyata
stat -c '%s %n' in.glb out.glb
```

## 3. Decimate / retopologi ringan (trimesh)

```python
import trimesh
m = trimesh.load("helmet.glb")
g = list(m.geometry.values())[0]
d = g.simplify_quadric_decimation(face_count=4000)   # butuh paket fast-simplification
d.export("helmet-4k.glb")
```

Terukur: 15.452 → 4.000 face dalam **0,01 dtk**, GLB 88.684 B. **Tapi tekstur/material hilang** —
`gltf-transform inspect helmet-4k.glb` menunjukkan `No materials found` / `No textures found`.
Untuk produksi yang mempertahankan UV+tekstur: `gltf-transform simplify` atau Blender Decimate + bake.

## 6. Web (three.js 0.187.0)

```js
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
const draco = new DRACOLoader();
draco.setDecoderPath('/draco/');           // wajib untuk GLB ber-Draco
const loader = new GLTFLoader(); loader.setDRACOLoader(draco);
loader.load('/model.glb', g => scene.add(g.scene));
```

Gerbang ukuran yang lazim dipakai: total GLB < 5 MB untuk halaman publik, tekstur ≤ 2048², triangle
< 100k untuk mobile. Ini patokan kerja, bukan angka ilmiah — sebutkan kalau user punya target lain.

## Gerbang keras

1. **Satuan & sumbu**: glTF = meter, Y-up. Blender = Z-up. Aset 1000 unit = 1000 m, bukan 1 m — periksa bounds.
2. **Watertight hanya diklaim kalau `is_watertight` True**; kalau False, cetak lubangnya jangan diam.
3. **Textures/material setelah operasi apa pun**: buka ulang hasil dan hitung material/tekstur (`inspect`).
4. **Validasi glTF**: 0 error. Warning `BUFFER_VIEW_TARGET_MISSING` dari trimesh = normal, tapi harus hilang
   setelah optimize.
5. **Berkas asli tidak ditimpa**; semua keluaran nama baru.
6. **Klaim penghematan** = angka byte sebelum→sesudah, bukan "lebih ringan".

## Jebakan

- `simplify_quadric_decimation` membuang material/tekstur diam-diam; cek `inspect` sesudahnya.
- Blender tidak terpasang di VPS — jangan menjanjikan render Blender; pakai trimesh/three.js headless atau sebut batasnya.
- Model neural image-to-3D/splat butuh GPU; di VPS tanpa GPU tidak bisa dijalankan (lihat `references/image-to-3d.md`).
- Draco butuh `DRACOLoader` + path decoder di runtime; tanpa itu GLB gagal dimuat.
- Warning `MESH_PRIMITIVE_GENERATED_TANGENT_SPACE` bukan alasan menolak aset, tapi wajib disebut di laporan.
- `--compress draco` tidak kompatibel dengan semua viewer; untuk kompatibilitas maksimum pakai `meshopt` atau tanpa kompresi.
- Mengoptimasi berkas asli (in-place) menghilangkan sumber; selalu nama baru.

## Verifikasi

```bash
/root/hermes3d/venv/bin/python -c "import trimesh;print('trimesh',trimesh.__version__)"
npx --yes @gltf-transform/cli@latest validate out.glb | tail -5
stat -c '%s %n' in.glb out.glb
```

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://gltf-transform.dev/
- https://trimesh.org/
- https://threejs.org/docs/
- https://github.com/KhronosGroup/glTF

## Detail references

- `references/1-intake-ukur-dulu-jangan-menebak.md` — Intake & ukur
- `references/2-optimasi-untuk-web-gltf-transform.md` — Optimasi web
- `references/4-konversi-perbaikan.md` — Konversi & perbaikan
- `references/5-blender-headless-template-belum-diuji-di-v.md` — Blender headless (belum diuji)
- `references/7-image-to-3d-splat-butuh-gpu-tidak-bisa-dij.md` — Image-to-3D (butuh GPU)
- `references/image-to-3d.md` — model & VRAM
- `references/alat-terpasang-terverifikasi-diperbarui-2026.md` — Alat terpasang
- `references/sumber-repo.md` — repo 3D
- `references/pitfalls.md` — Pitfalls
