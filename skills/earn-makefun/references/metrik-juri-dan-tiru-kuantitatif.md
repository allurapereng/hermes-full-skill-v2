# Metrik juri & tiru kuantitatif (bounty berjuri make.fun)

Dipakai untuk bounty yang dinilai juri AI dengan skor = **win rate head-to-head**, bukan nilai absolut. Untuk bounty
dinilai mesin (byte/CPU), pakai `references/kelas-dinilai-mesin.md`.

## 1. Arti angka

- `win_rate_micro` (owner view) = rasio 0..1.000.000. 980407 = **98,0407%**.
- 97,7% berarti kalah dari 2,3% lawan; naik ke 98,0% berarti kalah dari 2,0%. Satu poin = mengalahkan ~1 dari 100
  lawan tambahan, bukan "tambah satu elemen".
- Rank numerik = `1 + jumlah entri dengan skor lebih tinggi`, dihitung dari **paginasi penuh** daftar publik
  (`?limit=100&cursor=…`, maksimum 100 per halaman). Daftar tidak diurutkan; sapuan sebagian memberi rank palsu.
  Tie-break resmi = ukuran dossier lebih kecil, jadi tulis rank sebagai rentang bila ada skor kembar.
- Skor bergerak antar ronde (basis pembanding berganti). Selalu tulis ronde/waktu bersama angkanya.

## 2. Harness adu (bukan juri tiruan tunggal)

```
python3 harness_winrate.py unduh <slug> 6 6     # 6 teratas + 6 di sekitar median, simpan di lawan/<slug>/
python3 harness_winrate.py adu <slug> <entry.png>   # adu.py per lawan, laporkan menang/seri/kalah
```

`adu.py <A> <B>` meminta model VL memilih satu pemenang dengan kriteria rubrik dan mengembalikan
`PILIHAN: A|B|SERI` + skor + satu alasan. Aturan pemakaian:

- **A = entri kita**. `A` berarti menang.
- Laporkan `menang X dari N`, jangan rata-ratakan skornya.
- Model kadang balas kosong (1 dari 4 panggilan pada satu sesi); ulangi panggilan kosong, jangan dihitung seri.
- Keputusan kirim: **hanya bila win-rate naik** dibanding entri yang sedang menjadi `final`.

## 3. Kenapa juri tiruan tunggal menyesatkan

Dua bukti dari satu sesi:

| entri | skor juri tiruan | skor server |
|---|---|---|
| v1 (29 cerita, hero ilustrasi) | 78 | 97,7084% |
| v3 (v1 + 2 blok, hero diganti gambar prosedural) | **85** (dipilih menang) | **96,3141%** |
| v2 (47 cerita) | 74 | 97,6612% |
| v5 (12 ilustrasi AI di kartu, metrik paling dekat juara) | **92** (dipilih menang atas v4) | **97,7490%** (−0,29) |
| v6 (v4 + satu baris masthead, satu-satunya piksel yang berubah) | — | **97,9941%** (−0,047) |
| v7 (v4, teks dek yang SUDAH ADA diisi aritmetika hari) | — | **98,1660%** (+0,125, rank 144) |
| v8 (dua cerita ditukar demi dua region baru, jumlah tetap 29) | — | **97,2946%** (−0,87) |
| v9 (v7, judul lead saja diganti, satu baris 25 px) | — | **97,7117%** (−0,45, di dalam 1 SE) |

## 3b. Pola kausal yang terbukti: isi ruang yang SUDAH ADA, jangan menambah ruang

Dari sembilan entri satu halaman, hanya dua yang menaikkan skor, dan keduanya bentuknya sama:

| perubahan | tinggi halaman | hasil |
|---|---|---|
| v4: bar indeks region + kotak koreksi, mengisi pita & footer yang sudah ada | tidak berubah | +0,33 |
| v7: isi teks dek satu baris dengan aritmetika hari itu | tidak berubah | +0,125 |
| v6: menambah SATU baris baru di masthead | +8 px, semua blok di bawahnya turun | −0,047 |
| v3: tukar ilustrasi hero + kecilkan huruf footer | tidak berubah tapi sistem gambar/tipe berubah | −1,40 |
| v5: ganti 12 simbol kartu dengan ilustrasi AI | tidak berubah, tapi dua sistem gambar | −0,29 |
| v8: tukar dua cerita demi dua region baru | tidak berubah, isi berganti | −0,87 |

Aturan operasionalnya: **informasi boleh bertambah hanya bila geometri tidak bergerak.** Elemen baru harus masuk ke
kotak yang sudah punya ruang kosong (pita angka, footer, dek), dan bukti bahwa tidak ada yang bergeser adalah
diff piksel terbatas pada kotak itu:

```
python3 -c "from PIL import Image, ImageChops; print(ImageChops.difference(Image.open('v_lama.png').convert('RGB'), Image.open('entry.png').convert('RGB')).getbbox())"
```

Kalau bbox menyentuh pita angka, kartu, peta, atau footer — batal, jangan kirim. Kalau perlu ruang, ambil dari
padding atau potong satu baris pendek; **jangan pernah** dari ukuran huruf atau ukuran gambar. Dan menukar isi
(cerita, ilustrasi, judul) bukan "perubahan kecil": v8 kehilangan 0,87 poin karena dua cerita yang dibuang ternyata
lebih kuat daripada dua yang masuk, dan v9 menunjukkan mengganti KALIMAT di kotak yang sama tidak menggerakkan juri
sama sekali (0,45 pp < 1 SE).

