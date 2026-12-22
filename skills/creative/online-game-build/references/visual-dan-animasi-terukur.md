# Visual & animasi terukur (game 3D browser) — angka yang sudah terbukti

Semua angka dari satu kanvas 3D 1280×720 di VPS tanpa GPU (SwiftShader, three.js vendored).
Dipakai saat bos bilang "warna dan animasi sangat buruk" — jangan menebak, ubah nilai ini lalu ukur ulang.

## 1. Palet & cahaya: sebelum → sesudah

| Elemen | Sebelum (pucat) | Sesudah (terbaca) |
|---|---|---|
| `scene.background` | `0x05080f` (hitam pekat) | `0x0a1c33` (biru malam) |
| `Fog` | `(0x05080f, 95, 210)` | `(0x0a1c33, 90, 205)` |
| `HemisphereLight` | `(0xbfd9ff, 0x14321f, 1.1)` | `(0xd8ecff, 0x1f5c33, 1.45)` |
| `AmbientLight` | `0.4` | `0.62` |
| `DirectionalLight` (matahari) | `(0xffffff, 1.5)` | `(0xfff6e0, 1.85)` |
| `SpotLight` (lampu sorot) | `1.3` | `1.7` |
| Material tribun | `0x111c2d`, `0x16243a` | `0x1d3054`, `0x27416e` |
| Kit tim A / B / kiper | `0x2f7bff` / `0xff4d6d` / `0xffd23f` | `0x1f6bff` / `0xff2b52` / `0xffd400` |

Hasil terukur pada frame kamera siaran: **gelap 6,3 % → 0,5 %**, **luminansi rata-rata 168,9 → 185,1**,
warna unik 32.676 → 103.176 (angka terakhir setelah wajah + kerumunan foto masuk).

Gerbang: **piksel nyaris hitam (`r+g+b < 45`) ≤ 5 %** dan **warna unik > 10.000** untuk frame yang
benar-benar berisi. Kanvas gagal ≈ 2.000 warna.

## 2. Kerumunan penonton: dua jalur, keduanya sah

- **Mesh instanced** (mis. 880 orang: capsule + sphere) — murah, tapi mudah tenggelam jadi siluet hitam;
  dudukkan di ATAS tribun (`y = 2,35 + 0,95·baris`) dan pakai material tanpa cahaya + `instanceColor`.
- **Sprite foto kerumunan** (4 bidang 64×8,2 m, tekstur 768² ±200 KB hasil generator gambar) — paling ramai
  per byte dan murah di CPU. Tambahkan goyangan halus (`position.y = y0 + sin(t·2,1 + fase)·0,07`) supaya
  tidak terbaca "tembok statis"; jangan klaim "penonton bersorak" bila hanya bergoyang.

## 3. Animasi: nilai yang terbaca mata

Lapis prosedural di atas klip rekaman (`Idle`/`Run`) — tulis SETELAH `mixer.update(dt)`:

| Gerak | Nilai | Catatan |
|---|---|---|
| Ayunan lengan | `±(0,28 … 0,9) rad` ∝ kecepatan | kiri `+ayun`, kanan `-ayun` |
| Putaran pinggul | `±0,14 rad` | fase sama dengan langkah |
| Langkah naik-turun | `0,04 m` | `|sin(phase)|` |
| Fase langkah | `phase += dt · (4,2 + kecepatan·1,7)` | makin cepat saat sprint |
| Tendangan | `0,42 dtk` (wind-up) | 0,22 dtk terbaca sebagai kedutan, bukan tendangan |
| Sudut tendangan | pinggul `-1,55 rad`, lutut `+0,55 rad`, lengan kiri `+0,95 rad` | kaki kanan menyentak |
| Selebrasi | `2,2 dtk`, lompat `|sin(t·6)|·0,42`, putar `+6,5 rad/dtk` | terapkan pada GRUP sesudah `position.copy(pos)` |

## 4. Cara mengukur tiap perubahan (jangan pakai mata saja)

```bash
# frame nyata (jangan chrome --screenshot)
CDP_PORT=9401 /root/hermes3d/venv/bin/python /root/hermes3d/cdp_shot.py "http://127.0.0.1:$PORT/index.html?clock=74" /tmp/a.png 13
```

```python
from PIL import Image
im = Image.open('/tmp/a.png').convert('RGB'); cols = im.getcolors(10**7)
tot = im.size[0]*im.size[1]; px = list(im.getdata())
dark = sum(1 for r,g,b in px if r+g+b < 45)
lum = sum(0.2126*r + 0.7152*g + 0.0722*b for r,g,b in px)/tot
print('warna', len(cols), 'gelap%', round(100*dark/tot,1), 'luminansi', round(lum,1))
```

Bandingkan sebelum/sesudah dalam satu gambar bertumpuk (label teks ditulis lewat PIL) — gambar itulah
bukti yang diminta bos, bukan narasi.

## 5. Yang TIDAK boleh diklaim dari tangkapan diam

Empat frame pada detik berbeda tetap identik (headless menyajikan frame pertama untuk WebGL). Jadi:
sebut eksplisit bahwa frame diam tidak membuktikan gerak; bila bos minta bukti gerak, pakai
`Page.startScreencast` (CDP) untuk merekam GIF/video beberapa detik.
