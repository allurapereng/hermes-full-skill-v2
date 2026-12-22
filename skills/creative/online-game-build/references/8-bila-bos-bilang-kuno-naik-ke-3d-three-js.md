# 8. Bila bos bilang "kuno": naik ke 3D three.js

## 8. Bila bos bilang "kuno": naik ke 3D three.js

Bentuk 2D (lingkaran berangka sebagai pemain) selalu dibaca "kuno" dan ditolak,
sebagus apa pun HUD-nya. Yang diminta adalah orang yang benar-benar bergerak:
model berbadan dengan sendi, stadion, kamera siaran. Resep lengkap di
`references/threejs-3d-browser-game.md`; aturan yang paling menentukan hasil:

- **Vendor `three.min.js` di `game/`** (r150 punya `CapsuleGeometry`), tanpa CDN,
tanpa impor modul — satu `<script src="three.min.js">` lalu satu `<script>` permainan.
- **Sendi dua segmen**: bahu→siku→tangan, pinggul→lutut→sepatu. Satu segmen
  per anggota badan selalu terlihat seperti blok. Simpan grup sendi di objek model
  (`elbowL`, `kneeR`, …) dan putar di animasi.
- **Lutut menekuk hanya saat kaki diayun ke depan** (`max(0, sin)`), bukan
  dua-duanya; lengan berlawanan fase. Itu yang membuat siluet terbaca "lari".
- **Detail dibaca sebanding jarak kamera**, bukan jumlah poligon: kamera siaran
  y≈7, z≈16, FOV 34 di lapangan 60×40. Kamera taktis dari atas membuat pemain
  jadi titik — jangan dipakai untuk sampul.
- **Penonton `InstancedMesh` mudah tenggelam**: duduk di atas kotak tribun
  (`y = 2,35 + 0,95·baris`) dan pakai material tanpa cahaya (`MeshBasicMaterial`
  + `instanceColor`) supaya berwarna di stadion gelap. Kalau tidak, yang terlihat
  hanya siluet hitam di belakang dinding tribun.
- **Tone mapping ACES + ambient** (`ACESFilmicToneMapping`, exposure ≈1,1,
  ambient 0,45) — tanpa itu 3D terlihat datar dan "murah".
- **Kalau primitif bersendi masih dibaca "kuno", naik ke model skinned (GLB).**
  Vendor `three.module.js` + `addons/{GLTFLoader,SkeletonUtils}.js` lalu pakai
  `<script type="importmap">`; `.glb` diambil lewat fetch sehingga **halaman wajib
disajikan HTTP** (file:// gagal memuat skuad) — screenshot lewat `python3 -m http.server`
  di folder `game/` + Playwright. Satu GLB di-`cloneSkinned()` per pemain (clone biasa
  membuat semua pemain berbagi tulang). T-pose = dua aksi di-`play()` lalu bobotnya
diatur; obatnya `to.reset().setEffectiveWeight(1).play()` + `crossFadeFrom(from, 0.22)`
  dan `mixer.update(dt)` dengan dt nyata. Matikan `transparent/opacity` pada material
  hasil clone atau pemain tampak hantu. Detail di referensi bagian 7.
- **Vendor `three.module.js` + GLB menaikkan denominator gate transkrip.** Pustaka vendored
  (three 1,17 MB) dan model (2 MB) membuat hitungan baris deliverable jadi puluhan ribu, sehingga
  sesi yang hanya menulis `main.ts` tampak 0% authored → `thinking_reproduces` gagal. Tulis
  `game/index.html` di sesi yang cwd-nya repo (bukan hanya menyalinnya dari sesi lain) dan pastikan
  sesi itu ikut di bundle; detail gate di `makefun-rules-gate`.
- **Verifikasi render lewat CDP, bukan `chrome --screenshot`:** CLI screenshot (termasuk
  `--headless=new`) menyajikan kanvas KOSONG untuk halaman WebGL — terukur ~2.000 warna &
  97% gelap, padahal URL yang sama lewat CDP memberi >30.000 warna & <7% gelap. Jalur yang
  bekerja: `python3 /root/hermes3d/cdp_shot.py <url> <out.png> [tunggu_detik]`, dijalankan
  dengan Python yang punya `websocket-client` (venv `/root/hermes3d/venv`); skrip itu memakai
  `--headless` LAMA + `--user-data-dir` baru + `--remote-debugging-port` (`--headless=new`
  tidak membuka port debug sama sekali). Tetap hitung 0 pageerror dan tunggu ≥9 dtk untuk
  GLB 2 MB sebelum menyebut render berhasil; frame CDP datang di viewport default (1280×577),
  jadi jangan kirim apa adanya sebagai 1280×720.
- Determinisme tetap sama: query string menyetel `clock/score/poss`, **dan**
  matikan banner pembuka saat `clock` ada, kalau tidak sampul memuat "KICK-OFF"
  raksasa di tengah lapangan.
- **Ringankan GLB vendored sebelum dikirim:** `gltf-transform optimize in.glb out.glb --compress false --texture-compress webp` (terukur 2.160.468 → 942.792 B) tetap memuat di three r150 tanpa decoder tambahan dan tidak mengubah tampilan. `--compress draco`/meshopt mengecilkan lagi (566 KB) tetapi menuntut `DRACOLoader`/`MeshoptDecoder` ikut di-vendor — jangan dipakai kalau `addons/` hanya berisi GLTFLoader + SkeletonUtils.
- **Detail menempel ke tulang, bukan mengambang:** plane nomor punggung di-`parent` ke `mixamorig:Spine2` sehingga ikut gerak animasi; sarung tangan kiper = mesh sphere di `mixamorig:LeftHand`/`RightHand`. Sprite ber-`depthTest:false` tetap dipakai sebagai cadangan yang selalu terbaca.
- **Aksi prosedural di atas animasi rekaman:** putar tulang (`RightUpLeg`, `RightLeg`, `LeftArm`) SETELAH `mixer.update(dt)` — mixer menulis rotasi tulang tiap frame, jadi nilai yang diset sebelum update langsung tertimpa. Jalur ini yang memberi tendangan dan selebrasi (lompat `|sin|` + putar `group.rotation.y`) tanpa klip tambahan.

