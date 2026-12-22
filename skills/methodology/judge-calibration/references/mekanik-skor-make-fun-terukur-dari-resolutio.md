## MEKANIK SKOR make.fun (terukur dari `resolution.criteria`)

Bukan skala 0-100 yang dinilai sekali; ini turnamen:

1. Juri membandingkan **dua entri per panggilan**, masing-masing pasangan dimainkan **dua kali
   dengan urutan dibalik** (supaya label tidak menguntungkan).
2. Pemenang dapat **0,5 + sepersepuluh margin** (margin 1-5) → 0,6 sampai 1,0 per panggilan.
3. Skor akhir = **win rate** hasil fit **Bradley-Terry**; interval kepercayaan ditampilkan dan
   **seri statistik tidak menggeser peringkat**.
4. Babak: Swiss rounds → playoff → final; entri finalis selalu di atas entri yang tidak lolos.

**Konsekuensi kalibrasi:** menang tipis berkali-kali (margin 1) mengumpulkan 0,6 per game, sedangkan
satu kemenangan dramatis bernilai paling banyak 1,0 di satu game itu saja. Jadi strategi optimal =
**konsisten lebih baik di hampir semua pasangan**, bukan satu kejutan besar. Perbaikan yang hanya
menolong satu aspek (mis. menambah satu blok warna) biasanya turun karena merusak aspek lain di
pasangan berikutnya — persis pola 9 percobaan news-29 (v10 -0,58 · v15 -2,79 · v17 -0,82).

**Model juri yang tercatat:** `z-ai/glm-5.3-flash` (vision, berita & teks) dan `superbot` effort high
(sticker, dashboard). Mereka menilai **artefak/dossier**, bukan kode; untuk kelas teks, panjang dan
angka tidak menaikkan skor (lihat `business/makefun-one-line`).

