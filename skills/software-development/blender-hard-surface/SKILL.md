---
name: blender-hard-surface
description: Use when memodelkan hard surface sci-fi atau industri.
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [blender, hard-surface, boolean, bevel, weighted-normal, sci-fi]
triggers:
  - "sci-fi console, spaceship, industrial equipment, weapon, vehicle, robotics"
  - "mechanical assembly dengan panel, vent, bolt, crisp edge, chamfer"
  - "boolean cutter, bevel weight, atau weighted normal di Blender"
dependencies: [blender, python3]
metadata:
  hermes:
    category: software-development
    tags: [blender, 3d, hard-surface]
    related_skills: [blender-modeler, blender-supreme]
---

# Blender hard surface

Hard-surface detailing: primary forms → panel breaks → live boolean → bevel →
weighted normals → greebles, dengan logika manufaktur (bukan sekadar greeble acak).

## When to use

- **Sci-fi consoles, spaceships, industrial equipment**, weapons, vehicles, robotics, military props.
- **Mechanical assemblies** dengan panels, vents, bolts; aset yang butuh crisp edges, booleans, chamfers.
- Butuh **boolean cutter rapi** (exact solver) lalu bevel + weighted normal.
- Melanjutkan blockout dari `blender-modeler` ke pass detail mekanik.

Bukan untuk: blockout/general modeling organik → `blender-modeler` / `character-artist`; bangun aset utuh headless + export GLB → `blender-supreme`; environment modular → `environment-artist`; mobil/pesawat/mech penuh → `vehicle-artist` (pakai skill ini hanya untuk detailing hard-surface).

## Alur

1. **Reference → Scale Blockout** — kunci siluet dan dimensi nyata.
2. **Primary Volumes** — block primary forms (no booleans yet).
3. **Panel Breaks** — ikuti seam konstruksi: structural boundaries, access hatches, material transitions, manufacturing seams.
4. **Boolean Cuts** — cutter di collection `COL_Booleans`, nama `SM_Cutter_[Feature]`; apply scale semua operand; Difference/Union, **keep LIVE**.
5. **Bevel Pass** — bevel AFTER boolean di stack; selective via bevel weight/edge mark, bukan uniform.
6. **Weighted Normals** — `WeightedNormal` dengan `keep_sharp`; auto smooth angle 30°–45°.
7. **Greebles (instanced)** — collection `COL_Greebles`, mesh terpisah supaya mudah di-toggle, jangan dominan polycount.
8. **UV Planning → Materials** — baru di sini detail di-apply untuk export prep.

```
Reference → Scale Blockout → Primary Volumes → Panel Breaks
    → Boolean Cuts → Bevel Pass → Weighted Normals
    → Greebles (instanced) → UV Planning → Materials
```

Aturan edge:

```
Sharp edges → Mark Sharp or Bevel Weight = 1.0
Soft transitions → Bevel Weight = 0.0–0.5
Auto Smooth angle: 30°–45° for hard surface
Weighted Normal modifier: Keep Sharp enabled
```

## Perintah kunci

```python
import bpy

# cutter: exact solver untuk pekerjaan mekanik
cut = bpy.data.objects["SM_Cutter_Vent"]
cut.data.name = "SM_Cutter_Vent"
bpy.context.view_layer.objects.active = cut
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

boo = bpy.data.objects["SM_Hull"].modifiers.new("Bool_Vent", 'BOOLEAN')
boo.operation = 'DIFFERENCE'
boo.solver = 'EXACT'
boo.object = cut

bev = bpy.data.objects["SM_Hull"].modifiers.new("Bevel", 'BEVEL')
bev.limit_method = 'WEIGHT'     # selective: pakai bevel weight
bev.width = 0.006
bev.segments = 2
bev.harden_normals = True

wn = bpy.data.objects["SM_Hull"].modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
wn.keep_sharp = True

print([ (m.name, m.type) for m in bpy.data.objects["SM_Hull"].modifiers ])
```

```bash
# backup sebelum boolean pertama; audit modifier & polycount headless
blender -b asset.blend -P check.py -- --json report.json
python3 -c "import json;print(json.load(open('report.json'))['triangles'])"
```

Bevel weight via bmesh / edge mark:

```python
import bpy, bmesh
me = bpy.data.objects["SM_Hull"].data
me.use_edge_sharp = True
bm = bmesh.new(); bm.from_mesh(me)
for e in bm.edges:
    if e.calc_face_angle(0.0) > 0.7:   # ~40 deg
        e[bm.edges.layers.float.get('bevel_weight_edge') or bm.edges.layers.float.new('bevel_weight_edge')] = 1.0
bm.to_mesh(me); bm.free()
```

## Jebakan

- **Boolean di permukaan melengkung tanpa topology cukup** → n-gon/artefak; subdivide dulu atau ganti teknik panel.
- **Bevel uniform di seluruh mesh kompleks** → lebar tidak konsisten antar tier; pakai bevel weight per tier.
- **Bevel sebelum boolean di stack** → hasil boolean memotong bevel; urutan harus Boolean → Bevel → Weighted Normal.
- **Scale belum di-apply** pada operand boolean → lebar bevel/cut salah skala.
- **Solver `FAST`** untuk detail mekanik → hasil tidak deterministik di permukaan coplanar; pakai `EXACT`.
- **`harden_normals` tanpa `keep_sharp`** → shading tetap flat/aneh di sudut tajam.
- **Greeble unik satu per satu** → polycount meledak; instance.
- **Auto Smooth**: Blender 4.1+ pakai modifier Smooth by Angle / `shade_auto_smooth`; opsi `use_auto_smooth` lama sudah dihapus.
- **Blockout terhapus** sebelum siluet disetujui → tidak ada pembanding.
- **Skala 45°**: verifikasi siluet di beberapa sudut (45° increments), jangan hanya ortho depan.

## Rujukan

- references/asli.md — aturan form, boolean, greeble
- references/guide.md — manufacturing reference (sheet metal, weld, bolt, vent), vehicle/weapon specifics, style table

## Guardrail

- Modifier tetap live sampai export prep; duplicate mesh sebelum boolean pertama.
- Apply boolean/mirror hanya di akhir; jangan ring/simplify sebelum siluet dan topology final.
- Greebles di mesh/collection terpisah; budget polycount dicek per fase.
- Verifikasi lewat print/cek nyata (jumlah modifier, triangle count), bukan asumsi.

## Kriteria selesai

- [ ] Blockout disetujui; cutter ada di `COL_Booleans` dengan nama `SM_Cutter_*` dan scale ter-apply.
- [ ] Semua boolean memakai solver `EXACT` dan masih live.
- [ ] Urutan stack: Boolean → Bevel (weight) → WeightedNormal (keep_sharp).
- [ ] Siluet dicek di ≥4 sudut 45°; bevel width konsisten per tier.
- [ ] Triangle count dilaporkan dan greebles < budget; tidak ada non-manifold liar.

## Verifikasi

- Jalankan ulang print modifier/polycount 2×; hasil harus sama.
- Uji satu kasus salah (bevel sebelum boolean) → shading/edge rusak terlihat di report.

## Sumber

- https://docs.blender.org/manual/en/5.0/modeling/modifiers/generate/booleans.html
- https://docs.blender.org/manual/en/5.3/modeling/modifiers/generate/bevel.html
- https://docs.blender.org/manual/en/latest/modeling/modifiers/normals/weighted_normal.html
- https://github.com/arjun988/blender-skills
