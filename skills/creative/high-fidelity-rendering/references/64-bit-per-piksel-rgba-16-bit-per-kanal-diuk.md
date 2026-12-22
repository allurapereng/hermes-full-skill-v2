## 64-bit per piksel (RGBA 16-bit per kanal) — diukur, bukan diklaim

Istilah: "64-bit" pada gambar = **4 kanal × 16 bit = 64 bit/piksel** (PNG bit depth 16, colour type 6).
`scripts/depth64.py` melakukan rantai lengkap: render linear HDR → tone map ACES-lite → sRGB → kuantisasi
16-bit dengan dither TPDF → PNG RGBA64; plus versi 8-bit untuk pembanding.

Hasil uji (512×512, gradien + sumber cahaya 6,96× putih):

| keluaran | byte | langkah warna di kolom gradien |
|---|---|---|
| RGBA64 (16/kanal) | 955.036 | **512** |
| RGBA32 (8/kanal, dither) | 211.248 | 116 |
| RGBA32 tanpa dither | 46.074 | 118 |

PSNR 16-bit vs 8-bit = **52,20 dB**. Kesimpulan: 64-bit menyimpan **4,4× lebih banyak langkah gradien**;
dithering pada 8-bit menutup sebagian banding (116 vs 118 langkah) tapi tidak menambah informasi.

**Aturan praktis:** master di RGBA64, lalu turunkan ke 8-bit dengan dither untuk yang dibaca juri/platfor
(batas make.fun tetap 8-bit). Jangan mengirim RGBA64 ke bounty yang menetapkan bit depth 8 — ditolak scorer.

