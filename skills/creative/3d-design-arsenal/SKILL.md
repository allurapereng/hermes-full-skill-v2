---
name: 3d-design-arsenal
description: Use when modeling, sourcing, or shipping 3D assets.
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# 3D Design Arsenal

Arsenal **sumber + alat** untuk desain 3D dari VPS **tanpa GPU**: dari mana aset boleh diambil,
dengan apa dioptimasi, dan kapan sebuah jalur harus ditolak karena butuh CUDA.
Semua angka di skill ini **terukur** di VPS ini (2026-12-07, node 26, Python 3.14, tanpa GPU),
dipakai pada aset nyata `/tmp/soccer-repo/game/soldier.glb` (Khronos "Soldier", 2.160.468 B).

## When to Use

- Butuh **sumber aset 3D legal** (CC0 / CC-BY / MIT) alih-alih menebak dari Google Images.
- Butuh **memodelkan/mengedit** mesh secara terprogram (primitive, boolean, decimate, merge).
- Butuh **mengecilkan / memvalidasi GLB** sebelum masuk game atau halaman web.
- Butuh tahu **jalur mana yang butuh GPU** (TRELLIS, Hunyuan3D, InstantMesh) — supaya jangan dijanjikan.
- Bukan untuk: ilusi 3D di gambar (itu `illustration-3d-master`), pipeline aset lengkap (itu `3d-asset-pipeline`), atau scene three.js yang dirender di browser (itu `threejs-web3d-arsenal`).

## Alat terpasang & terverifikasi di VPS ini (2026-12-07, tanpa pip install berat)

| Alat | Versi | Status | Bukti |
|---|---|---|---|
| `gltf-transform` | 4.5.1 | **terpasang global** `/usr/bin/gltf-transform` | `gltf-transform --version` |
| `gltfpack` (meshoptimizer) | 1.3 | **terpasang** `/usr/bin/gltfpack` via `npm i -g gltfpack` | `gltfpack -h` |
| trimesh | 5.2.2 | terpasang di `/root/hermes3d/venv` | load + export |
| Blender | — | **tidak ada** (`which blender` kosong) | jalur GUI/socket mati |
| GPU / CUDA | — | **tidak ada** (`nvidia-smi` kosong) | semua model neural 3D = BATAS |

Instalasi sekali, permanen:
```bash
npm i -g @gltf-transform/cli gltfpack   # 3 detik, tanpa GPU, tanpa compile
```

## Alur Kerja

1. **Intake — ukur dulu.** Jangan menebak isi berkas; baca meshes/tekstur/animasi/ukuran.
2. **Validasi versi asli.** `gltf-transform validate` pada input asli. Ini sering **sudah error**
   sebelum kita menyentuh apa pun (soldier.glb: 2 error SKIN_IBM + puluhan ANIMATION_SAMPLER byteStride).
   Catat agar tidak dituduh kita perusak.
3. **Pilih target.** Web/game kecil → kompresi; target yang harus dibaca ulang Python/trimesh → tanpa kompresi.
4. **Optimasi ke nama baru.** Selalu tulis ke berkas baru; asli tidak ditimpa.
5. **Validasi ulang hasil.** Bar-nya **"No errors found"**, bukan "kelihatannya ok".
6. **Verifikasi round-trip.** Muat ulang hasil dan bandingkan jumlah geometri/tekstur/animasi dengan asli.
7. **Laporkan byte sebelum→sesudah + sha256**, dan sebut warning yang tersisa apa adanya.

## Perintah Nyata (sudah diuji di VPS ini)

```bash
npm i -g @gltf-transform/cli gltfpack

# 0. Cek alat & versi sebelum menjanjikan apa pun
gltf-transform --version && gltfpack -h | head -3
which blender || echo "blender: tidak ada - jalur GUI mati"
nvidia-smi -L 2>/dev/null || echo "GPU: tidak ada - model neural 3D di luar cakupan"

# 1. Intake + validasi asli (sering sudah ada error sebelum kita sentuh)
gltf-transform inspect  solder.glb
gltf-transform validate solder.glb

# 2. Optimal untuk web (paling kecil, terukur 3,82x)
gltf-transform optimize solder.glb solder.web.glb --compress draco --texture-compress webp

# 3. Alternatif decode-cepat (2,76x, animasi ikut dikompres)
gltf-transform optimize solder.glb solder.meshopt.glb --compress meshopt

# 4. Tetap bisa dibaca Python/trimesh (tanpa decoder) — 1,59x
gltf-transform optimize solder.glb solder.safe.glb --compress false --texture-compress false

# 5. Meshoptimizer CLI langsung (2,60x)
gltfpack -i solder.glb -o solder.pack.glb -cc

# 6. Selalu validasi hasil; bar-nya "No errors found"
gltf-transform validate solder.web.glb

# 7. Bukti byte + hash sebelum/sesudah
stat -c '%n %s' solder.glb solder.web.glb
sha256sum solder.glb solder.web.glb
```

## Sumber upstream terverifikasi (12 REPO KILLER)

Diverifikasi nyata 2026-12-08 (API GitHub + `git clone --depth 1`). Analisis render + pelajaran
lengkap ada di skill `threejs-web3d-arsenal` (`references/sumber-repo.md`, resep-threejs.md (belum dibuat)).

