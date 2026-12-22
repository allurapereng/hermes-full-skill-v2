# Render 3D nyata di VPS (three.js + Chrome headless)

Jalur ketiga di samping SVG prosedural dan API model gambar: **render sungguhan** (PBR + HDRI + DOF),
tanpa Blender, tanpa GPU. Terbukti menghasilkan berkas PNG di mesin ini.

## Struktur yang dipakai
```
/root/render3d/
  lib/three.module.js              three 0.160 (unpkg)
  lib/RGBELoader.js                HDRI → environment
  lib/RectAreaLightUniformsLib.js  wajib di-init sebelum RectAreaLight dipakai
  lib/postprocessing/{EffectComposer,RenderPass,ShaderPass,UnrealBloomPass,BokehPass,Pass,MaskPass}.js
  lib/shaders/{CopyShader,LuminosityHighPassShader,BokehShader,VignetteShader}.js
  assets/studio_1k.hdr             Poly Haven (CC0) — https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/1k/<id>_1k.hdr
  show.html / show2.html / show3.html   tiga tahap: dasar → area light → DOF+bloom
```

## Urutan perakitan yang benar
1. **Import map wajib** sebelum `<script type="module">`:
   `{"imports": {"three": "./lib/three.module.js", "three/addons/": "./lib/"}}` — tanpa ini `RGBELoader`
   melempar *"Failed to resolve module specifier three"* dan canvas tetap kosong.
2. `RectAreaLightUniformsLib.init()` dipanggil **sekali** sebelum membuat `RectAreaLight`, kalau tidak lampunya
   tidak menyala sama sekali.
3. `EffectComposer` mengimpor `./Pass.js` dan `./MaskPass.js` yang **tidak** ikut terunduh saat mengambil
   EffectComposer/RenderPass/BokehPass. Gejala: canvas kosong, screenshot ±5 KB, **tanpa pageerror**. Unduh keduanya.
4. Urutan pass: `RenderPass` → `BokehPass` → `UnrealBloomPass` → `ShaderPass(VignetteShader)`.
5. Renderer: `antialias:true`, `preserveDrawingBuffer:true` (wajib untuk screenshot), `VSMShadowMap`,
   `ACESFilmicToneMapping` exposure 1,05–1,15, `outputColorSpace = SRGBColorSpace`.

## Menjalankan + mengambil gambar
```bash
cd /root/render3d && python3 -m http.server 8813      # background, cek <title> dulu
```
```python
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/google/chrome/chrome",
        args=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    pg = b.new_page(viewport={"width":1024,"height":1024})
    pg.goto("http://127.0.0.1:8813/show3.html", wait_until="load")
    pg.wait_for_function("() => window.__SELESAI === true", timeout=60000)   # set flag setelah composer.render()
    pg.wait_for_timeout(2500)
    pg.screenshot(path="/tmp/3d.png")
```
Halaman wajib men-set `window.__SELESAI = true` setelah render final (termasuk di callback error HDRI),
kalau tidak tidak ada sinyal selesai dan screenshot diambil terlalu cepat (canvas hitam).

## Setelan yang menaikkan kelas (terukur lewat vision)
| perubahan | efek |
|---|---|
| `DirectionalLight` saja | skor vision 55 — "seperti latihan teknis" |
| + `RectAreaLight` key/fill/rim | highlight persegi panjang khas softbox, 55–60 |
| kamera 85 mm (fov 19–24) + hero tunggal + BokehPass + bloom 0,22 + vignette | **65** |
| roughness map prosedural (`CanvasTexture` noise 18–22) di semua material | menghilangkan kesan "material default three.js" |

Cacat yang masih tersisa pada 65 dan obatnya: banding/noise di area gelap (butuh akumulasi sampel + dither),
DOF kasar (perkecil aperture/maxblur), refleksi monoton (HDRI studio berpanel + satu area light sempit).

## Batas legal aset
HDRI/tekstur CC0 (Poly Haven, ambientCG) aman dipakai di entri bounty. Model dari marketplace berbayar
(TurboSquid, CGTrader, KitBash3D, Envato) **tidak** dipakai. Simpan atribusi di `assets/ATRIBUSI.md`
(nama aset + URL + lisensi) setiap kali menambah aset.

## Catatan akses sumber (diukur dari VPS ini)
Poly Haven API `200` (`/assets?t=hdris&c=studio`, `/files/<id>`), ambientCG API `200`, Kenney & Quaternius `200`.
Poly Pizza API `403` tanpa kunci (unduh manual). Meshy/Tripo/Rodin/CSM/Kaedim/Alpha3D/Sloyd butuh akun + kredit.
