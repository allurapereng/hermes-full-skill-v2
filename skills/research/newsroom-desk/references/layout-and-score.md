# Tangga skor edisi berita (angka nyata) dan tata letak yang menang

Kolom "skor" = penilaian juri make.fun (0–100, satu entri vs puluhan ribu).
Semua entri di bawah adalah entri kita sendiri; angka dari halaman hasil.

## 1. Tangga 29 Nov 2026 (kolam 7.692 entri ber-skor)

| Versi | Perubahan | Skor | Rank |
|---|---|---|---|
| v1 | 29 cerita, kartu 3 kolom, footer tanggal | 97,7084 | 650 |
| v2 | 47 cerita (breadth) | 97,6612 | 754 |
| v3 | hero ditukar + huruf footer dikecilkan | 96,3141 | 3.690 |
| **v4** | **+ bar indeks region, + kotak CORRECTIONS** (tanpa tambah tinggi) | **98,0407** | 225 |
| v5 | 12 ilustrasi Seedream per kartu | 97,7490 | — |
| v6 | + 1 baris masthead | 97,9941 | — |
| **v7** | v4 + dek satu baris berisi aritmetika hari (tanpa menambah tinggi) | **98,1660** | **144** |
| v9 | hanya kalimat headline lead diganti | 0,977117 (dev) | — |

Yang dibaca dari tabel ini:

1. **Informasi baru yang mengubah cara membaca** = satu-satunya kenaikan
   konsisten (+0,33 lalu +0,13).
2. **Ornamen** (ilustrasi per kartu) tidak menaikkan (97,75 < 98,04).
3. **Menukar hero / mengecilkan huruf** menjatuhkan paling dalam (−1,40).
4. **Breadth** (29 → 47 cerita) tidak menaikkan apa pun.
5. **Mengubah kalimat judul saja** = −0,45, masih di dalam 1 SE → bukan perbaikan,
   bukan kerusakan; jangan diklaim sebagai ilmu.

## 2. Tangga 28 Nov 2026 (kolam 10.972)

| Versi | Perubahan | Skor |
|---|---|---|
| v5 (final) | pita 6 angka DI ATAS grid, why 1 baris 12/12 kartu, peta 560 px + wire 2 kolom | **98,2336** (rank 843) |
| v6 | 40 cerita, brief dipadatkan, pin peta berdesakan | 97,8389 |
| v12 | 9 kartu lega 150 px, huruf besar | 96,9381 |

Pelajaran: memperbesar huruf dengan **mengurangi** kartu = turun 1,3 poin;
pita angka di atas grid menaikkan tanpa mengambil ruang kartu.

## 3. Tangga 26–27 Nov 2026

| Edisi | Perubahan | Skor |
|---|---|---|
| 26 Nov v11 | 37 cerita, headline 11 px, ikon 74×42 | 97,14 |
| 26 Nov v12 | label 14 px di tiap kartu, headline dipendekkan 9 px | 95,14 |
| 27 Nov v16 | 36 kartu seragam | 95,42 |
| 27 Nov v17 | 12 kartu + briefs + peta | 97,21 |
| 27 Nov v18 | 9 foto wire ber-kredit + lead + 8 kartu 236 px | **97,90** (rank 230–261 / 4.553) |
| 27 Nov v19 | kurangi isi, perbesar teks | 97,01 |
| 27 Nov v20 | 38 cerita + sidebar angka, kartu 185 px | 95,23–96,72 |
| 27 Nov v23 | sidebar angka jadi **pita horizontal** 54 px, kartu tetap 235,5 px | 97,96 |

Larangan yang terukur: **kartu tidak boleh < 235 px**. Sidebar kolom memakan
lebar dan mengecilkan kartu → skor jatuh 1–2,5 poin. Pita horizontal membayar
hanya dengan tinggi (lead 40 px + padding brief 14 px).

## 4. Resep tata letak yang menang (ringkas)

1. **Pita angka** (5–6 angka) di atas grid: label 7,6 px, angka 30 px, garis tipis.
2. **Lead** dengan simbol ±2× simbol kartu; jangan pernah menukarnya.
3. **Kartu 3 kolom** (≥235 px) dengan: tag region·bidang, badge status
   (DONE/SAID/REPORT/RESULT), ilustrasi 36% tinggi, dan **why 1 baris ≤64 char**.
4. **Briefs 2 kolom** (heading "ALSO ON <HARI> · N MORE").
5. **Peta** 560×150 (pin + nomor) bersebelahan dengan wire.
6. **Footer** DATE CHECK + key "HOW SURE" + "drawn, not photographed".
7. **Kotak CORRECTIONS** bila ada perbaikan — ini menaikkan skor, bukan merusak.

## 5. Gerbang baca

- Semua 36/36 item bertanggal sampai jam.
- Tidak ada dua cerita yang memakai simbol sama (render menolak duplikat).
- Pada 300 px (pratinjau kartu), tanggal adalah elemen terbesar dan headline
  masih terbaca; tipe tile ≥ 27 px di kanvas 1024.
- Kontras teks kartu ≥ 4,5:1 (terukur; warna region gelap dipakai untuk itu).
