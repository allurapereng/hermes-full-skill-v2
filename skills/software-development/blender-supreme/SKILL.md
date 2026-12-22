---
name: blender-supreme
description: 'Use when scripting Blender builds and GLB exports.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [blender, 3d, bpy, python, gltf, export, procedural]
triggers:
  - membangun model/produk di Blender lewat skrip bpy
  - mengekspor GLB/glTF atau merender batch tanpa GUI
  - memilih spesialis Blender (modeling, rig, lighting, export)
dependencies:
  - Blender 3.x/4.x/5.x di path $BLENDER (atau `blender`)
  - python di dalam Blender (bpy) untuk skrip build/measure
  - python3 stdlib untuk scripts/route.py
metadata:
  hermes:
    category: software-development
    tags: [blender, 3d, bpy, python, gltf, export, procedural]
---

# Blender supreme — alur kerja proyek Blender berbasis skrip

Skill ini menyatukan routing ke spesialis (22 peran: api, scene, product,
organic, topology, uv, rig, environment, nodes, material, light, camera,
motion, simulation, render, post, edit, batch, optimize, export, qa, review)
dengan eksekusi headless: `blender -b file.blend --python-exit-code 1
--python build.py`. `scripts/route.py` memilih peran tanpa mengimpor bpy;
`scripts/measure.py` harus dijalankan **di dalam** Blender karena memakai
`bpy`. Rutin: model → bandingkan dimensi terhadap spesifikasi → ekspor GLB →
impor ulang di scene bersih dan bandingkan lagi.

## When to use

- Membuat aset/produk 3D atau bagiannya secara prosedural dengan skrip Python.
- Menjalankan build, render, atau ekspor batch tanpa membuka GUI.
- Perlu memilih spesialis (modeling, material, light, export) untuk sebuah
  tahap proyek.
- Ingin memverifikasi ukuran/bounding box aset terhadap `size_cm` sebelum
  dikirim.

**Bukan untuk:** memodelkan ulang dari nol bila aset yang ada sudah sesuai;
mengedit file .blend secara manual di UI tanpa skrip (boleh, tapi tidak
reproducible); menjalankan `measure.py` di python biasa (tidak ada modul bpy);
memakai Blender untuk aplikasi web real-time (lihat three.js).

## Langkah kerja

1. Tentukan tahap dan pilih peran:

```bash
python3 scripts/route.py --find export
python3 scripts/route.py product --project /path/ke/proyek
```

   `--all` menampilkan sumber paralel; `--isolated` hanya root eksplisit;
   `--github` membaca Markdown publik untuk peran yang belum ada lokal.

2. Siapkan mode kerja: salin file sumber ke nama kerja (`copy.blend`), jangan
   edit file asli. Semua perintah memakai `$BLENDER` / `blender` dengan `-b`.

3. Jalankan skrip build. `--python-exit-code 1` membuat Blender keluar non-zero
   bila skrip melempar exception (hanya berlaku untuk skrip dari command line):

```bash
"$BLENDER" -b copy.blend --python-exit-code 1 --python build.py
```

   Flag lain: `--factory-startup` (abaikan preferensi pengguna), `--python`
   untuk satu file. Di skrip, buat objek via `bpy`/`bmesh`, set unit dan
   material, lalu simpan.

4. Ekspor. Untuk glTF 2.0 / GLB:

```python
import bpy
bpy.ops.export_scene.gltf(
    filepath="/abs/out/asset.glb",
    export_format="GLB",
    use_selection=True,      # hanya objek terpilih
    export_apply=True,       # terapkan modifier
    export_yup=True,
)
```

   `export_apply=True` tidak kompatibel dengan shape key — matikan bila ada.
   `export_format` kosong berarti mengikuti ekstensi filepath.

5. Ukur dan bandingkan (wajib di dalam Blender):

```bash
"$BLENDER" -b result.blend --python-exit-code 1 \
  --python "$SKILL_DIR/scripts/measure.py" -- /path/to/new-report.json
```

   Skrip build dapat menerima spesifikasi JSON seperti berikut:

```json
{
  "size_cm": [20, 12, 4],
  "parts": [
    {"id":"base","size_cm":[20,12,3],"center_cm":[0,0,1.5],"color":"#333333","material":"ABS","parent":null},
    {"id":"lid","size_cm":[20,12,1],"center_cm":[0,0,3.5],"color":"#999999","material":"aluminium","parent":"base","axis":"+Z","gap_cm":0}
  ]
}
```

6. Verifikasi: impor GLB ke scene bersih dan bandingkan dimensi dengan
   laporan; untuk exploded view, simpan transform assembled lalu pisahkan
   part di sepanjang sumbu pelepasan dengan jarak merata dan kamera tetap.

7. Referensi tahap: [modeling](references/modeling.md) (environment, karakter,
   rigging), [cinematography](references/cinematography.md) (material, cahaya,
   turntable, animasi rakitan), [export](references/export.md) (web, game
   engine, 3D print), plus `references/routing.md` dan
   `references/troubleshooting.md`.

## Contoh

Enclosure dua bagian: tinggi rakitan 4 cm, masing-masing part 20×12×3 dan
20×12×1 dengan `center_cm` Z 1,5 dan 3,5. Bangun, ukur, ekspor GLB, impor ulang
di scene kosong dan cek `size_cm` masih 20×12×4.

Diagnosis loop karakter: bandingkan pose pertama dengan batas siklus
berikutnya sebelum mengubah rig.

## Edge case

- `scripts/measure.py` gagal di luar Blender (`ModuleNotFoundError: bpy`);
  selalu jalankan lewat `"$BLENDER" -b ... --python`.
- `--python-exit-code` hanya untuk skrip command line; skrip yang dijalankan
  dari UI tidak terpengaruh.
- `export_apply=True` merusak shape key/morph target; matikan atau terapkan
  modifier secara manual.
- File .blend membawa path absolut; pindahkan folder proyek dengan hati-hati
  (texture hilang) atau gunakan `bpy.path.abspath`.
- Unit Blender default meters; `size_cm` di spesifikasi perlu dikonversi
  (0,01 m per cm) sebelum membandingkan.
- Addon glTF aktif secara default; bila dimatikan, aktifkan dulu.
- Render GPU/Denoise bergantung pada build Blender; jangan mengasumsikan
  Cycles tersedia di semua mesin.

## Guardrail

- Jangan mengklaim ukuran benar tanpa `measure.py` atau impor ulang.
- Jangan menimpa file sumber; selalu bekerja di salinan.
- Jangan mematikan `--python-exit-code` untuk "menghindari error"; error harus
  terlihat di CI.
- Jangan mengekspor seluruh scene bila hanya beberapa objek yang dimaksud
  (`use_selection=True`).
- Jangan mengandalkan GUI untuk langkah yang harus reproducible.

## Kriteria selesai

- Skrip build berjalan dengan exit 0 dan `--python-exit-code 1` aktif.
- `measure.py` menghasilkan laporan yang cocok dengan spesifikasi (dalam
  toleransi yang dinyatakan).
- GLB/glTF terekspor, dapat diimpor ulang, dan dimensinya terverifikasi.
- Peran/spesialis yang dipakai dan mode kerja tercatat.

## Sumber

- https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html — `-b`, `--python`, `--python-exit-code`, `--factory-startup`
- https://docs.blender.org/api/current/bpy.ops.export_scene.html — operator `export_scene.gltf` dan parameternya
- `scripts/route.py --help`, `scripts/measure.py` (dijalankan lokal)
