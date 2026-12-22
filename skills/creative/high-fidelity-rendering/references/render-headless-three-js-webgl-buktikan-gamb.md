# Render headless (three.js / WebGL) — buktikan gambarnya TIDAK kosong sebelum menilai

## Render headless (three.js / WebGL) — buktikan gambarnya TIDAK kosong sebelum menilai

Render 3D di Chrome headless lewat SwiftShader bekerja, tetapi hasilnya sering "berhasil" secara exit code
sambil salah secara isi. Tiga kegagalan yang terukur, masing-masing punya obat berbeda:

1. **Separuh objek hitam pekat.** Satu `PointLight` di kanan + tone mapping ACES = sisi kiri tidak pernah
   menerima cahaya. Obat: `AmbientLight` 1,2–1,6 + `DirectionalLight` dari arah kamera, dan untuk
   permukaan ber-tekstur (muka koin/kartu) pakai `MeshBasicMaterial` supaya tekstur terbaca penuh.
2. **PNG 1024² hanya 5 KB.** Itu frame kosong/latar saja — bukan "render gelap". Pakai ukuran berkas
   sebagai gerbang: 1024² berisi objek ≥30 KB (≥100 KB bila ada tekstur/gradien). Di bawah itu, render gagal.
3. **Elemen cincin/ban menutupi muka objek.** Bukan soal opacity: geometri torus dengan `rotation.x`
   memotong bidang XY. Pindahkan di `z` (mis. –1,1) atau hapus; jangan menaikkan transparansi dan berharap.

**Aturan berhenti:** satu kali perbaikan pencahayaan, satu kali perbaikan posisi. Kalau render ketiga masih
salah, **berhenti mengutak-atik WebGL** dan gambar ulang secara deterministik dengan PIL (gradien radial,
cincin bevel, bayangan offset, kilau poligon) — hasilnya bisa diverifikasi piksel per piksel dan tidak
bergantung pada driver GPU. Itu yang dipakai saat koin/badge harus tampil benar pada percobaan keempat.

**Teks di dalam bentuk bulat:** ukur dengan `draw.textlength` lalu perkecil font sampai ≤ lebar chord
lingkaran (mis. `2R − 170`), jangan memilih ukuran dari perkiraan. Teks judul yang meluber keluar koin
adalah cacat pertama yang dilihat juri/manusia.

**Verifikasi:** `vision_analyze` pada PNG hasil, dan tanya hal spesifik ("apakah koin utuh, teks terbaca,
bagian mana yang tertutup") — bukan "apakah bagus". Simpan skrip render di folder kerja supaya putaran
berikutnya hanya mengubah parameter, bukan menulis ulang.

