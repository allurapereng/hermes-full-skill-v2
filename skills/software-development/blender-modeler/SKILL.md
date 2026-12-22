---
name: blender-modeler
description: Use when memodelkan dasar di Blender Edit Mode (inti).
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [blender, 3d, modeling, edit-mode, modifier, mesh]
triggers:
  - "butuh blockout atau general mesh modeling di Blender"
  - "modifier stack, scene/collection, normal, atau cleanup mesh"
  - "precision modeling dengan snapping atau numeric input"
dependencies: [blender, python3]
metadata:
  hermes:
    category: software-development
    tags: [blender, 3d]
    related_skills: [blender-hard-surface, blender-supreme]
---

# Blender modeler

Pas modeling inti Blender: blockout, shape refinement, modifier stack, cleanup, handoff.
Fokus pada jalur non-destruktif (live modifier sampai export).

## When to use

- **Blockout and primary/secondary shape passes** — bikin volume utama dari primitive lalu refine.
- **General mesh editing** yang tidak dicakup spesialis disiplin (organik, hard-surface, environment).
- **Scene organization, collections, instances** atau **modifier stack management**.
- **Cleanup**: merge, normals, loose geometry, manifold check sebelum handoff.
- **Precision modeling** dengan snapping dan numeric input (sisi presisi part/arsitektur).

Bukan untuk: detailing mekanik/sci-fi dengan boolean+bevel bertingkat → `blender-hard-surface`; scripting/otomasi build + ekspor GLB via kode → `blender-supreme`; UV/materials/texturing khusus → skill UV/material.

## Alur

1. **Scene Setup** → collection, scale reference, naming (`SM_` prefix, blockout terpisah).
2. **Blockout** → primitive, mirror, array; kunci silhouette dulu.
3. **Shape Refinement** → edit mode atau edit berbasis modifier.
4. **Modifier Stack** → detail non-destruktif (urutan menentukan: Mirror → Array → Solidify → Boolean → Bevel → Weighted Normal → Subdivision).
5. **Cleanup** → merge by distance, hapus loose geometry, recalc normals, cek manifold.
6. **Handoff** → UV/materials atau spesialis disiplin (`uv-workflow`, `asset-optimization`, `hard-surface`).

Struktur collection:

```
COL_Project
├── COL_Reference      # Scale refs, ortho images
├── COL_Blockout       # Temporary blockout meshes
├── COL_Geo            # Final geometry
├── COL_Collision      # Proxy meshes
└── COL_Instances      # Empties/collections for instancing
```

Aturan modifer:

```
1. Mirror          # Symmetry
2. Array           # Repetition
3. Solidify        # Thickness
4. Boolean         # Cuts (prefer live booleans until export)
5. Bevel           # Edge detail
6. Weighted Normal # Hard surface shading
7. Subdivision     # Only when topology supports it
```

## Perintah kunci

Operator edit mode yang dipakai (3D Viewport, aktif di Edit Mode):

```
G X 2       # move 2 unit di numeric input
S Z 0.5     # scale setengah
Shift + R   # repeat last operation
Ctrl + B, 2 # bevel 2 segmen
Shift + N   # recalculate outside normals
F3 → "Select Non-Manifold"   # pilih edge/vert non-manifold
```

Modifier stack via Python (headless `blender -b file.blend -P script.py`):

```python
import bpy
obj = bpy.context.active_object
obj.data.name = "SM_Crate"
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

mir = obj.modifiers.new("Mirror", 'MIRROR')
mir.use_axis[0] = True
mir.use_clip = True

bev = obj.modifiers.new("Bevel", 'BEVEL')
bev.width = 0.01
bev.segments = 2
bev.limit_method = 'ANGLE'
bev.angle_limit = 0.5236   # 30 deg

wn = obj.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
wn.keep_sharp = True

print(obj.name, len(obj.data.polygons), tuple(round(v, 3) for v in obj.dimensions))
```

Cek manifold + loose geometry (bmesh, tanpa operator):

```python
import bpy, bmesh
bm = bmesh.new(); bm.from_mesh(bpy.context.active_object.data)
non_manifold = [e for e in bm.edges if not e.is_manifold]
loose = [v for v in bm.verts if not v.link_edges]
print("non-manifold:", len(non_manifold), "loose:", len(loose))
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)
bm.to_mesh(bpy.context.active_object.data); bm.free()
```

Batch headless:

```bash
blender -b scene.blend -P build.py -- --out scene_out.blend
```

## Jebakan

- **Subsurf bertumpuk tanpa supporting loop** → pinch/shading rusak. Jangan pernah stack subsurf tanpa loop pendukung.
- **Apply Mirror sebelum topologi final** → sisi symmetry rusak saat edit berikutnya.
- **Apply scale belum** → Boolean/Bevel/Solidify memakai lebar salah (0.01 m jadi 0.01 unit objek).
- **Boolean di permukaan melengkung tanpa topology cukup** → n-gon/artefak; pindah ke `blender-hard-surface` untuk resep boolean rapi.
- **Auto Smooth**: di Blender 4.1+ diganti modifier "Smooth by Angle" / `shade_auto_smooth`; jangan andalkan flag `use_auto_smooth` lama.
- **Nama default** (`Cube.001`) menandakan handoff berantakan; `SM_` prefix dipakai sejak blockout.
- **Blockout dihapus sebelum silhouette disetujui** → tidak ada pembanding.
- **Custom split normals** kotor sebelum retopology → clear dulu.

## Rujukan

- references/asli.md — panduan lengkap (custom normals, cleanup checklist, MCP integration)
- references/guide.md — custom normals, cleanup checklist, MCP integration, handoff
- upstream (belum dibundel lokal): modifier-stack.md & scene-organization.md di github.com/arjun988/blender-skills

## Guardrail

- Non-destruktif sampai fase export: jangan apply modifier sebelum silhouette & topology disetujui.
- Duplicate ke collection backup sebelum operasi destruktif (apply, boolean apply, delete).
- Selalu ada scale reference di scene sebelum modeling; tanpa itu dimensi tidak bisa diverifikasi.
- Verifikasi hasil dengan print/cek (polycount, manifold, dimension), bukan asumsi.

## Kriteria selesai

- [ ] Silhouette disetujui dari minimal 2 sudut (front/side) sebelum detailing.
- [ ] Semua objek bernama `SM_*`, masuk collection yang benar, scale ter-apply.
- [ ] `non-manifold: 0` dan `loose: 0` (kecuali lubang yang memang disengaja).
- [ ] Modifier stack masih live; urutan sesuai daftar di atas.
- [ ] Polycount dicek terhadap budget sebelum handoff ke `asset-optimization`.

## Sumber

- https://docs.blender.org/manual/en/5.0/modeling/modifiers/generate/booleans.html
- https://docs.blender.org/manual/en/5.0/modeling/modifiers/introduction.html
- https://docs.blender.org/manual/en/latest/modeling/modifiers/normals/weighted_normal.html
- https://github.com/arjun988/blender-skills
