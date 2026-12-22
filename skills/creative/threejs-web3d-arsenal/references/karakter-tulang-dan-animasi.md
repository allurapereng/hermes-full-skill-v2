# Karakter ber-kerangka, tempelan tulang, dan lapis animasi (teruji di VPS)

Berlaku untuk model skinned (GLB/GLTF humanoid, Mixamo) di three.js. Angka di bawah datang dari model
`soldier.glb` (4 klip Idle/Run/Walk/TPose, tulang `mixamorig*`, ~1,8 m) yang dioptimasi
`gltf-transform` (2.160.468 B → 942.792 B, tekstur WebP).

## 1. Muat + klon yang aman

```js
const loader = new GLTFLoader();
loader.load(new URL("./karakter.glb", import.meta.url).href, (gltf) => {
  for (let i = 0; i < 12; i++) {
    const m = SkeletonUtils.clone(gltf.scene);      // clone() biasa merusak skinning bersama
    const mixer = new THREE.AnimationMixer(m);
    mixer.clipAction(gltf.animations.find(a => a.name.toLowerCase() === "run")).play();
    scene.add(m);
  }
});
```

Sajikan lewat HTTP; GLB tidak dimuat dari `file://`.

## 2. Enumerasi tulang, jangan menebak nama

three.js/GLTF **membuang titik dua** saat memuat: `mixamorig:Hips` menjadi `mixamorigHips`. Lookup bergaya
Mixamo karena itu mengembalikan `undefined` **tanpa galat apa pun**.

```js
const bones = {};
model.traverse(o => { if (o.isBone) bones[o.name] = o; });
for (const k of Object.keys(bones)) {                // normalisasi: terima dua gaya penulisan
  const nk = k.replace(/:/g, "");
  if (!bones[nk]) bones[nk] = bones[k];
}
// akses selalu bentuk tanpa titik dua:
bones["mixamorigHead"], bones["mixamorigSpine2"], bones["mixamorigRightUpLeg"]
```

Buktikan sekali: `console.error("TULANG", Object.keys(bones).length, Object.keys(bones).slice(0,6))`.

## 3. Tempelan pada tulang

Offset harus **lebih besar dari radius mesh induk**; kalau tidak, tempelan tergambar di dalam geometri
(tidak terlihat dan tanpa galat).

```js
const kepala = bones["mixamorigHead"];
if (kepala) {
  const bola = new THREE.Mesh(new THREE.SphereGeometry(0.212, 18, 14), kulitMat);
  bola.position.set(0, 0.04, 0.01); kepala.add(bola);
  for (const sx of [-0.055, 0.055]) {                // mata = geometri, terbaca dari semua sudut
    const putih = new THREE.Mesh(new THREE.SphereGeometry(0.042, 12, 10), putihMat);
    putih.position.set(sx, 0.06, 0.183); kepala.add(putih);
    const pupil = new THREE.Mesh(new THREE.SphereGeometry(0.021, 10, 8), pupilMat);
    pupil.position.set(sx, 0.06, 0.205); kepala.add(pupil);
  }
  const rambut = new THREE.Mesh(new THREE.SphereGeometry(0.221, 18, 14, 0, Math.PI*2, 0, Math.PI*0.56), rambutMat);
  rambut.position.set(0, 0.045, -0.01); kepala.add(rambut);
  console.error("TEMPELAN-KEPALA", kepala.children.length);   // bukti terpasang
}
```

Radius yang bekerja di model ini: bola kepala 0,212 + mata 0,183/0,205 → terbaca dari kamera broadcast
maupun follow. Radius kepala model asli ±0,15, jadi tempelan pada `z=0,13` **tenggelam**.

## 4. Lapis animasi: prosedural SETELAH mixer

`AnimationMixer.update(dt)` menulis rotasi tulang setiap frame; override prosedural harus ditulis
**sesudahnya** di loop yang sama, kalau tidak akan ditimpa klip rekaman.

```js
p.mixer.update(dt);
if (p.kickCd > 0) {                                     // tendangan
  const k = Math.min(1, p.kickCd / 0.42);
  p.bones["mixamorigRightUpLeg"].rotation.x = -1.55 * k;
  p.bones["mixamorigRightLeg"].rotation.x  =  0.55 * k;
  p.bones["mixamorigLeftArm"].rotation.x   =  0.95 * k;
}
p.phase = (p.phase || 0) + dt * (4.2 + kecepatan * 1.7); // ayunan lengan + putaran pinggul
const ayun = Math.sin(p.phase) * Math.min(0.9, 0.28 + kecepatan * 0.13);
if (p.kickCd <= 0) {
  p.bones["mixamorigLeftArm"].rotation.x  =  ayun;
  p.bones["mixamorigRightArm"].rotation.x = -ayun;
}
```

Nilai yang terbaca mata: ayunan lengan 0,28–0,9 rad mengikuti kecepatan · putaran pinggul ±0,14 rad ·
langkah naik-turun 0,04 m · tendangan 0,42 dtk (0,22 dtk terasa bukan tendangan) · selebrasi 2,2 dtk.
Selebrasi diterapkan pada GRUP **setelah** penyalinan posisi — kalau ditulis sebelum, `position.copy(pos)`
menghapus lompatannya.

## 5. Bukti karakter benar-benar tampil

1. `cdp_shot.py` (CDP, bukan `chrome --screenshot`) → hitung warna unik. Kanvas kosong ≈2.000 warna;
   halaman berisi karakter + tempelan terukur **103.176 warna**.
2. `cdp_konsol.py` → 0 pageerror (404 favicon & warning deprecasi boleh).
3. **Crop area karakter lalu perbesar 3×** sebelum dinilai: vision pada frame penuh cenderung melaporkan
   "tanpa fitur wajah" walau tempelan sudah benar; crop 921×729 memberi verdict yang stabil.