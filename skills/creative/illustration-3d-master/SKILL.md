---
name: illustration-3d-master
description: 'Use when an image must read as luxury 3D, not clip-art.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Ilustrasi 3D mewah — prosedural & prompt

## When to Use — kapan dipakai

- Kartu berita, thumbnail game, poster, stiker, atau aset panel yang harus terlihat **3D mahal** (bervolume, bercahaya, bermaterial) — bukan ikon datar.
- Pengguna minta ilustrasi "3D", "render", "luxury", "material kaca/logam", atau "bukan clip-art" untuk satu hero/game/poster.
- Plat prosedural 2.5D masih terbaca datar dan perlu ditingkatkan ke render nyata (three.js + Chrome headless).
- Butuh prompt/model untuk ilustrasi 3D (`leo.py --buat/--edit`) atau render PBR/HDRI di VPS tanpa Blender.
- Bukan untuk: grid berita padat teks 13 kartu (lihat bagian "Kapan JANGAN dipakai"), ikon datar/line-icon, UI flat, atau pekerjaan non-gambar.

## Hukum yang membuat "3D" terbaca (ambang, bukan selera)
```
1. TIGA MUKA per objek: atas +24% terang · kiri +8% · kanan −16% (satu sumber cahaya: kiri-atas)
2. HIGHLIGHT specular kecil di sudut terdekat cahaya (elips 18% putih)
3. AMBIENT OCCLUSION 10% gelap di pertemuan objek dengan alas
4. BAYANGAN JATUH elips 16% blur 6 px ke kanan-bawah
5. MATERIAL konsisten per kartu: KACA (isi 62%, tepi 1 px putih 22%, kilau diagonal 8%)
   · LOGAM (gradasi 3 stop + highlight 2 px di tepi atas) · KERTAS (rata + tepi gelap + AO bawah)
6. GRADASI hanya di dalam plat ilustrasi (radial 22% tengah → 4% tepi), TIDAK di seluruh halaman
7. DATA-VIZ ikut 3D: garis tren = tabung 2 garis sejajar + highlight tengah; node = bola bergradasi;
   bar = balok tiga muka
8. Plat = 38% tinggi kartu; objek mengisi 70–80% lebar plat
```
Dilarang: outline tebal, satu muka datar, bayangan keras hitam, neon, lebih dari 14 warna, teks di dalam gambar.

## Tiga jalur eksekusi
**A. Prosedural (selalu bisa, tanpa API)** — SVG/Canvas/PIL: bangun poligon tiga muka + `<linearGradient>`
per muka, `<radialGradient>` untuk alas, `<ellipse>` blur untuk bayangan, `<circle>` gradasi untuk node.
Diuji di `repo-news-image-20261126` (v22–v24) dan `/brain/hermes/web_projects/world-in-one-day/script.js`
(fungsi `art()`).

**B. Model gambar via API** — `/root/leonardo/leo.py --buat/--edit` (Leonardo v2, `seedream-4.5`).
Cek `leo.py --cek` DULU: bila `apiSubscriptionTokens` null, semua panggilan 402 — jangan menjanjikan hasil.
`app.leonardo.ai` diblok Vercel checkpoint dari IP VPS (429), jadi jalur sesi web tidak tersedia.

**C. Render nyata di VPS (three.js + Chrome headless)** — PBR + HDRI + RectAreaLight + DOF, tanpa Blender.
Resep lengkap (import map, `Pass.js`/`MaskPass.js` yang hilang, flag swiftshader, flag `window.__SELESAI`,
setelan yang menaikkan skor 55 → 65): `references/threejs-render-vps.md`. Cocok bila plat prosedural masih
terbaca datar; biayanya ±3 menit per plat, jadi hitung dulu apakah deadline mengizinkan.

## Kapan JANGAN dipakai (bukti terukur)

Plat 3D mewah **merugikan** halaman berita padat teks. Diukur pada bounty news-image: kartu datar tiga hero
= 97,47; plat 2.5D = 93,91; plat 3D tiga muka + kaca/logam = 93,22. Penilai membaca keterbacaan lebih dulu —
gradasi dan specular menambah derau pada teks 9–13 px.

