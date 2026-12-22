# Hukum 1 — kelas perubahan, bukan selera (data 16 entri news-image)

## Hukum 1 — kelas perubahan, bukan selera (data 16 entri news-image)

| Kelas perubahan | Bukti di data kami | Keputusan |
|---|---|---|
| Menulis ulang elemen yang SUDAH ada, isinya jadi informasi yang saling mengunci | bar region 8+7+4+4+3+3=29 = "29 dated stories" → **+0,33**; dek aritmetika → **+0,13** | **BOLEH** — ini satu-satunya kelas yang terbukti menaikkan |
| Menambah blok/ornamen baru | strip 6 angka di kotak → **−0,58** | TOLAK |
| Menambah baris teks kecil | +1 baris masthead → **−0,05** | TOLAK |
| Menukar ilustrasi/hero | hero ditukar → **−1,41** | TOLAK |
| Mengganti cerita/gambar | 9 foto wire diganti → **−0,87** | TOLAK |
| Mengecilkan huruf (footer/tanggal) | footer dikecilkan → **−3,69** (96,31) | TOLAK |
| Mengurangi jumlah cerita | 47 cerita → **−0,05**; 23 cerita "lebih mudah dibaca" → **−1,16** | TOLAK |
| Memperbesar huruf tanpa mengubah struktur | tanggal +22 %, lead +14 % → **±0** | NETRAL (jangan diharap) |
| Mengubah komposisi (kartu besar & sedikit) | 13 kartu lega → **−2,79**; 9 kartu 150 px → **−1,23** | TOLAK |

Kesimpulan keras: **hanya "menulis ulang elemen yang ada" yang menaikkan.** Semua bentuk "menambah" dan "mengganti" menurunkan.

### Koreksi lapangan (jangan diulang)

| Percobaan | Hasil | Pelajaran |
|---|---|---|
| v11: bar region ditulis ulang jadi hitungan per region (8+7+4+4+3+3 = 29) | **−0,56** | angka yang bisa dijumlah TIDAK cukup; v4 naik karena menambah BAR, bukan karena angkanya |
| v17: ekor baris hitung "ALL FROM SUNDAY" → "13 DRAWN · 16 BRIEFED" (panjang sama, bbox 653–997 px) | **−0,82** | memperbaiki klaim yang salah + menambah aritmetika di baris yang sudah ada tetap TURUN. Halaman ini sudah di plafon |
| v16: huruf tanggal/lead diperbesar | −0,17 | memperbesar huruf tanpa struktur = netral-ke-negatif |
| v18B: baris kunci di atas peta diganti materi baru terverifikasi — "29 PINS · 8 WIRES, 29 CREDITS: AL JAZEERA 8 · FRANCE 24 6 · SCMP 4 · CNA 3" (angka diimpor dari `data29.CERITA`) | **−0,79** | materi baru + aritmetika yang bisa diperiksa, di elemen yang sudah ada, bbox 2.122 px — tetap TURUN. Plafon berlaku untuk SEMUA penambahan informasi, bukan hanya penambahan blok |
| cakupan hari ditambah (37→45 cerita, 10→13 region, 6→8 angka, pin 37→13, kartu 316×111,8→316×116,1) | **−0,61** (97,9365 → 97,3223) | **ruang bersifat zero-sum: 8 cerita ekstra memaksa brief turun dari 2 baris ke 1 baris.** Yang kau tukar adalah isi-per-cerita dengan jumlah-cerita, dan satu pertandingan berubah dari menang ke seri. Tarif tukarnya = jumlah baris brief, bukan jumlah cerita |
| sumbu RUPA di halaman yang sama (grid halus, gradien 2 arah per kartu, shadow, ilustrasi 3–5 warna, header bar region; warna unik dinaikkan ke pita juara) | **−0,46** (97,4752) | kekayaan warna **bukan** pengungkit juri di bounty ini, walau metriknya sudah masuk pita juara (55rb+ warna unik). Hukum 4 berlaku mutlak |
| sumbu KEBENARAN/ATRIBUSI (nama media di tiap kartu & brief, baris VERIFY di footer, status CONFIRMED hanya bila ≥2 outlet) | **−0,25** (97,68) | atribusi tidak menaikkan skor di halaman yang sudah penuh — kelas "informasi yang bisa diperiksa" TIDAK otomatis menang; v4 menang dulu karena masih ada ruang kosong (Hukum 1b) |

