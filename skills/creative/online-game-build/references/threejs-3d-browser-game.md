# Game 3D browser dengan three.js (satu berkas, tanpa jaringan)

Dipakai saat game 2D dinilai "kuno" dan bos minta pemain/penonton yang benar-benar
terlihat seperti orang. Semua di bawah terukur pada Chrome headless + SwiftShader
di VPS ini, three.js r150 (`build/three.min.js`, 669.884 B).

## 1. Kerangka halaman

```html
<script src="three.min.js"></script>
<script>
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 1.75));
  renderer.setSize(innerWidth, innerHeight);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputEncoding = THREE.sRGBEncoding;          // r150
  renderer.toneMapping = THREE.ACESFilmicToneMapping;     // jangan dilewat
  renderer.toneMappingExposure = 1.12;
</script>
```

Cahaya minimum yang membuat gambar tidak datar: `HemisphereLight(0.85–1.15)` +
`AmbientLight(0.45)` + satu `DirectionalLight` ber-`castShadow` (map 2048) +
satu `SpotLight` di atas lapangan. Tanpa ambient, tribun jadi hitam.

Lapangan: `PlaneGeometry(64, 44)` dengan `CanvasTexture` 1200×800 yang digambar
sendiri (14 pita rumput, garis putih, lingkaran tengah, kotak penalti, ~2.600 titik
wear). Satu tekstur canvas jauh lebih murah daripada banyak mesh garis.

## 2. Model manusia bersendi (inti dari "tidak kuno")

Hierarki grup; yang diputar hanya grup sendi:

```js
// bahu → siku → tangan
const shoulder = new THREE.Group(); shoulder.position.set(side*0.30, 1.48, 0);
const upper = new THREE.Mesh(new THREE.CapsuleGeometry(0.072, 0.24, 4, 10), skinMat);
upper.position.y = -0.16; shoulder.add(upper);
const elbow = new THREE.Group(); elbow.position.y = -0.30;
const fore = new THREE.Mesh(new THREE.CapsuleGeometry(0.064, 0.22, 4, 10), skinMat);
fore.position.y = -0.14; elbow.add(fore);
shoulder.add(elbow);

// pinggul → lutut → sepatu
const hip = new THREE.Group(); hip.position.set(side*0.13, 0.94, 0);
const knee = new THREE.Group(); knee.position.y = -0.36;
const boot = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.09, 0.30), bootMat);
boot.position.set(0, -0.40, 0.06); knee.add(boot);
hip.add(knee);
```

Badan: `CapsuleGeometry` untuk dada + pinggul + kotak bahu 0,56 — siluet
"orang", bukan pil. Kepala sphere 22 segmen + rambut (sphere terpotong
`phiLength 1,2`) + leher silinder. Nomor punggung: `PlaneGeometry(0.34,0.34)`
dengan `CanvasTexture` 128×128 di `z = -0.245`, `rotation.y = π`.

Variasi: 5 warna kulit per nomor, 2 warna rambut, tinggi/animasi berbeda per
`p.num` supaya tidak terlihat klon.

### Animasi lari (tanpa aset)

```js
const swing = Math.sin(p.run) * amp;
m.legL.rotation.x =  swing;  m.legR.rotation.x = -swing;
m.kneeL.rotation.x = Math.max(0, -Math.sin(p.run)) * (0.55 + amp);
m.kneeR.rotation.x = Math.max(0,  Math.sin(p.run)) * (0.55 + amp);
m.armL.rotation.x = -swing * 0.95;  m.armR.rotation.x = swing * 0.95;
m.elbowL.rotation.x = m.elbowR.rotation.x = -0.55 - Math.abs(swing) * 0.7;
```

`amp` naik dari 0,30 (diam) ke ~0,85 saat sprint; `p.run += dt * (2,2 + min(1, speed/6)*11)`.
Tendangan: `legR.rotation.x = -1.75·k`, `kneeR.rotation.x = 0.35·k`,
`chest.rotation.x = -0.22·k`, `armL.rotation.x = 0.95·k` dengan
`k = sin((1 - kick/0,22)·π)`.