## 3c. Server menerbitkan galat baku (SE) — putuskan dengan itu, bukan dengan selisih poin

Owner view memuat `dev rate 0,981660 (se 0,004436)` dan `0,977117 (se 0,005167)`. Selisih 0,45 pp itu **di dalam
satu SE**: interval 90% keduanya tumpang tindih (0,9686–0,9856 vs 0,9744–0,9890). Sebelum menyebut sebuah versi
"lebih baik", bandingkan selisihnya dengan SE-nya; kalau lebih kecil, tulis "setara" dan jangan pakai versi itu
sebagai bukti arah. Ini juga alasan `final` harus dipilih dari skor tertinggi yang sudah terbit, bukan dari versi
terakhir yang kita yakini lebih rapi.

Juri tiruan menilai "kerapian/keterbacaan" pada satu gambar; juri asli membandingkan dua entri dan diputuskan pada
perbedaan pertama menurut rubrik. Selisih arah ini cukup untuk membalik keputusan kirim. Selain itu system prompt
juri tiruan yang di-hardcode untuk satu bounty akan menilai bounty lain dengan kacamata salah (pernah: skor 0–5 untuk
halaman berita karena prompt-nya berbicara soal game). Kriteria wajib datang dari `RULES.txt` bounty yang sedang
digarap, bukan dari prompt bawaan alat.

## 4. Metrik piksel untuk tiru kuantitatif

`ukur.py <png>` mencetak tujuh angka yang bisa dibandingkan antar-entri tanpa selera:

| metrik | arti | arah yang diinginkan |
|---|---|---|
| `warna_unik` | warna setelah kuantisasi 5 bit | tinggi (kekayaan ilustrasi) |
| `jenuh_pct` | piksel bersaturasi > 0,35 | sedang (30–40%) |
| `gelap_pct` | piksel V < 0,35 | rendah |
| `krem_pct` | piksel V > 0,85 | tinggi (ruang kosong) |
| `baris_teks` | pita baris bertinta | sedang; terlalu tinggi = padat |
| `kontras` | simpangan baku luminance | sedang |

Contoh nyata (halaman berita, 1024×1024):

```
kita v1    warna 1.816 · jenuh 34,9 · gelap 30,6 · krem 54,4 · baris 795
kita v4    warna 1.880 · jenuh 35,2 · gelap 30,2 · krem 54,3 · baris 799
juara      warna 2.940–8.360 · jenuh 8–32 · gelap 6,4–17,6 · krem 59–82 · baris 580–791
```

Pembacaan: jarak terbesar bukan jumlah cerita, melainkan **kekayaan warna ilustrasi** dan **berat tinta** (halaman kita
dua kali lebih gelap). Menambal gradien halus di atas simbol vektor hanya menggerakkan warna 1.882 → 1.936 dan juri
menyebut kedua halaman *pixel-identical*.

**Angka juara itu DESKRIPTIF, bukan kausal — mengejarnya bisa menurunkan skor.** Dua percobaan berurutan di satu bounty
membuktikan arah ini buntu: mengganti 12 simbol kartu dengan ilustrasi AI (warna 1.882 → 3.331, gelap 30,2 → 23,4, jadi
semua metrik "mendekati juara") mencetak **97,7490% — turun 0,29** dari versi yang metriknya lebih jauh dari juara;
halaman jadi dua sistem gambar bercampur (foto-realistis di kartu, vektor di peta/lead) dan berkas membengkak ke
1.029.786 B, 18 KB di bawah cap 1 MiB. Aturannya: pakai metrik piksel untuk **mendeteksi cacat** (halaman terlalu gelap,
terlalu padat, ruang kosong kurang), bukan sebagai target yang dikejar angka per angka. Kalau warna memang jadi
hipotesis, ubah SELURUH sistem gambar serentak — mengganti sebagian justru menciptakan ketidakkonsistenan yang dihukum.

## 5. Disiplin percobaan

1. Baca `RULES.txt` dan turunkan tiap kriteria menjadi angka yang bisa diperiksa sebelum render.
2. Ukur artefak juara (piksel + hitungan blok), cocokkan angka, jangan menyalin daftar elemen.
3. Ubah SATU variabel; ukur `ukur.py` + adu; kirim hanya bila win-rate naik; kalau tidak, kembalikan versi lama.
4. Setelah dua entri mencetak skor identik, berhenti mengiterasi parameter — kelas pembacaan yang sama tidak akan
   menembus plafon.
5. **Tetapkan pita derau SEBELUM mengejar kenaikan kecil.** Enam entri berturut-turut pada satu bounty bergerak di
   97,66–98,04 dengan puncak di tengah; perubahan yang secara mekanis hanya menyentuh satu baris teks (bbox
   `(726, 41, 996, 52)` — 270×11 px) tetap bergeser −0,047. Jadi selisih < ±0,3 poin **bukan bukti** bahwa sebuah ide
   lebih baik atau lebih buruk; kirim hanya perubahan yang bisa dijelaskan mekanismenya (informasi baru yang jujur,
   blok yang tidak memakan tinggi kartu), dan berhenti ketika tiga arah berbeda jatuh di dalam pita itu.
6. Laporkan angka apa adanya: skor server, rank numerik, dan jumlah lawan yang kita kalahi. Jangan sebut nilai hadiah
   sebagai pendapatan; pendapatan hanya dari `/api/activity/payouts` + saldo wallet on-chain.
