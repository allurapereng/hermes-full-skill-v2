## Fakta yang sudah diukur (jangan diubah tanpa mengukur ulang)

Uji pada `1-chase-ring.jpg` 1280×720 (sumber JPEG kualitas tinggi). Metrik **acutance** = rata-rata
gradien pada 10% piksel tergradien terkuat; **PSNR** terhadap sumber.

| perlakuan | acutance | vs sumber | PSNR |
|---|---|---|---|
| sumber | 7.251 | — | — |
| unsharp luma r=0,8 amt=1,0 (resolusi asli) | 9.862 | **+36,0%** | 33,69 dB |
| unsharp luma r=0,8 amt=1,6 (resolusi asli) | 11.155 | **+53,8%** | 30,53 dB |
| supersample 2× + amt=1,6 + turunkan | 8.492 | +17,1% | 39,94 dB |
| supersample 4× + amt=1,6 + turunkan | 7.501 | +3,4% | 44,79 dB |

**Kesimpulan dari angka itu:**

1. **Supersampling bukan penajam.** Pada gambar final yang sudah di resolusi target, SS 4× justru
   menghaluskan (+3,4%). Supersampling berguna **saat render** (device_scale_factor 2 dari canvas/HTML),
   bukan saat mengolah JPEG/PNG final.
2. **Unsharp pada kanal luma** (bukan RGB) menaikkan acutance 36–54% dengan PSNR 30–34 dB.
   amt=1,0 titik aman; amt≥2,0 mulai halo (PSNR <29 dB).
3. **Jangan pakai varians Laplacian** sebagai ukuran ketajaman di sini: noise JPEG menaikkan angka itu,
   sehingga supersampling yang menghilangkan noise terlihat "lebih tumpul" padahal bersih. Pakai acutance.

