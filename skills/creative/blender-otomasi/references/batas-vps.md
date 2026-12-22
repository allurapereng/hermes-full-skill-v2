# Batas VPS (Blender absen) & alternatif headless

## Kondisi VPS
- Linux, **tanpa GPU**, **Blender TIDAK terpasang** — dan **jangan** coba pasang:
  Blender paket besar, butuh GUI/EGL (gagal di headless tanpa kerja ekstra).
- Ada: python3, pip, node 26+npm, git, curl.
- Konsekuensi: yang bisa dikerjakan headless = **pemasangan paket**, **CLI**,
  **optimasi GLB**, **panggilan API gambar/3D**. Yang butuh Blender hidup =
  semua tool MCP mcp-for-blender (koneksi soket ke addon) → **tidak teruji** di sini.

## Alternatif tanpa Blender

### 1. Optimasi GLB — gltf-transform (npm, TERUJI)
`npx -y @gltf-transform/cli` → versi **4.5.1** terverifikasi via `--help`.
```bash
npx -y @gltf-transform/cli inspect model.glb          # audit: geometry/texture/draw-call
npx -y @gltf-transform/cli optimize model.glb out.glb --compress draco --texture-compress webp
```
Bisa juga `gltfpack` (meshoptimizer) — binary, **belum diuji** di VPS ini
(unduh rilis, jalankan `gltfpack -i model.glb -o out.glb -cc`).

### 2. Tekstur — API gambar (bukan Blender)
- **Wiro / Seedream** (lihat skill `wiro-seedream`) untuk teksur/ikon/tekstur.
- **Leonardo AI API** untuk tekstur/PBR-ish maps.
- Jalur lain dari repo: **Nano Banana** (via fal.ai, tool `generate_image`),
  **fal.ai Tripo H3.1 / Trellis** image-to-3D (butuh `FAL_KEY`).
Peringatan dream-loop: jangan ganti tekstur hasil-generate dengan noise/flat-color.

### 3. Mesh 3D dari gambar (image-to-3D)
fal.ai `tripo3d/h3.1/image-to-3d` (`{"texture":true,"pbr":true,"face_limit":200000}`)
untuk hero; `fal-ai/trellis` (`{"mesh_simplify":0.95,"texture_size":1024}`) untuk
prop kecil. Async 1–2 menit; **cek orientasi & scale GLB** sebelum masuk scene.

### 4. Tanpa Blender sama sekali
Untuk skill 3D murni-browser (three.js) lihat skill `online-game-build` /
`web-build-ship`; dream-loop sendiri menolak Blender untuk modeling ("too slow/expensive")
dan memilih API image-to-3D.

## Teruji vs belum
- Teruji: `pip install mcp-for-blender`, `import blender_mcp`, `mcp-for-blender --help`,
  `npx @gltf-transform/cli --help`.
- Belum teruji (butuh Blender hidup / kunci API): seluruh tool MCP mcp-for-blender,
  fal/Tripo/Trellis, Wiro/Leonardo, gltfpack.
