# Pipeline entri game 3D ber-tulang (three.js ESM + GLB)

Dipakai saat operator menolak render 2D/kapsul dan minta "orang main bola beneran". Semua aset lokal,
tidak ada jaringan saat runtime.

## 1. Aset yang diunduh sekali (disimpan di `game/`)

```bash
mkdir -p game/addons/loaders game/addons/utils
curl -sL -o game/three.module.js      https://unpkg.com/three@0.150.1/build/three.module.js
curl -sL -o game/addons/loaders/GLTFLoader.js   https://unpkg.com/three@0.150.1/examples/jsm/loaders/GLTFLoader.js
curl -sL -o game/addons/utils/SkeletonUtils.js  https://unpkg.com/three@0.150.1/examples/jsm/utils/SkeletonUtils.js
curl -sL -o game/addons/utils/BufferGeometryUtils.js https://unpkg.com/three@0.150.1/examples/jsm/utils/BufferGeometryUtils.js
curl -sL -o game/soldier.glb https://raw.githubusercontent.com/mrdoob/three.js/r150/examples/models/gltf/Soldier.glb
```

`Soldier.glb` (2,1 MB) berisi klip **Idle / Walk / Run / TPose** dan 68 node `mixamorig:*`.
Periksa isi glb tanpa three.js: baca chunk JSON (magic `glTF`, uint32 length) lalu cetak
`animations[].name` dan nama node — jangan menebak nama klip.

## 2. HTML: import map + loader

```html
<script type="importmap">{"imports":{"three":"./three.module.js","three/addons/":"./addons/"}}</script>
<script type="module">
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { clone as cloneSkinned } from "three/addons/utils/SkeletonUtils.js";
</script>
```

`three.min.js` (UMD r150) TIDAK bisa dipakai bersama GLTFLoader ESM. Kalau pakai ESM, seluruh skrip
harus `type="module"`; jangan campur keduanya dalam satu halaman.

## 3. Pemain = clone ber-skeleton, bukan satu model dipakai ulang

```js
const model = cloneSkinned(baseSquad);           // SkeletonUtils, bukan .clone() biasa
const mixer = new THREE.AnimationMixer(model);
const actions = Object.fromEntries(animations.map(c => [c.name, mixer.clipAction(c)]));
actions.Idle.play().setEffectiveWeight(1);       // mulai dari Idle

// ganti animasi: reset + weight 1 + crossFade, JANGAN set weight 0/1 berdua sambil play()
const to = actions[want].reset().setEffectiveWeight(1).play();
to.crossFadeFrom(actions[cur], 0.22, false); cur = want;
mixer.update(dt);                                 // dt nyata, bukan 0.016 tetap
```

Warna kit: `material.clone()` per pemain, `map = null`, `color = kit`, `transparent = false`,
`opacity = 1`. Tanpa itu model terlihat tembus pandang/ghost di screenshot.

## 4. Bukti bahwa model benar (tanpa perlu vision)

- `--dump-dom` → tidak boleh ada `SQUAD FAILED TO LOAD`; `id="clock"` harus berjalan (bukan `00:00`).
- Screenshot: hitung warna unik & persen gelap dengan PIL. Halaman berisi skuad menghasilkan puluhan ribu
  warna dan gelap ≈0–2%; halaman gagal hanya lapangan + HUD.

## 5. Screenshot ≤ 262144 B

Chrome headless 1280×720 PNG ≈ 500 KB. Kompres:

```python
from PIL import Image
im = Image.open(p).convert("RGB")
im.quantize(colors=256, method=Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG).save(p, optimize=True)
```

Hasil ±110 KB. Jalankan Chrome dengan `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`
agar WebGL jalan headless, dan `--virtual-time-budget=9000..12000` supaya glb selesai dimuat.

## 6. Sajian

`fetch('soldier.glb')` gagal di `file://`. Screenshot/uji harus lewat HTTP lokal
(`python3 -m http.server <port>` dari `game/`), dan matikan server dengan `kill $(cat pid)` — bukan `pkill`.
Platform make.fun menyajikan `out/` lewat HTTP, jadi entri tetap sah.

## 7. Jebakan yang sudah memakan waktu

- Agent yang menulis ulang halaman di sesi repo bisa menghasilkan `SQUAD FAILED TO LOAD` walau berkas glb ada:
  verifikasi dulu, jangan langsung submit; simpan backup versi terverifikasi sebelum menjalankan rebuild.
- `playwright` tidak selalu ada di python yang dipakai terminal; Chrome `--headless --screenshot` cukup untuk
  verifikasi cepat.
- Model tentara three.js adalah low-poly stylized — jangan menjualnya sebagai "realistis"; sebut apa adanya
  dan tawarkan jalur GLB+Mixamo kalau operator ingin lebih.