| repo | HTTP | bahasa | stars | lisensi | pushed_at | contoh jalan? |
|---|---|---|---|---|---|---|
| majidmanzarpour/threejs-game-skills | 200 | Python* | 3.484 | MIT | 2026-11-27 | scaffold Vite/TS (`three ^0.184`) → butuh bundler |
| wheresryan22/anatomy | 200 | JavaScript | 30.806 | MIT | 2026-10-18 | `examples/ripple-tank.html` **mandiri** (raw WebGL), jalan dari `http.server` |
| viettranx/3dviz-pro-max | 200 | JavaScript | 1.681 | MIT | 2026-09-11 | `examples/*/scene.js` `import 'three'` (0.180, vite 7) → butuh pnpm+vite |

\* `language` dilaporkan API GitHub; isi nyata = skill Markdown + scaffold TypeScript.

Pelajaran baru dari uji di VPS ini (tanpa GPU, SwiftShader) — angka terukur, bukan klaim:
- `three.min.js` vendored yang beredar sebagai "r150" bisa **sebenarnya r160** (`THREE.REVISION`=160);
  r160 memakai `outputColorSpace` (bukan `outputEncoding`). Baca versi dulu sebelum menyetel encoder warna.
- `3dviz-pro-max` menyertakan **4 `*.glb`** di bawah `templates/kits/` (MIT repo itu) — boleh dipakai,
  sertakan lisensi; 40 MB `anatomy` **0 dependencies** (Node ≥ 20.10).
- Shader isometrik berat (`anatomy/ripple-tank`, 2 kanvas 712×722) = **2,5 fps** di SwiftShader;
  scene primitif + ACES = **32,7 fps**. Anggarkan biaya render CPU-only.
- Hukumkan klaim dengan hitungan: `3dviz-pro-max` README mengklaim 22 kit / 37 study, terukur **17 kit /
  38 study**; recipes 223 & knowledge 440 **cocok**. Tulis angka terukur.
- Frame nyata dari CDP: **18.728 warna unik**, 182.758 B, 0 pageerror — kanvas kosong hanya ≈ 2.000 warna.

## Jebakan

- **Menimpa berkas asli.** `optimize in.glb in.glb` merusak sumber; selalu tulis ke nama baru dan simpan sha256 asli.
- **Menganggap validasi asli sudah bersih.** `validate` pada input sering sudah error (SKIN_IBM, byteStride); catat sebelum optimasi supaya penyebabnya tidak dituduhkan ke kita.
- **Membaca hasil dengan trimesh setelah kompresi.** Draco/meshopt butuh decoder; untuk jalur Python pakai `--compress false --texture-compress false`.
- **Teksur webp ke target yang tidak mendukung.** Cek dukungan runtime (WebGL/engine) sebelum `--texture-compress webp`; fallback ke JPEG/PNG.
- **Blender/GPU dijanjikan di VPS tanpa keduanya.** `which blender` dan `nvidia-smi -L` kosong = jalur GUI dan model neural (TRELLIS/Hunyuan3D/InstantMesh) tidak tersedia; jangan sebut "bisa".
- **Mengutip klaim README repo tanpa hitung.** Hitungan kit/study bisa beda (22→17); tulis angka terukur.
- **Verifikasi babak belur di SwiftShader.** Shader berat 2,5 fps; uji performa scene primitif dulu sebelum menyalahkan desain.

## Lihat juga
- `references/verifikasi-webgl-dan-karakter.md` — CDP screenshot (kanvas WebGL), tabrakan port, tabel tuas pencahayaan,
  pemasangan nomor punggung/sarung tangan ke tulang, ayunan lengan, dan kuantisasi untuk batas 262.144 B
- `references/sumber-repo.md` — repo & sumber aset 3D (bintang, lisensi, push terakhir, butuh GPU?)
- `references/alat-cpu.md` — alat yang bisa dipasang/jalan tanpa GPU + status uji
- `references/lisensi.md` — tabel lisensi (CC0/CC-BY/CC-BY-NC/MIT/GPL/Apache) & aturan pakai

## Detail references
- `references/pitfalls-gejala-obat.md` — Pitfalls (GEJALA + OBAT)
- `references/verifikasi-render-pasang-detail-karakter-waj.md` — Verifikasi render & pasang detail karakter (WAJIB sebelum melapor)
- `references/gerbang-mutu-angka-bukan-selera.md` — Gerbang mutu (angka, bukan selera)

## Verifikasi

- Jalankan `validate` pada hasil dan tempel baris "No errors found"; bila ada error, sebut nomornya.
- Jalankan ulang perintah kunci 2×; hasil (byte + sha256) harus sama, bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah (mis. `--compress draco` pada target tanpa decoder) — statusnya harus beda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://gltf-transform.dev/ — CLI optimize/validate/inspect, opsi `--compress draco|meshopt`, `--texture-compress`.
- https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html — spesifikasi glTF 2.0 (ekstensi Draco/meshopt, aturan aksesori).
- https://meshoptimizer.org/gltf/ — `gltfpack` dan kompresi meshopt (EXT_meshopt_compression).
- https://github.com/KhronosGroup/glTF — validator resmi & sample asset (termasuk "Soldier").
