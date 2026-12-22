# Alat & rujukan

## Alat & rujukan

- `scripts/analisis_karya.py` — metrik gambar (ukuran, warna dominan, kontras, **kepadatan tepi**) sebelum
dinilai vision. Pakai angkanya untuk membandingkan dua versi: kepadatan tepi naik = lebih informatif, tetapi
pastikan tidak dibarengi ukuran font yang mengecil.
- Generator nyata: `/root/makefun/gen/buat_frontpage.py` (Pillow, 1600×2200, masthead + hero + grid 3×6 + brief)
  untuk kelas yang RULES-nya memang 1600×2200, dan `/root/makefun/repo-news-image-*/tools/frontpage_v2.py`
  (1024×1024, masthead + strip region + grid 3×3) untuk kelas news-image harian. **Cek batas RULES dulu**;
  memakai generator kelas lain = entri ditolak sebelum dinilai.
  Invarian yang harus dijaga: **angka di masthead dan di judul dihitung dari data** (`len(stories)`,
  region unik, bidang unik), bukan ditulis tangan — kalau tidak, juri bisa menghitung dan menemukan selisih.
  Koreksi 7 Des 2026: **yang dihitung adalah yang DIRENDER, bukan panjang JSON.** Layout yang memotong item
  tetap mencetak angka data → halaman membantah judulnya sendiri (35 diklaim, 25 tertinta). Hitung anggaran
  vertikal sebelum render: `tersedia = H - footer - (masthead + hero + baris_grid*pitch + kepala)`; bila
  kebutuhan brief melebihi anggaran, kurangi item atau pitch — dan sebut angka sisanya.
- `references/pelajaran-visual.md` — catatan pelajaran tiap iterasi.
- `references/frontpage-resep.md` — resep frontpage 30+ cerita dengan Pillow.
- Alur iterasi terukur: render v1 → `analisis_karya.py` → nilai rubrik → ubah **satu** variabel → render v2 →
  bandingkan metrik + skor. Jangan pernah menambah >1 variabel dalam satu iterasi; hasilnya tidak terbaca.

