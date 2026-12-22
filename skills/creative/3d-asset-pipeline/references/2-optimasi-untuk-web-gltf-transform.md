## 2. Optimasi untuk web (gltf-transform)

```bash
npx --yes @gltf-transform/cli@latest optimize in.glb out.glb --compress draco --texture-compress webp
```

Terukur: `helmet.glb` 3,77 MB → `helmet.opt.glb` **1,34 MB** (**2,82x lebih kecil**), textureCompress 407 ms.
`validate` pada hasil optimize: **0 error**; satu warning `MESH_PRIMITIVE_GENERATED_TANGENT_SPACE` tetap muncul
di kedua versi (material butuh tangent space, mesh tidak menyediakannya → runtime yang generate, non-portabel).
Warning itu bukan alasan menolak aset, tapi wajib disebut di laporan.

- Draco mengecilkan geometri; tekstur jadi WebP. Keduanya butuh decoder di runtime web
  (`DRACOLoader` untuk three.js).
- Kalau target butuh kompatibilitas maksimum: `--compress meshopt` atau tanpa kompresi, tekstur tetap WebP.
- Jangan mengoptimasi berkas asli; selalu tulis ke nama baru.

