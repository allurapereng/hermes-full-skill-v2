# 2e. token-radar-01 (program/v1): fakta yang mengubah prioritas

## 2e. token-radar-01 (program/v1): fakta yang mengubah prioritas

- 19.116 entri dev; 60 teratas hanya berjarak **1,12 pp** (95,56–96,68%).
- **Judul bukan penggerak skor**: korelasi panjang judul vs skor ≈ 0 (Spearman 0,05).
- **Tie-break resmi = bytes dossier, kecil menang** — TAPI ini hanya berlaku saat **skor identik**.
  Koreksi dari korpus mesin sendiri (n=260 entri, 60 bounty): korelasi log(bytes) vs skor juri = **+0,2487**
  (positif lemah) dan median bytes juara rank1 **335 KB** vs peringkat 6+ **295 KB** → juara justru sedikit LEBIH BESAR.
  Artinya: **jangan kompres berlebihan**; kualitas konten dulu, ukuran kecil hanya menang saat seri.
- Bukti langsung dari papan token-radar (5 teratas, satu waktu): tiga entri **skor identik 966.767** dengan dossier
  780 KB / 1,35 MB / 1,39 MB; peringkat 4 punya dossier **paling kecil (578 KB)** tetapi skornya **964.424 lebih
  rendah**. Jadi byte kecil tidak menyelamatkan karya yang dinilai lebih lemah — dan skor itu **win-rate
  head-to-head (Bradley-Terry)**, bukan angka absolut yang bisa dikejar. Yang bisa dikendalikan: keterbacaan,
  kepadatan, konsistensi angka, kelengkapan farm plan. Jangan pernah menjanjikan "lebih bagus dari rank 1-5".
- Batas keras dossier: `dossier.json` ≤ **1,5 MiB**; teks sumber dashboard ≤ **65.536 byte** (framing ±270);
  3–4 screenshot, tiap ≤512 KiB, sisi panjang ≤1440, sisi pendek ≥800. Resep render + keputusan ukuran:
  `references/dossier-ukuran-dan-render.md`.
- Median panjang judul juara (korpus n=599): **39 karakter**.
- Celah mekanisme nyata: top-10 mengalikan nilai × **launch odds** (umur/growth); `repo-tr` belum punya model odds.
  Ini yang menutup jarak ~2,8 pp, bukan mengganti judul.
- Judul tetap harus: sebut mekanisme + cakupan angka (758), hindari jargon internal (`net-of-class weather`).