Arah badan: `group.rotation.y = Math.atan2(vx, vz) + Math.PI` (model menghadap −z
karena nomor di punggung). Tanpa `+π`, pemain lari mundur.

Bayangan kontak: `CircleGeometry(0.46)` hitam `opacity 0.30`, `depthWrite:false`,
di `y = 0,015` — murah dan langsung menghilangkan kesan melayang.

## 3. Penonton: instanced, tapi harus kelihatan

```js
const bodies = new THREE.InstancedMesh(bodyGeo,
  new THREE.MeshBasicMaterial({ vertexColors: true }), total);   // tanpa cahaya
bodies.setColorAt(i, new THREE.Color(shirts[i % shirts.length]));
```

- 2 mesh instanced (badan capsule + kepala sphere), 5 baris × 44 × 4 sisi = 920 orang.
- Duduk **di atas** kotak tribun: `seat = 2.35 + baris * 0.95`. Kalau memakai
  tinggi baris lama (1,45 + 0,62·baris) mereka berada di belakang dinding tribun
  dan dirender sebagai siluet hitam.
- `MeshStandardMaterial` di tribun gelap = hampir hitam; `MeshBasicMaterial`
  + `vertexColors` + `instanceColor` menjaga warna kaus/kulit terbaca.

## 4. Kamera: detail = jarak, bukan poligon

| Mode | Posisi | Kesan |
|---|---|---|
| Siaran (default) | `y≈7,4 · z≈16,5 · FOV 34`, x mengikuti bola ×0,4 | pemain berbadan terbaca; dipakai untuk sampul |
| Taktis | `y≈26 · z≈20`, lihat (0,0,0) | bagus untuk menunjukkan formasi, pemain jadi titik — jangan untuk sampul |
| Ikuti pemain | `y≈6,2 · z≈+8` dari pemain | detail sendi terlihat; beri tombol `C` untuk berganti |

Kamera di-lerp (`k = 1 - 0,001^dt`) supaya tidak menyentak.

## 5. Tangkapan layar WebGL di Chrome headless

```bash
CH=/opt/google/chrome/chrome
$CH --headless --no-sandbox --hide-scrollbars \
  --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader \
  --window-size=1280,720 --virtual-time-budget=7000 \
  --screenshot=shots/1-kickoff.png \
  "file://$PWD/game/index.html?clock=74&score=1-1&poss=0.15&shot=6&shot2=4"
```

- Tanpa `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader` hasilnya
  hitam/kosong; `--use-gl=swiftshader` saja tidak cukup di Chrome versi sekarang.
- `--virtual-time-budget=7000` memberi waktu shader + satu-dua detik simulasi.
- Ukuran: 3D 1280×720 menghasilkan 95–200 KB (masih di bawah cap 262.144 B);
  kalau ada frame >250 KB, kuantisasi 256 warna + Floyd–Steinberg memotong ke
  ~100–110 KB tanpa merusak tampilan.
- **Port uji cepat basi — dan itu menipu.** Server `python3 -m http.server` dari sesi lama sering masih hidup; memakai ulang portnya menyajikan **proyek lain**, dan tangkapan layarnya memuat game yang bukan punya kita (gejala khas: pemeriksa gambar mendeskripsikan game pesawat, bukan sepak bola). Pilih port baru tiap render, buktikan isinya lebih dulu (`curl -s "http://127.0.0.1:$PORT/index.html" | grep -c "ANAZ"` harus ≥1), dan cari penyewa lama dengan `ss -ltnp | grep <port>` sebelum menuduh renderer.
- **Kanvas hitam belum tentu kode salah.** Jalur `chrome --screenshot` tidak selalu menyajikan frame WebGL (terukur: frame dari jalur itu 97,4% gelap dan hanya ~2.000 warna, sedangkan URL yang sama lewat CDP/Playwright berisi 255 warna dan <6% gelap). Ukur dulu — frame kosong punya warna unik rendah + mayoritas piksel gelap — lalu ambil ulang lewat Playwright/CDP sebelum mengubah apa pun di game.
- Saat memakai query `clock`, sembunyikan banner pembuka (`S.msgT = 0`,
  `feedEl.innerHTML = ""`), kalau tidak sampul memuat teks KICK-OFF besar.

