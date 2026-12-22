# Arsitektur entri pemuncak (dibedah dari artefak, bukan dari deskripsi)

Dipakai saat memutuskan **membangun edisi baru** alih-alih menambal halaman yang sudah di plafon.
Dua entri teratas sebuah bounty news-image diunduh lewat
`/api/submissions/<id>/artifact.webp?phase=dev`, dinilai dengan vision, lalu diukur.

## Tabel ukur

| Elemen | Pemuncak A | Pemuncak B | Kita (versi terbaik) |
|---|---|---|---|
| cerita | 46 | ~40 | 29 |
| region | 10 | — | 6 |
| kartu bergambar | 13 | 1 lead + 4 panel besar | 13 (236 px, jangan disentuh) |
| briefs satu baris | 31 | 33 | 16 |
| pin peta | 15 | — | 29 (dua kali lebih sesak) |
| angka besar di atas | 6, tiap angka ber-border warna per wilayah | 1 lead berangka (mis. "186 of 350 seats") | 6, lebih kecil, tanpa warna wilayah |
| why-it-matters | 3 kartu teratas saja | di lead + panel | 12 kartu |
| sumber per kartu | ada | ada | ada |
| tag status | 4 kelas + legend | 4 kelas + DATE CHECK | 4 kelas + legend |
| ticker | ada | ada | ada |

## Kesimpulan yang bisa dipakai

1. **Breadth dibawa briefs, bukan kartu.** Keduanya menang dengan 31–33 briefs dan 13 kartu yang
tetap besar. Menambah cerita tanpa menambah brief = memadatkan kartu = kalah.
2. **Angka memimpin halaman.** Enam angka raksasa (atau satu angka di lead) adalah hal pertama yang
dilihat; angka kecil di strip yang sama tidak memberi efek itu.
3. **Peta memuat cerita besar saja** (15 pin), sisanya diserahkan ke daftar. 29 pin membuat peta sesak.
4. **Why-it-matters sedikit tapi dalam** (3 kartu) lebih kuat daripada 12 baris tipis.
5. Rasio kartu:brief sekitar 1:2,5 dengan hierarki tiga tingkat (tanggal ≫ headline ≫ kartu ≫ brief).

## Aturan keputusan

Menambah breadth ke halaman yang sudah di plafon **selalu kalah** (47 cerita → 97,66 vs 29 cerita → 98,17).
Breadth hanya menang kalau kanvasnya direncanakan sejak awal: 13 kartu tetap ≥236 px, brief dua kolom,
angka besar di pita atas, peta 15 pin. Karena itu arsitektur di tabel ini dipakai untuk **repo edisi baru**,
bukan untuk menambal entri yang sudah punya skor.

## DIKOREKSI UJI LAPANGAN (30 Nov 2026, news-image-20261129)

Arsitektur di atas dibangun jadi repo baru (`repo-n29e`: margin 16, empat kolom 242 px, lead band
150 px berisi panel angka | teks | peta 256×160 dengan 15 pin, briefs 3 kolom, DATE CHECK). Gerbang
bentuk 9/9 lulus, dua build byte-identik, 46 cerita/10 region/13 kartu/33 briefs/15 pin. Hasil:

| Entri | Kartu | Luas kartu | Skor dev |
|---|---|---|---|
| v7 (baseline) | 316 × 119 | 37.604 px² | **98,1660** |
| edisi-46 v1 | 242 × 152 | 36.784 px² | 97,8079 |
| edisi-46 v2 (lead 200 px, kartu 134) | 242 × 134 | 32.428 px² | 96,8639 |

Artinya: **meniru arsitektur pemuncak lewat angka geometri (kolom, grid, pita) TIDAK memindahkan
skornya.** Yang bergerak bersama skor di ketiga titik ukur adalah LUAS KARTU (dan huruf di dalamnya),
bukan jumlah cerita, jumlah briefs, jumlah pin, atau susunan kolom. Lebar ≥236 px terpenuhi di kedua
entri baru dan keduanya tetap kalah.

Kesimpulan yang berlaku sekarang:
1. Jangan anggap tabel "pemuncak A/B" di atas sebagai resep. Itu deskripsi halaman mereka, bukan sebab
   skornya. Satu-satunya korelasi terukur milik kita: kartu lebih besar = skor lebih tinggi.
2. Menambah breadth (29 → 46 cerita) dengan membayarnya dari luas kartu = rugi 0,36–1,30.
3. Belum diuji (kuota habis: 10/hari, hari terakhir tidak bisa dipakai karena reset UTC = deadline):
   latar putih + hitam/merah ala dua pemuncak pada geometri v7; lead bergambar besar tanpa panel navy.
   Kalau ada entri lagi, uji SATU variabel itu di halaman v7, bukan di kanvas baru.

Gerbang bentuk yang wajib dilaporkan sebelum submit: spills 0 · ellipsis 0 · dua build byte-identik ·
entry.png ≤ 1 MiB · ukuran ink di 300 px (tanggal, satu angka, satu headline) diukur dan disebut angkanya;
brief yang terlalu kecil untuk 300 px dilaporkan sebagai terukur, jangan diklaim terbaca.
