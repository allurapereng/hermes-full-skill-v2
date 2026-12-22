## 1. Intake — ukur dulu, jangan menebak

```bash
cd /root/hermes3d/cache/scratch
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
```

Terukur pada `DamagedHelmet.glb` (aset contoh Khronos): 3.773.916 B, 14.556 vertex, 15.452 face,
`watertight False`, bounds ±0,95 m. Angka ini yang dilaporkan ke user — bukan "kelihatannya berat".

