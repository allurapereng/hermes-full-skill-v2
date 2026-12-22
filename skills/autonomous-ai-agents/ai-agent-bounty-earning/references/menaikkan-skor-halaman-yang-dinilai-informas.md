## Menaikkan skor halaman yang dinilai: informasi bertambah, kerangka DIAM

Skor entri visual = win rate antar-entri. Tangga terukur, aturan, alat ukur piksel, dan batas juri tiruan:
`references/makefun-halaman-dinilai.md`. Intinya:

- Mengisi ruang yang SUDAH ADA (pita, footer, teks dek) menaikkan skor; menambah baris/blok baru (menambah tinggi, mendorong blok
  di bawahnya) menurunkan. Pada satu halaman berita, hanya tiga tambahan jenis ini yang pernah naik: bar indeks wilayah, kotak
  koreksi, dan aritmetika hari di dek yang sudah ada (97,71 → 98,04 → 98,17).
- Mengganti sistem gambar atau mengecilkan huruf adalah kerugian termahal (−1,4 poin pada isi yang sama); menambah cerita 29 → 47
  juga turun karena kartu mengecil.
- `ImageChops.difference(ref, new).getbbox()` harus jatuh di dalam elemen yang diedit; kalau menyentuh blok lain, revert.
- Mencocokkan profil metrik juara bukan jaminan: `warna_unik` 1.882 → 3.331 sambil menukar ilustrasi tetap turun 0,29.
- Empat percobaan berturut-turut dalam pita ±0,3 poin = derau: patok entri tertinggi sebagai final, sebut plafonnya.

