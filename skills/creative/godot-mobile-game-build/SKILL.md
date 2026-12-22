---
name: godot-mobile-game-build
description: "Use when exporting a Godot game to an Android APK."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Godot Mobile Game Build

Bangun, buktikan, dan kirim game **Godot** (bukan halaman browser) sampai jadi
APK Android yang bisa dipasang — seluruhnya headless dari VPS tanpa GPU. Skill
ini soal rantai alat dan buktinya; aturan platform/entri ada di
`makefun-rules-gate`, pola rupa juara di `makefun-game-dna`, dan game browser di
`online-game-build`.

## Pemicu (When to Use)

- Bos minta game untuk **Android/HP** (bounty "mobile game prototype", APK, Godot disebut di brief).
- Perlu **export APK** dari proyek yang sudah ada, atau membuktikan build-nya benar tanpa perangkat.
- Perlu **rekaman video gameplay** dari game yang tidak bisa dibuka di desktop.
- Perlu **angka kinerja yang jujur** untuk laporan (draw call, memori, frame time).

**Bukan untuk:** target halaman browser tanpa APK -> `online-game-build`; aturan penilaian bounty -> `makefun-rules-gate`; pola rupa juara -> `makefun-game-dna`.

## Alur kerja

1. Kunci versi engine + catat bukti (`godot --version`) — pilih rilis stabil matang, bukan yang baru terbit kemarin.
2. Pasang toolchain headless (editor + template export + Android SDK/JDK 17) — lihat `references/2-toolchain-headless-editor-template-sdk.md`.
3. `godot --headless --path game --import` sekali sebelum apa pun; tanpa ini `.godot/imported` kosong dan export gagal.
4. Jalankan dengan software renderer: `LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=llvmpipe xvfb-run ... --rendering-driver opengl3`.
5. Buktikan gameplay dengan demo yang menekan tombol asli (`-- --demo`), bukan hanya scene terbuka.
6. Rekam video (`--write-movie out.avi --fixed-fps 30`), lalu benchmark dua jalur dan tulis apa adanya.
7. Export APK dengan keystore di luar repo (pola `templates/build_apk.py`), lalu verifikasi tanda tangan + manifest + isi.
8. Periksa lisensi aset, higiene deliverable (hash, ukuran, tanpa kredensial), baru lapor.

## Perintah nyata

```bash
curl -s "https://api.github.com/repos/godotengine/godot/releases?per_page=8" \
  | python3 -c "import json,sys; [print(r['tag_name'], r['published_at']) for r in json.load(sys.stdin)]"
godot --version
godot --headless --path game --import
godot --path game -- --demo --demo-verbose
godot --path game -- --benchmark 20 --benchmark-out bench.json
godot --path game --write-movie out.avi --fixed-fps 30 -- --demo --demo-verbose
LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=llvmpipe xvfb-run -a -s "-screen 0 1280x720x24" \
  godot --path game --rendering-driver opengl3 -- --demo
JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 godot --headless --path game --export-release "Android" build/game.apk
python3 game/tools/build_apk.py build/game.apk
unzip -l build/game.apk | head -20
apksigner verify --print-certs build/game.apk
aapt2 dump badging build/game.apk | head -5
```

## Jebakan

- `--import` dilewati -> export gagal dengan aset hilang / `.godot` belum ada; jalankan sekali secara headless.
- Template export belum ada atau versi beda dengan editor -> `--export-release` gagal; pasang template yang cocok versi.
- Forward+/Vulkan tidak punya jalur software layak di VPS -> selalu `opengl3` (gl_compatibility) untuk render headless.
- JAVA_HOME menunjuk JDK salah -> gradle/apksigner gagal; pakai JDK 17.
- Keystore ditaruh di repo -> bocor; salin proyek ke scratch, suntik keystore di salinan.
- FPS llvmpipe dilaporkan sebagai FPS HP -> salah; sebut string renderer + anggap sebagai batas bawah.
- `apksigner`/`aapt2` tidak ditemukan -> Android build-tools belum di PATH; export APK belum terverifikasi.

