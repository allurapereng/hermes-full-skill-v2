# Pitfall (GEJALA + OBAT)

## Pitfall (GEJALA + OBAT)

- **GEJALA** `chrome --headless --screenshot=out.png` menghasilkan kanvas WebGL KOSONG/hitam (~2.000 warna).
  **OBAT** jangan pakai CLI screenshot untuk WebGL; pakai CDP `Page.captureScreenshot`
  (`/root/hermes3d/cdp_shot.py`), Chrome `--headless` LAMA + `--user-data-dir` baru + port debug
  (`--headless=new` tak membuka port debug sama sekali).
- **GEJALA** tulang skinned bernama `mixamorig:Hips` saat dibaca kode menjadi `mixamorigHips`.
  **OBAT** jangan menebak nama — **enumerasi** tulang (`obj.traverse(o => o.isBone && console.log(o.name))`)
  lalu cocokkan dengan pola yang toleran titik dua (`/Hips$|mixamorig.?Hips/`); norma GLTF/three membuang `:`.
- **GEJALA** screenshot menampilkan aplikasi LAIN, bukan scene kita (mis. panel proyek lain).
  **OBAT** port uji dipakai ulang oleh `python -m http.server` sesi lama (terukur: 8546 & 8547 terisi
  proses python asing). Pilih port acak, cek `ss -ltnp | grep :PORT`, lalu **verifikasi isi halaman**
  sebelum percaya: `curl -s http://127.0.0.1:PORT/index.html | grep -c "<penanda judul>"` harus ≥ 1.
- **GEJALA** warning `Property .outputEncoding has been removed. Use .outputColorSpace instead`.
  **OBAT** r150 memakai `outputEncoding`/`sRGBEncoding`; **r152+ memakai `outputColorSpace`/`SRGBColorSpace`**.
  Pakai deteksi fitur: `if ('outputColorSpace' in renderer) renderer.outputColorSpace = THREE.SRGBColorSpace;
  else renderer.outputEncoding = THREE.sRGBEncoding;`. Catatan terukur: file "r150" yang beredar bisa
  **sebenarnya r160** (`THREE.REVISION` = 160) — baca versi dulu, jangan percaya namanya.
- **GEJALA** contoh repo `import ... from 'three'` tak jalan dari `http.server` (404 modul).
  **OBAT** contoh bergaya Vite/ESM butuh bundler + `npm i three`; jangan menjalankan instalasi berjaringan
  asing tanpa izin. Untuk membuktikan render, pakai contoh **satu berkas mandiri** atau tulis halaman
  vendored sendiri (`<script src="three.min.js">` tanpa CDN).
- **GEJALA** frame terlihat datar/"murah". **OBAT** `renderer.toneMapping = THREE.ACESFilmicToneMapping`
  (exposure ≈1,1–1,15) + ambient ~0,5 + dua directional (putih + beriasep biru) sebelum menambah poligon.
- **GEJALA** ratusan objek kecil mematikan fps. **OBAT** `InstancedMesh` untuk semua salinan identik
  (lantai kotak, penonton, pilar) + `instanceColor` untuk variasi warna — 1 draw call untuk N salinan.
- **GEJALA** dua kali render berbeda (skor/posisi berubah). **OBAT** RNG ber-seed (mulberry32) untuk tata letak,
  bukan `Math.random`; jangan baca `Date.now()` di jalur sim.
- **GEJALA** "berhasil" dari ukuran berkas saja, padahal kanvas polos. **OBAT** buka PNG-nya (vision) dan
  hitung warna unik — frame nyata berkorelasi dengan warna unik tinggi, bukan sekadar ukuran.
- **GEJALA** hiasan yang ditempel ke tulang (nomor punggung, wajah, badge) tidak pernah muncul — tanpa galat apa pun.
  **OBAT** dua sebab senyap, periksa berurutan: (1) kunci tulang salah (pitfall titik dua di atas) sehingga lookup
  mengembalikan `undefined`; (2) offset tempelan **di dalam radius mesh induk** — plane di `z=0,13` pada kepala radius
  `0,15` tergambar di dalam bola, bukan di permukaannya. Tempelkan pada `z > radius induk`, lalu **buktikan tempelan
  terpasang** (`console.error("TEMPELAN", kepala.children.length)` sesudah `add`) sebelum menyalahkan kamera.
- **GEJALA** "tidak ada galat, tapi hasilya tidak berubah" saat mendiagnosa adegan yang gagal senyap.
  **OBAT** pembaca konsol hanya membawa baris **error/warning**; `console.log` biasa tidak muncul. Untuk diagnosa
  pakai `console.error("PENANDA", …)` sementara lalu baca lewat `cdp_konsol.py` — jangan menebak dari gambar.
- **GEJALA** fitur kecil (mata, lubang kancing, angka) hilang saat kamera miring atau memutar.
  **OBAT** plane bertekstur hanya terlihat dari sisi depan dan menyusut di sudut miring; untuk fitur yang harus
  terbaca dari kamera mana pun pakai **geometri kecil** (dua bola: kelopak + pupil) atau dua plane berlawanan arah.
- **GEJALA** `chrome tidak membuka port debug` / skrip CDP gagal walau konfigurasinya sama dengan sesi lain.
  **OBAT** port debug default (9333) sudah ditempati proses lain di VPS bersama — beri `CDP_PORT=<angka unik>`
  per panggilan (mis. 9400+urutan); jangan simpulkan CDP rusak.
- **GEJALA** tangkapan mencurigakan (≈9 KB, ~250 warna) pada halaman yang sama. **OBAT** halaman/aset belum selesai
  dimuat atau server baru hidup: `curl` dulu halaman **dan** aset besar (GLB → 200 + byte benar), baru tangkap;
  tangkapan basi = ulangi, bukan temuan.

