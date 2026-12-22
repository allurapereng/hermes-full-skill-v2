## 4. Konversi & perbaikan

```python
import trimesh
m = trimesh.creation.box(extents=[1, 2, 3])
m.export("box.glb"); m.export("box.stl")
print(m.is_watertight, round(m.volume, 4), m.extents.tolist())
```

Terukur: box 1×2×3 → volume 6,0, watertight True, GLB 1.156 B, STL 684 B; `trimesh.load("box.glb")`
memuat ulang volume 6,0. Gunakan `m.apply_transform(...)`, `m.merge(...)`, `m.fix_normals()` untuk perbaikan.

Catatan jujur: GLB hasil trimesh memicu 3 warning `BUFFER_VIEW_TARGET_MISSING` saat `validate`; warning itu
hilang setelah `gltf-transform optimize` (teruji). Untuk aset produksi, lewatkan selalu optimize/validate.