## 0. Urutan kerja (jangan dibalik)

1. Kunci **versi engine** + catat buktinya (§1).
2. Pasang toolchain headless (§2).
3. `--import` sekali sebelum menjalankan apa pun (§3).
4. Jalankan/render di VPS tanpa GPU (§4).
5. Buktikan gameplay dengan **demo yang menekan tombol asli** (§5).
6. Rekam video (§6).
7. Benchmark dua jalur, tulis apa adanya (§7).
8. Export APK — keystore **di luar** repo (§8).
9. Verifikasi APK: tanda tangan, manifest, isi (§9).
10. Aset + lisensi (§10), higiene deliverable (§11), baru lapor.

## 1. Kunci versi engine, rekam buktinya

Jangan tebak versi. Baca rilis dari API dan sebutkan angka ukurannya:

```bash
curl -s "https://api.github.com/repos/godotengine/godot/releases?per_page=8" \
  | python3 -c "import json,sys; [print(r['tag_name'], r['published_at'], [a['name'] for a in r['assets']][:3]) for r in json.load(sys.stdin)]"
```

Aturan pemilihan: **pakai rilis stabil yang sudah matang, bukan yang terbaru
baru saja terbit**. Sebut alasannya satu baris di laporan ("4.7.2 stabil
matang; rilis X baru beberapa hari"). Setelah editor terpasang, bukti wajib:

```bash
godot --version        # -> 4.7.2.stable.official.ed1daf0bf
```

## 4. Render & jalankan tanpa GPU

```bash
LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=llvmpipe \
xvfb-run -a -s "-screen 0 1280x720x24" \
godot --path game --rendering-driver opengl3 -- --demo
```

- `--rendering-driver opengl3` (gl_compatibility) memakai llvmpipe; forward+/Vulkan
tidak punya jalur software yang layak.
- Angka fps dari llvmpipe = **batas bawah**, bukan ramalan fps HP. Selalu sebut
  string renderer-nya (`llvmpipe (LLVM …)`) bersama angkanya.

## Referensi

- `references/toolchain-dan-export-android.md` — blok `export_presets.cfg` yang
  terbukti, urutan verifikasi APK, dan pembacaan ukuran APK per komponen.
- `references/demo-otomatis-dan-rekaman.md` — bentuk tabel fase, pure-pursuit
  look-ahead untuk fase mengemudi, penanganan macet, dan alur rekaman video.
- `templates/build_apk.py` — pengekspor yang menyalin proyek ke scratch lalu
  menyuntik keystore di salinan; pohon asli tetap bebas kredensial.
- `online-game-build` — kalau targetnya halaman browser, bukan APK.
- `solo-game-dev-studio` — pemilihan engine dan cakupan proyek.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/12-jebakan-godot-gejala-sebab-perbaikan.md` — 12. Jebakan Godot (gejala → sebab → perbaikan)

## Rujukan lanjutan

- `references/2-toolchain-headless-editor-template-sdk.md`
- `references/5-buktikan-gameplay-dengan-demo-yang-menekan.md`
- `references/9-verifikasi-apk-tanda-tangan-manifest-isi.md`
- `references/8-export-apk-keystore-di-luar-repo.md`
- `references/7-benchmark-jujur-dua-jalur-satu-tabel.md`
- `references/3-jalankan-import-dulu.md`
- `references/10-aset-lisensi.md`
- `references/11-higiene-deliverable-hitungan-hash.md`
- `references/6-rekam-video-movie-maker.md`

## Sumber

- https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_android.html — preset export Android, keystore, SDK path
- https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html — `--headless`, `--import`, `--path`
- https://github.com/godotengine/godot/releases — tag rilis + aset template
- https://docs.godotengine.org/en/stable/tutorials/animation/creating_movies.html — `--write-movie`, `--fixed-fps`
