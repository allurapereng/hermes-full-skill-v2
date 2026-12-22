## 5. Blender headless (template — **belum diuji di VPS ini**)

```bash
blender -b input.blend -P skrip.py -- --out /path/out.glb
```

```python
# skrip.py — ekspor seleksi ke GLB dengan skala meter
try:
    import bpy, sys
    argv = sys.argv[sys.argv.index("--") + 1:]
    out = argv[argv.index("--out") + 1]
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB",
                              export_yup=True, export_apply=True)
    print("OK", out)
except Exception as e:
    print("GAGAL", e); raise
```

Blender tidak terpasang: jangan menjanjikan render Blender sampai `blender --version` terbukti ada.
Kalau perlu dipasang, pilih LTS dan cek lisensi GPL-nya sebelum dipakai di produk klien.

