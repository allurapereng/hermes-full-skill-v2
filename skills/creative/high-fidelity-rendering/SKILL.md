---
name: high-fidelity-rendering
description: 'Use when a visual needs 16-bit masters or sharpening.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
    tags: [16-bit, png, sharpening, supersampling, acutance, psnr]
    triggers: [master 16-bit, penajaman gambar, acutance, supersampling, banding gradien]
    related_skills: [editorial-illustration, visual-byte-craft, makefun-3d-game]
---

# HIGH-FIDELITY RENDERING — 16-bit, supersampling, dan penajaman yang bisa diukur

Untuk karya visual yang butuh **lebih dari 8-bit** (master/arsip, cetak, gradien halus) atau
ketajaman yang bisa dibuktikan angkanya, bukan diklaim.

## When to Use

- Butuh **master 16-bit** per kanal (gradien halus, hindari banding, arsip sebelum kompresi).
- Butuh **menaikkan ketajaman** gambar final (screenshot, poster, ilustrasi) tanpa halo.
- Menyiapkan karya untuk juri AI dan ingin angka (acutance/PSNR), bukan selera.
- Mengecek apakah penajaman membuat berkas melewati batas byte sebelum mengirim.
- Bukan untuk: bounty yang mewajibkan 8-bit (mis. `png-squeeze-01`: bit depth 8, `--nb` dilarang), komposisi editorial (`editorial-illustration`), atau kompresi untuk batas byte (`visual-byte-craft`).

## 16-bit: kapan menolong, kapan merugikan

- **Menolong:** gradien halus (langit, bayangan), ilustrasi vektor yang di-raster, master sebelum
  JPEG/8-bit, komposit berlapis, cetak.
- **Tidak menolong:** screenshot teks (8-bit cukup; 16-bit hanya menggandakan byte) dan **dilarang**
  pada bounty yang menetapkan bit depth 8 (scorer menolak → instance 0).
- Naikkan 8→16 **eksak** dengan `v * 257`; turunkan dengan `v // 257`. Round-trip itu lossless (PSNR tak hingga).
- PNG 16-bit ditulis manual: bit depth 16, colour type 0/2/4/6, satu IDAT, filter 0. PIL tidak bisa RGBA 16-bit.

## Alur kerja

1. **Render** pada 2× (canvas/HTML) → turunkan ke target: supersampling yang benar (menambah detail dari
   sumber vektor, bukan dari gambar final).
2. **Penajaman akhir**: unsharp luma r=0,8 amt=1,0 (aman) / 1,6 (agresif); simpan JPEG `subsampling=0` atau PNG.
3. **Master 16-bit** hanya bila akan diedit lagi/cetak: `scripts/png16.py`.
4. **Ukur**: acutance naik, PSNR ≥30 dB (aman) atau ≥28 dB (agresif). Cetak angkanya.
5. **Cek byte** sesudah penajaman terhadap batas bounty; bila lewat, quantize/kurangi elemen.

## Perintah

```bash
# penajaman terukur + master 16-bit (opsional)
python3 scripts/naik_tajam.py --masuk in.jpg --keluar out.jpg --skala 1 --amount 1.0 --radius 0.8 --png16

# 8-bit → 16-bit eksak + uji round-trip
python3 scripts/png16.py --masuk art.png --keluar16 art-16bit.png --keluar8 art-back.png

# cek hasil: bit depth & byte
python3 -c "from PIL import Image;im=Image.open('art-16bit.png');print(im.mode, im.size)"
stat -c '%s %n' in.jpg out.jpg art.png art-16bit.png

# round-trip harus identik
cmp art.png art-back.png && echo LOSSLESS
```

`--skala 1` = tanpa supersampling (untuk gambar final). `--skala 2`/`4` hanya untuk **render**.
`--ukuran N` = sisi panjang target (0 = tetap).

## Kesalahan yang mahal

- Mengklaim "lebih tajam" tanpa metrik, lalu ternyata acutance turun.
- Memakai varians Laplacian pada sumber ber-noise → kesimpulan terbalik.
- Mengirim master 16-bit ke bounty yang mewajibkan 8-bit → instance ditolak, skor 0.
- Menaikkan ketajaman pada teks kecil 8 px → huruf pecah; turunkan amt ke 0,6 atau lewati.
- Menajamkan dua kali berkas yang sama (tidak idempoten) → halo menumpuk dan byte melonjak.

## Penajaman menaikkan byte — hitung dulu, baru tajamkan

Angka nyata (bukan perkiraan), diukur pada karya kita sendiri:

| karya | asli | amt 0,6 | amt 1,6 | quantize 256 setelah tajam |
|---|---|---|---|---|
| news `entry.png` 1024² | 1.029.724 B | 1.262.610 B (**+22,6%**, lewat batas 1 MiB) | 1.273.233 B | **371.900 B (29%)** |
| flight chase 1280×720 | 120.161 B | — | 225.758 B (+88%) | 210.476 B (93%) |

- Penajaman menambah detail frekuensi tinggi → **PNG/JPEG membengkak 20–90%**.
- Bila ada batas byte (mis. entry 1 MiB), penajaman harus **dibayar**: quantize 256 warna memotong ~70%
  (tapi gradien bisa banding — periksa di 300 px sebelum memakai), atau kurangi satu elemen isi.
- Untuk teks kecil, amt 0,6 sudah +22% acutance dengan PSNR 29,4 dB — jangan lebih.

## Jebakan

- Penajaman tidak idempoten: satu lintasan per berkas, catat sha256 sebelum/sesudah; jangan lempar ke beberapa sesi paralel.
- Varians Laplacian pada sumber ber-noise bisa membalik kesimpulan; ukur juga PSNR.
- `--skala 2/4` pada gambar final membesarkan piksel tanpa menambah detail nyata — hanya untuk render dari vektor.
- 16-bit RGBA ditulis manual (PIL tidak bisa); jangan percaya `Image.open(...).mode == 'RGBA'` sebagai bukti 16-bit.
- `cmp` round-trip harus lolos; bila tidak, ada quantize/konversi tersembunyi.

## Verifikasi

- `cmp art.png art-back.png` → identik (lossless round-trip).
- Acutance/PSNR dicetak sebagai angka sesudah penajaman, bukan diklaim.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://pillow.readthedocs.io/en/stable/
- https://www.libpng.org/pub/png/spec/1.2/PNG-Chunks.html
- https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html
- https://www.w3.org/TR/png-3/

## Hubungan dengan skill lain

- `visual-byte-craft` — batas byte & ukuran untuk juri AI (dipakai sebelum menajamkan).
- `editorial-illustration` — komposisi & palet; setelah itu baru tajamkan di sini.
- `makefun-3d-game` — screenshot game: supersampling **saat render** (bukan sesudah).

## Detail references

- `references/render-headless-three-js-webgl-buktikan-gamb.md` — Render headless (three.js / WebGL) — buktikan gambarnya TIDAK kosong sebelum menilai
- `references/fakta-yang-sudah-diukur-jangan-diubah-tanpa-.md`
- `references/penajaman-tidak-idempoten-satu-lintasan-per-.md`
- `references/64-bit-per-piksel-rgba-16-bit-per-kanal-diuk.md`
- `references/batch-screenshot-game-amt-0-6-bukan-1-6.md`