## 6. Fisika tetap 2D, render 3D

Paling murah dan paling stabil: simpan `{x, z, vx, vz}` dan selesaikan tumbukan,
gawang, dan kepemilikan bola di bidang 2D; `THREE` hanya menggambar. Semua
aturan gameplay jadi bisa diuji tanpa renderer, dan determinisme (query string)
tetap mudah.

Gol: `|x| > FIELD_X && |z| < GOAL_W/2`; kiper: `z` di-lerp ke `z` bola dan
menyelamatkan bila `dist < 1,5` dan kecepatan bola > 8.

## 7. Naik ke model skinned (GLB + animasi rekaman)

Dipakai saat primitif bersendi masih dibaca "boneka". Ini jalur yang terbukti, dan
biayanya ~4 MB di `game/` (masih jauh di bawah cap 48 MiB).

**Vendor semuanya, jangan CDN.** three r150 tidak lagi menyediakan loader UMD, jadi
pindah ke ESM dengan import map lokal:

```bash
curl -sL -o game/three.module.js          https://unpkg.com/three@0.150.1/build/three.module.js
curl -sL -o game/addons/loaders/GLTFLoader.js        .../examples/jsm/loaders/GLTFLoader.js
curl -sL -o game/addons/utils/SkeletonUtils.js       .../examples/jsm/utils/SkeletonUtils.js
curl -sL -o game/addons/utils/BufferGeometryUtils.js .../examples/jsm/utils/BufferGeometryUtils.js
curl -sL -o game/soldier.glb https://raw.githubusercontent.com/mrdoob/three.js/r150/examples/models/gltf/Soldier.glb
```

```html
<script type="importmap">{ "imports": { "three": "./three.module.js", "three/addons/": "./addons/" } }</script>
<script type="module">
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { clone as cloneSkinned } from "three/addons/utils/SkeletonUtils.js";
</script>
```

**`.glb` diambil lewat fetch → HARUS disajikan HTTP.** Membuka `index.html` dari
`file://` gagal memuat skuad (origin null). Platform menyajikan `out/` lewat HTTP,
jadi entri aman; untuk tangkapan layar jalankan `python3 -m http.server <port>` di
folder `game/`, screenshot, lalu matikan server lewat PID (jangan `pkill`).

**Satu skuad, banyak salinan ber-skeleton.** Muat sekali, lalu per pemain:
`cloneSkinned(gltf.scene)` + `new THREE.AnimationMixer(clone)`. Jangan `scene.clone()`
biasa — skinned mesh hasilnya berbagi tulang dan semua pemain bergerak serempak.

```js
const model = cloneSkinned(baseSquad);
const mixer = new THREE.AnimationMixer(model);
const actions = Object.fromEntries(animations.map((c) => [c.name, mixer.clipAction(c)]));
const first = actions.Idle || actions.Run;
first.play(); first.setEffectiveWeight(1);
```

**Animasi: satu aksi aktif, transisi crossFade.** `mixer.update(dt)` harus memakai
`dt` frame nyata. Blending dua aksi dengan bobot sebelum `play()` memberi **T-pose**
(tidak ada aksi efektif) — gejalanya model kaku tangan terbuka, bukan error:

```js
const want = speed > 0.6 ? "Run" : "Idle";
if (actions[want] && p.cur !== want) {
  const from = actions[p.cur], to = actions[want];
  to.reset().setEffectiveWeight(1).play();
  if (from) to.crossFadeFrom(from, 0.22, false);
  p.cur = want;
}
actions[p.cur].setEffectiveTimeScale(p.cur === "Run" ? clamp(0.7 + speed / 8, 0.7, 1.8) : 1);
mixer.update(dt);
```

**Kit: clone material per pemain, dan matikan transparansi.** Model GLB sering punya
material `transparent`/`opacity` dari aslinya; diwarnai tanpa mematikannya membuat
pemain tampak hantu:

