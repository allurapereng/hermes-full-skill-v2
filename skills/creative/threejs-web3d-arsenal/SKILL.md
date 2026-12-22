---
name: threejs-web3d-arsenal
description: 'Use when building or proving web three.js 3D scenes.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# three.js Web 3D Arsenal

Arsenal untuk membuat **dan membuktikan** scene 3D web dengan three.js di VPS tanpa GPU
(WebGL lewat SwiftShader). Semua angka di skill ini **terukur di VPS ini** (2026-12-08,
node 26, Python 3.14, tanpa GPU) pada halaman yang benar-benar dirender lewat CDP:
three.min.js vendored (r160) dan contoh isometrik WebGL dari repo upstream.

## When to Use

- Bos minta **halaman 3D / visualisasi 3D / game three.js** dan hasilnya harus terlihat.
- Halaman three.js sudah ada tapi **kanvas kosong / hitam / statis** saat ditangkap.
- Perlu **memilih repo/skill upstream** yang layak dipakai (lisensi, bahasa, bintang, terakhir push).
- Perlu **membuktikan** render 3D ke juri/reviewer dengan angka (warna unik, byte, fps, galat).
- BUKAN untuk ilusi 3D di gambar 2D (itu `illustration-3d-master`) dan bukan optimasi berkas GLB (itu `3d-asset-pipeline`).

- Bukan untuk: ilusi 3D 2D (`illustration-3d-master`), optimasi GLB (`3d-asset-pipeline`), atau mockup tanpa ukuran render.

## Prosedur (numbered)

1. **Verifikasi repo sebelum mengutip.** `curl -s https://api.github.com/repos/<owner>/<repo>`.
   200 → catat bahasa, bintang, `spdx_id`, `pushed_at`. 404 → **tulis apa adanya**, jangan mengarang.
2. **Klon dangkal + ukur.** `git clone --depth 1`, lalu `du -sh` + `find -type f | wc -l`; baca
   README, LICENSE, dan struktur. Cek apakah memuat contoh yang **jalan sendiri**: `index.html`,
   `package.json`, `*.glb`, atau `import 'three'` (yang terakhir butuh bundler).
3. **Pilih jenis contoh.** Contoh yang mengimpor `three` telanjang (`import ... from 'three'`)
   butuh Vite + `node_modules` → tidak jalan dari `http.server`. Contoh **satu berkas mandiri**
   (inline `<script>`, tanpa CDN) jalan langsung; kalau tidak ada, **tulis contoh minimal sendiri**
   memakai three.min.js vendored dengan pola repo itu.