Aturan turunan:
- pakai 3D untuk **game, poster, stiker, atau satu hero tunggal** — bukan untuk grid 13 kartu;
- ilustrasi 3D tidak menambah skor apa pun pada bounty bermetrik (kompresi, kecepatan diff, ukuran berkas);
- sebelum menambah material/kedalaman, tanya: apakah objek ini dibaca pada 300 px? Bila tidak, datarkan.

## Alur kerja

1. Pilih jalur: A (SVG/PIL, selalu bisa) → B (`leo.py`, cek langganan dulu) → C (three.js, ±3 menit/plat).
2. Tetapkan satu material per kartu (kaca/logam/kertas) dan satu sumber cahaya kiri-atas.
3. Bangun tiga muka + highlight + AO + bayangan jatuh; pastikan plat 38% tinggi kartu dan objek 70–80% lebar.
4. Untuk jalur C, ikuti resep di `references/threejs-render-vps.md` (import map, pass order, flag Chrome).
5. Ukur gerbang: ≥3 tingkat kecerahan per objek, ≥6 warna unik, ≥1 highlight, ≥1 bayangan jatuh.
6. Verifikasi dengan membaca hasil secara visual/vision; bila objek tetap datar pada 300 px, datarkan.

## Perintah nyata

```bash
# Jalur B: cek langganan SEBELUM menjanjikan gambar
python3 /root/leonardo/leo.py --cek
python3 /root/leonardo/leo.py --buat --prompt "..." --ref ...

# Jalur C: sajikan halaman render lalu ambil screenshot
cd /root/render3d && python3 -m http.server 8813
```

```python
# Jalur C: screenshot via Playwright setelah flag selesai diset
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/google/chrome/chrome",
        args=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    pg = b.new_page(viewport={"width": 1024, "height": 1024})
    pg.goto("http://127.0.0.1:8813/show3.html", wait_until="load")
    pg.wait_for_function("() => window.__SELESAI === true", timeout=60000)
    pg.wait_for_timeout(2500)
    pg.screenshot(path="/tmp/3d.png")
```

## Struktur otak
`/brain/hermes/3d_master/` — `skill_tree_3d.json` (10 kategori × 10 = 100 skill Lv1), `patterns.json`
(tiga muka, material, cahaya), `prompt_library.md` (prompt siap pakai), `success_recipes.md` (ambang ≥95),
`mistakes_3d.md` (jebakan), `style_mastery.json`, `version_3d.txt`.

## Gerbang sebelum dipakai di entri
Ukur, jangan menilai dengan mata: setiap plat harus punya **≥3 tingkat kecerahan per objek**, **≥6 nilai warna
unik** (bukti gradasi), **≥1 highlight** dan **≥1 bayangan jatuh**. Gagal satu = masih clip-art.

## Jebakan

- Jalur B: bila `apiSubscriptionTokens` null, semua panggilan 402 — cek `--cek` dulu, jangan janjikan hasil.
- `app.leonardo.ai` kena Vercel checkpoint (429) dari IP VPS; jalur sesi web tidak tersedia.
- Jalur C tanpa **import map** → `RGBELoader` gagal "Failed to resolve module specifier three", canvas kosong.
- `RectAreaLightUniformsLib.init()` wajib dipanggil sekali sebelum `RectAreaLight`; kalau tidak lampu tidak menyala.
- `EffectComposer` mengimpor `./Pass.js` dan `./MaskPass.js` yang tidak ikut terunduh; gejala canvas kosong, screenshot ±5 KB, **tanpa pageerror**.
- Halaman harus men-set `window.__SELESAI = true` setelah render final (termasuk saat HDRI error), kalau tidak screenshot diambil terlalu cepat.
- Renderer butuh `preserveDrawingBuffer:true` untuk screenshot.
- Jangan memakai 3D pada grid berita padat teks — skor terukur turun (97,47 → 93,22).

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Periksa PNG hasil: ukuran file wajar (bukan ±5 KB kosong) dan hitung ≥3 kecerahan/≥6 warna/≥1 highlight/≥1 bayangan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://threejs.org/docs/ — API three.js (WebGLRenderer, RectAreaLight, EffectComposer).
- https://threejs.org/manual/ — manual render, material, dan post-processing.
- https://polyhaven.com/a/studio_small_03 — HDRI studio CC0 yang dipakai sebagai environment.
- https://github.com/mrdoob/three.js/blob/dev/examples/jsm/postprocessing/EffectComposer.js — sumber pass composer (ketergantungan Pass/MaskPass).