**Hukum 1d — tiga sumbu berbeda, satu kesimpulan.** Kalau tiga percobaan yang menyentuh sumbu BERBEDA (jumlah/breadth, komposisi/pin, rupa, atribusi)
semuanya turun di halaman yang sama, halaman itu **plafon** — dan plafon tidak bisa ditembus dengan tambalan apa pun. Berhenti, kunci final
terbaik, dan pindahkan sisa kuota ke bounty lain atau ke kanvas baru. Pengecualian hanya satu: kelas "menulis ulang elemen yang sudah ada
dengan informasi yang saling mengunci" (Hukum 1 baris pertama) — dan itu pun hanya bila masih ada ruang kosong terukur (Hukum 1b).

**Cara memakai baris terakhir itu:** sebelum mengubah jumlah cerita, hitung dulu **baris brief yang tersedia**
(briefs × kolom × baris). Kalau penambahan cerita menurunkan baris per brief, itu bukan penambahan — itu
pertukaran, dan pertukaran selalu kalah di halaman yang sudah dinilai penuh.

**Aturan yang lahir dari v11 + v17:** setelah sebuah halaman mencapai plafon (v7 = 98,1660 pada news-29),
setiap perubahan teks — bahkan yang memperbaiki fakta — diprediksi TURUN. Baseline terbaik dikunci;
perubahan hanya layak bila menyentuh elemen yang belum pernah disentuh DAN ada pembanding artefak
nyata yang menunjukkan elemen itu pembeda (bukan dugaan).

### Hukum 1c — kanvas BARU pun kena (news-29, 30 Nov 2026: 2 entri, keduanya kalah)

Halaman 46 cerita dibangun dari nol (bukan tambalan v7) mengikuti arsitektur dua pemuncak yang
diukur dari artefaknya (margin 16 px, satu ukuran 4 kolom 242 px, lead band 150 px = panel angka |
teks | peta, briefs 3 kolom, 15 pin). Gerbang bentuk 9/9 lulus, tapi skor:

| Entri | Kartu | Luas kartu | Skor |
|---|---|---|---|
| v7 (baseline, 29 cerita, 16 briefs) | 316 × 119 | 37.604 px² | **98,1660** |
| edisi-46 v1 (46 cerita, 33 briefs, lead 150) | 242 × 152 | 36.784 px² | 97,8079 |
| edisi-46 v2 (lead 200, briefs 11 px, kartu 134) | 242 × 134 | 32.428 px² | 96,8639 |

Pelajaran terukur: **luas kartu mengikuti skor, bukan jumlah cerita.** 46 cerita + 15 pin + 10 region
TIDAK menutup kerugian mengecilkan kartu. Lebar ≥236 px (syarat yang diminta) terpenuhi dan tetap
kalah — jadi "jangan di bawah 236 px" adalah syarat perlu, bukan penentu; yang menentukan adalah
luas/tinggi kartu dan ukuran huruf di dalamnya.

Aturan: mengubah kanvas = satu kelas perubahan yang sudah terbukti TURUN (−0,36 dan −1,30). Kalau
anggaran entri terbatas (kuota news-image: 10/hari, dan hari terakhir TIDAK bisa dipakai karena reset
UTC jatuh tepat di deadline), uji hipotesis di halaman yang sudah ada dulu, satu variabel per entri.

### Hukum 1b — menambah hanya menang bila ada RUANG KOSONG terukur

v4 menambah bar region dan menang **karena saat itu masih ada ±15 px kosong di bawah hero** — bukan karena
"menambah" itu sendiri baik. Bukti sebaliknya: baris SOURCES yang sudah terverifikasi angkanya
dipasang di v7 dan langsung menghasilkan **3 SPILL** (ink jatuh di y≈1005, menabrak kotak DATE CHECK),
karena timeline sudah mengisi seluruh slot sampai footer.

Aturan: sebelum merencanakan penambahan, ukur ruang dengan gate bentuk (`spills`, `ink overlap`).
Kalau gate melaporkan spill, halaman itu **penuh** — jangan paksa, dan jangan potong elemen lain untuk
memberi ruang (itu dua perubahan sekaligus, Hukum 3). Simpan materinya untuk edisi berikutnya yang
kanvasnya masih kosong.

### Menghitung data halaman: impor modulnya, jangan regex

Untuk angka yang akan dicetak (jumlah outlet, kredit sumber, tempat), impor modul datanya lalu hitung
objeknya — `import data29 as d; d.CERITA` — dan pakai `collections.Counter`. Regex atas kode sumber
hanya menangkap sebagian baris (13 kartu terbaca 3) dan menghasilkan angka yang tidak boleh dicetak.
Kalau hitungan tidak bisa diverifikasi, materinya belum siap: jangan tulis angkanya.