```js
o.material = o.material.clone();
if (o.material.map) o.material.map = null;      // warna kit rata, bukan tekstur tentara
o.material.color = new THREE.Color(kit);
o.material.transparent = false; o.material.opacity = 1; o.material.alphaTest = 0;
```

Nomor pemain: `THREE.Sprite` dengan `depthTest:false`, `y ≈ 2,42`, skala 0,5 —
sprite terbaca di atas badan pada kamera siaran, sementara plane di punggung
hilang saat model membelakangi kamera.

**Verifikasi screenshot:** muat GLB 2 MB butuh waktu — tunggu ≥9 dtk setelah `load`.
Chrome `--screenshot` menyembunyikan galat JS; ambil lewat Playwright dengan listener
`pageerror` dan tuntut **0 error** sebelum menyebut render berhasil. Kamera siaran
harus dilebarkan (y≈12,5 · z≈26 · FOV 40) agar 10 pemain masuk satu frame; kamera
dekat untuk sampul hanya menampilkan 1–2 pemain.

**Ringankan GLB sebelum dikirim (tanpa decoder tambahan):**

```bash
gltf-transform optimize soldier.glb soldier-opt.glb \
  --compress false --texture-compress webp        # 2.160.468 -> 942.792 B (terukur)
```

Tekstur WebP tetap dimuat three r150 yang hanya punya `GLTFLoader` + `SkeletonUtils`.
`gltf-transform optimize` mode penuh (draco 566 KB) atau `gltfpack -cc` (830 KB) memang
lebih kecil, tetapi butuh `DRACOLoader`/`MeshoptDecoder` di-vendor — pakai hanya kalau
`addons/` memuatnya.

**Detail menempel ke tulang:**

```js
const bones = {}; model.traverse((o) => { if (o.isBone) bones[o.name] = o; });
const spine = bones["mixamorig:Spine2"] || bones["mixamorig:Spine1"] || bones["mixamorig:Spine"];
if (spine) {                       // nomor punggung ikut animasi, bukan mengambang
  const plate = new THREE.Mesh(new THREE.PlaneGeometry(0.30, 0.36),
    new THREE.MeshStandardMaterial({ map: kitNumberTexture(num, kit), roughness: 0.75 }));
  plate.position.set(0, 0.08, -0.20); plate.rotation.y = Math.PI; spine.add(plate);
}
// kiper: sphere putih di tiap tulang tangan
for (const bn of ["mixamorig:LeftHand", "mixamorig:RightHand"]) {
  const h = bones[bn];
  if (h) h.add(new THREE.Mesh(new THREE.SphereGeometry(0.085, 10, 8), gloveMat));
}
```

**Aksi prosedural MENIMPA animasi rekaman — setel tulang SETELAH `mixer.update(dt)`:**

```js
p.mixer.update(dt);                        // mixer menulis rotasi tulang tiap frame
if (p.kickCd > 0) {                        // tendangan
  const k = Math.max(0, Math.min(1, p.kickCd / 0.28));
  p.bones["mixamorig:RightUpLeg"].rotation.x = -1.55 * k;
  p.bones["mixamorig:RightLeg"].rotation.x    =  0.55 * k;
  p.bones["mixamorig:LeftArm"].rotation.x     =  0.95 * k;   // lengan menyeimbangkan
}
if (p.celebrate > 0) {                     // selebrasi gol
  p.celebrate -= dt;
  p.group.position.y = Math.abs(Math.sin(performance.now() / 1000 * 6)) * 0.42;
  p.group.rotation.y += dt * 6.5;
}
```

Urutannya yang penting: nilai sebelum `mixer.update` langsung tertimpa, dan `group.position.y`
harus diset setelah penyalinan posisi tiap frame atau pemain "tenggelam" kembali ke tanah.

## 8. Batas yang harus disebut jujur

Gaya primitif bersendi masih **low-poly prosedural**; jalur GLB (bagian 7) menaikkan
ini ke animasi rekaman, tetapi tetap bukan realisme komersial. Jangan menjanjikan
"realistis" tanpa menyebut sumber model, lisensi, dan ukuran yang ditambahkan.
