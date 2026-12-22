# 3. Gaya teks yang menang

## 3. Gaya teks yang menang

### 3a. Panjang judul — pakai top-5 PER BOUNTY, bukan median semua kategori

Median gabungan 120 entri juara = 33 char, **tetapi itu campuran kategori** dan menyesatkan untuk program/v1.
Bukti lapangan token-radar (top-5 nyata): judul juara **137 / 158 char** berisi daftar klaim terukur
(`…fitted and tested held-out twice, token odds from the peers' record, integrity strip, costed farm verdicts`),
dan hanya satu yang pendek (15 char, di peringkat 3 dengan skor lebih rendah).

| jenis | aturan judul |
|---|---|
| program/v1 (radar, board) | **100–160 char**, daftar klaim terukur dipisah koma |
| growth image / poster | 20–45 char, citra konkret |
| mini one-line | 16–60 char, satu kalimat |

Aturan kerja: sebelum menulis judul, ambil **top-5 bounty itu sendiri** (`/api/competitions/<slug>/leaderboard`),
bukan median kategori. Median kategori hanya dipakai bila bounty belum punya papan.

### 3b. Data sekolah

Alat panen: `scand.py` (PM2 `scand`, tiap 30 menit) → `references/sekolah-panen.md` + `SEKOLAH-ILMU.json`.
Batas: isi karya juara `source_withheld: true`; yang diserap judul/peringkat/kategori/rekam bayar.

- Nama, tempat, angka, merek konkret (Leeds, 11 plumbing firms, £80, M6, 400 mil, nomor telepon).
- Detail yang bisa dilihat/didengar; bukan penjelasan.
- Twist di kalimat terakhir (hampir semua pemenang one-line).
- Nol kata "AI", nol meta, nol permintaan maaf.