4. **Sediakan halaman lewat HTTP (bukan file://).** GLB/modul gagal dimuat dari file://.
   Pakai port **acak** dan **buktikan isinya** sebelum percaya gambar (lihat pitfall port).
5. **Tangkap lewat CDP, bukan `chrome --screenshot`.** `chrome --screenshot` memberi kanvas WebGL
   KOSONG (~2.000 warna); CDP `Page.captureScreenshot` memberi frame nyata (**>8.000 warna**).
   Tunggu 10–12 dtk untuk scene berat/GLB.
6. **Ukur + lihat.** Hitung warna unik & persen gelap dari PNG, baca galat konsol, **buka gambarnya**
   (vision) — ukuran berkas bukan bukti isi.
7. **Laporkan angka** (warna, byte, galat) apa adanya; jangan klaim "berjalan" tanpa ukuran.

## Gerbang mutu (angka, bukan selera)

| Gerbang | Ambang | Cara ukur |
|---|---|---|
| Warna unik / frame | **> 8.000** (kanvas kosong ≈ 2.000) | `len(PIL.Image.getcolors(10**7))` |
| Piksel gelap (scene latar gelap) | beri konteks latar; blank canvas = >90% gelap | % piksel `r+g+b < 45` |
| Byte per tangkapan | **≤ 262.144 B** (batas platform) | `stat -c %s` |
| fps (SwiftShader, 1280×720) | ≥ 20 untuk scene interaktif; ≥ 1 sudah "hidup" | probe rAF 2 dtk lewat CDP |
| Jumlah objek / segitiga | sesuai anggaran; InstancedMesh = 1 draw call untuk N salinan | `scene.traverse` + `geometry.index.count/3` |
| Galat JS | **0 pageerror** (warning deprecasi & 404 favicon boleh) | `cdp_konsol.py` |

Angka nyata terukur di VPS ini (1280×720 kanvas, SwiftShader):

| Halaman | warna unik | byte | gelap | fps | objek | segitiga | galat |
|---|---|---|---|---|---|---|---|
| three.min.js vendored (r160), scene tone-map ACES | **18.728** | 182.758 | 43% (latar gelap by design) | **32,7** | 23 | 18.240 | 0 pageerror |
| contoh WebGL isometrik `anatomy/ripple-tank` (shader berat) | 367 (garis isometrik) | 113.421 | 47% | 2,5 | — | — | 0 pageerror |

Kesimpulan: shader isometrik berat berjalan ~2,5 fps di SwiftShader — **anggarkan** itu untuk VPS
CPU-only (bukan 60 fps). Scene primitif + ACES memberi 32,7 fps.

## Perintah teruji

```bash
# 1. Verifikasi repo (404 = tulis apa adanya)
curl -s https://api.github.com/repos/viettranx/3dviz-pro-max | python3 -c "import sys,json;d=json.load(sys.stdin);print(d['full_name'],(d.get('license') or {}).get('spdx_id'),d['stargazers_count'],d['pushed_at'])"

# 2. Sajikan halaman di port acak LALU buktikan isinya (port bisa ditempati sesi lama)
cd folder-game && python3 -m http.server 8791 --bind 127.0.0.1 &
curl -s http://127.0.0.1:8791/index.html | grep -c "<penanda judul>"     # harus ≥ 1
ss -ltnp | grep :8791

# 3. Screenshot WebGL lewat CDP (BUKAN chrome --screenshot)
CDP_PORT=9333 /root/hermes3d/venv/bin/python /root/hermes3d/cdp_shot.py http://127.0.0.1:8791/index.html shot.png 12

# 4. Galat konsol + exception halaman
CDP_PORT=9711 /root/hermes3d/venv/bin/python /root/hermes3d/cdp_konsol.py http://127.0.0.1:8791/index.html 8

# 5. Ukur warna unik + persen gelap
/root/hermes3d/venv/bin/python -c "from PIL import Image;im=Image.open('shot.png').convert('RGB');c=im.getcolors(10**7);px=list(im.getdata());print('uniq',len(c),'gelap%',round(100*sum(1 for r,g,b in px if r+g+b<45)/len(px),2))"
```

## Referensi

- `references/sumber-repo.md` — 3 repo 3D WEB terverifikasi (stars, bahasa, lisensi, pushed_at,
  isi nyata) + catatan yang harus diwaspadai saat mengutipnya.
- `references/resep-threejs.md` — resep halaman one-file yang teruji: vendored three.min.js,
  seeded RNG, InstancedMesh, ACES, HUD HTML, probe fps CDP.
- `references/lisensi.md` — teks & implikasi lisensi MIT ketiga repo + aturan kutip.
- `references/karakter-tulang-dan-animasi.md` — model skinned: klon SkeletonUtils, enumerasi/normalisasi nama
  tulang, tempelan pada tulang (offset > radius induk), lapis animasi prosedural setelah `mixer.update`, bukti crop 3×.
- Lihat juga `online-game-build` (loop waktu tetap, HUD, bukti smoke) dan `3d-asset-arsenal` (GLB).

## Jebakan

- **`chrome --screenshot`**: memberi kanvas WebGL kosong (~2.000 warna); pakai CDP `Page.captureScreenshot` (>8.000 warna).
- **Port dipakai sesi lama**: pakai port acak lalu buktikan isinya (`curl | grep -c`, `ss -ltnp | grep :PORT`).
- **`file://`**: GLB/modul gagal dimuat; selalu sajikan lewat HTTP.
- **Contoh `import ... from 'three'`**: butuh bundler; pilih berkas mandiri atau tulis contoh minimal dengan three.min.js vendored.
- **Shader berat**: ~2,5 fps di SwiftShader (1280×720); jangan janji 60 fps untuk VPS CPU-only.
- **Repo 404**: tulis apa adanya, jangan mengarang bintang/lisensi/pushed_at.
- **Ukuran berkas bukan bukti isi**: buka gambarnya (vision); cek pageerror 0.
- **GLB di atas batas**: ≤262.144 B per tangkapan; kompres/redam dulu.

## Sumber

- https://threejs.org/docs/ — API scene, renderer, material, InstancedMesh.
- https://github.com/mrdoob/three.js — rilis, contoh, lisensi MIT.
- https://chromedevtools.github.io/devtools-protocol/ — `Page.captureScreenshot`, Runtime/Log untuk galat.
- https://developer.chrome.com/docs/web-platform/webgpu — konteks WebGL/WebGPU dan SwiftShader di headless.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/pitfall-gejala-obat.md` — Pitfall (GEJALA + OBAT)
