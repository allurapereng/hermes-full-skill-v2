# 8. Manusia, bukan koin: standar 3D yang diterima operator

## 8. Manusia, bukan koin: standar 3D yang diterima operator

Game 2D top-down dengan pemain berupa **lingkaran berangka** selalu ditolak sebagai
"kuno", walau HUD, radar, dan feed-nya rapi. Yang diminta adalah render 3D dengan
orang yang benar-benar bergerak. Resep mesin lengkap (kode sendi, penonton instanced,
kamera, perintah tangkapan WebGL) ada di `online-game-build` →
threejs-3d-browser-game.md (belum dibuat); yang wajib diingat di level entri:

- **Bentuk manusia**: dada + pinggul + bahu, kepala + rambut, dan anggota badan
  **dua segmen** (bahu→siku→tangan, pinggul→lutut→sepatu). Satu segmen per anggota
  selalu terbaca sebagai blok.
- **Lutut menekuk saat kaki diayun**, lengan berlawanan fase; tanpa itu animasi
  "lari" terlihat seperti boneka digeser.
- **Detail = jarak kamera**, bukan jumlah poligon. Kamera siaran `y≈7,4 · z≈16,5 ·
  FOV 34` untuk lapangan 60×40; kamera taktis dari atas membuat pemain jadi titik —
  jangan pakai untuk sampul.
- **Penonton** duduk **di atas** kotak tribun (`y = 2,35 + 0,95·baris`) dan memakai
  material tanpa cahaya (`MeshBasicMaterial` + `instanceColor`). Kalau tidak, mereka
  berada di belakang dinding tribun dan hanya terlihat sebagai siluet hitam.
- **Tone mapping ACES + ambient** supaya gambar tidak datar; `sRGBEncoding` untuk
  tekstur canvas.
- **Vendor `three.min.js`** di `game/` (r150 punya `CapsuleGeometry`), tanpa CDN.
- **Cap tangkapan berbeda per bounty**: baca RULES; kalau frame 3D keluar >250 KB,
  kuantisasi 256 warna (Floyd–Steinberg) memotong ke ~100–110 KB tanpa merusak.
- **Tangkapan WebGL headless**: `--use-gl=angle --use-angle=swiftshader
  --enable-unsafe-swiftshader --virtual-time-budget=7000`; tanpa itu hasilnya hitam.
- **Inisialisasi repo di luar `/root`**: `/root` sendiri repo git, jadi `makefun init`
  menolak direktori di dalamnya ("is inside the repository").
- Kalau operator bilang hasilnya masih kuno, **jangan tambah HUD lagi** — naikkan
  tingkat render (3D bersendi) atau ganti aset; menambah panel ke frame 2D selalu
  dianggap tambalan.

