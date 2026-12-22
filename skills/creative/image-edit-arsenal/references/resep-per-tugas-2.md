# Resep per tugas

## Resep per tugas

1. **Hapus latar** → rembg (lokal). `rembg i -m u2net foto.jpg cutout.png`. u2net = cepat/176 MB;
   `isnet-general-use` tepi lebih rapi; `birefnet-general` (±970 MB) hanya bila tepi rambut benar-benar dinilai.
   Gerbang: mode `RGBA` dan `alpha.getextrema() == (0,255)`; `(255,255)`=tak ada yang dipotong, `(0,0)`=semua hilang.
   Latar transparan untuk stiker dari nol: tetap API Wiro (`--background transparent`).
2. **Perbesar + pertajam (tanpa GPU)** → Pillow: `resize((w*2,h*2), LANCZOS)` lalu `UnsharpMask(1.6, 120, 3)`.
   Jangan klaim "4x lebih tajam" tanpa angka: sebut resolusi akhir + acutance-gain + waktu (skrip mencetaknya).
3. **Perbaiki wajah** → **butuh GPU/mesin lain**: GFPGAN / CodeFormer / Real-ESRGAN (lihat batas). Di VPS ini
   jangan jalankan; arahkan ke API atau minta mesin ber-GPU. Jangan pura-pura bisa.
4. **Inpaint / buang objek** → cacat kecil (<5% area) OpenCV Telea/NS (terukur 0,026 dtk, PSNR 31,95 dB).
   Area besar → model LaMa (Apache-2.0) atau API generatif; Telea meninggalkan smear di tekstur rapat.
   **IOPaint (Sanster) sudah diarsipkan GitHub 2025-04-29** — jangan jadikan fondasi baru.
5. **Vektorisasi** → `vtracer` (pip, CPU, cepat). Lihat `references/resep-per-tugas.md` untuk pemanggilan
   `convert_file(in, out, Config(...))`. Potrace/vtracer untuk logo & cut-line; untuk foto penuh tidak masuk akal.
6. **Retouch batch** → `scripts/retouch_batch.py --in ./in --out ./out --scale 2`. Asli tak pernah ditimpa;
   satu gagal tak menghentikan batch; laporan JSON berisi bytes/sebelum-sesudah/acutance/PSNR/sha.

