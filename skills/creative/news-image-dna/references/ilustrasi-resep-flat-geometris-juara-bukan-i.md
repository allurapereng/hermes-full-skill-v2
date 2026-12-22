# Ilustrasi: resep flat geometris juara (bukan ikon garis, bukan kartun)

## Ilustrasi: resep flat geometris juara (bukan ikon garis, bukan kartun)

Halaman juara terlihat "segar" tanpa satu pun foto karena **tiap kartu punya bidang warna sendiri** dan data-viz
hidup DI DALAM gambar. Resep yang harus ditiru (diukur dari artefak juara):

```
latar ilustrasi  satu bidang warna penuh per kartu — warna region:
                 Eropa #2d5f8a · Middle East #a3231d · Afrika #b8722a · Asia #1f6b3a · Amerika #1a2b4c · Oseania #157a6e
objek            bentuk geometris sederhana (persegi, poligon, trapesium) PUTIH #ffffff + abu #cfcabd
aksen            SATU per kartu: kuning #e0b23a (ekonomi) · hijau #35b06a (naik) · merah #d9432f (konflik)
bayangan         blok lebih gelap ~12% (flat shading) — TANPA gradasi, TANPA outline, TANPA bayangan lembut
data-viz         di dalam gambar: setengah lingkaran kursi (pemilu), garis tren (pasar), tetes/denyut (kesehatan),
                 panah (perdagangan), siluet bangunan (kota)
ukuran           38–42% tinggi kartu — 50% membuat teks sempit (cacat terukur di v19)
warna per kartu  4–6, tidak lebih
```

Simbol siap pakai (29 bentuk, diuji vision, PIL murni tanpa aset): skill `creative/news-illustration-symbols` →
`scripts/simbol.py`, dipanggil `gambar("misil", 192, "sim/misil.png")`. Aturannya: satu simbol per kartu, tidak
boleh dua kartu bertetangga memakai simbol sama, dan simbol yang butuh label berarti gagal — gambar ulang.

**Hierarki tiga tingkat**, bukan dua: judul kartu FITUR 17 px bold (+ garis 2 px di bawahnya) · judul grid 13 px
bold · judul brief 9,5 px medium. Dua tingkat membuat mata tidak tahu harus mulai di mana.

Kalau ruang kurang: ambil 20–30 px dari tinggi ilustrasi dan berikan ke brief (jumlah brief naik), **jangan**
mengecilkan font di bawah 9,5 px — teks di bawah itu hilang di 300 px.

