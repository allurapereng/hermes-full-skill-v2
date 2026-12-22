# Menaikkan skor halaman/gambar yang dinilai juri (make.fun)

Skor entri visual = win rate antar-entri, bukan nilai mutlak. Perubahan yang "kelihatan lebih bagus" sering tidak bergerak
atau turun. Berkas ini memuat tangga terukur satu halaman berita 29 cerita, aturan yang keluar darinya, cara mengukur, dan
batas penilai tiruan.

## 1. Tangga terukur (satu halaman, tujuh entri)

| perubahan | skor | rank |
|---|---|---|
| dasar: 1 lead, 12 kartu bergambar, 6 angka, footer utuh | 97,7084 | 650 |
| 47 cerita (kartu mengecil) | 97,6612 | 754 |
| tukar hero jadi gambar prosedural + huruf footer dikecilkan | 96,3141 | 3690 |
| + bar indeks region + kotak koreksi (mengisi ruang yang SUDAH ADA) | **98,0407** | 225 |
| + 12 ilustrasi AI di pita gambar kartu | 97,7490 | — |
| + satu BARIS teks baru di masthead | 97,9941 | — |
| isi teks dek yang SUDAH ADA dengan aritmetika hari itu | **98,1660** | 144 |
| tukar 2 cerita (29 tetap) demi 2 region baru | 97,2946 | — |
| ganti kalimat judul lead (lebar ≤ lama, satu baris) | 97,7117 | — |

Dua puncak (98,04 dan 98,17) sama-sama berasal dari menambah/mengisi informasi TANPA menggeser kerangka. Dua percobaan
terakhir (tukar cerita, ganti kalimat) membuktikan arah sebaliknya: mengubah ISI tanpa menambah informasi tidak bergerak.

- **Mengganti cerita demi keberagaman wilayah = rugi.** 10 → 12 region dengan menukar dua cerita terlemah mencetak **−0,87**: juri
  menimbang kekuatan tiap cerita, bukan jumlah nama wilayah. Jangan kejar angka "N regions" dengan mengorbankan cerita.
- **Mengubah kalimat di kotak yang sama = nol.** Judul utama ditulis ulang agar menyebut nama hari + peristiwa khas (kriteria
  pertama rubrik) dengan lebar ≤ baris lama: **−0,45, di dalam satu standard error** (dev rate 0,977117 se 0,005167 vs 0,981660
  se 0,004436; interval 90% tumpang tindih). Yang dibaca juri adalah blok informasi ADA/TIDAK ADA, bukan pilihan kata.

## 2. Aturan

- **Tambah informasi hanya bila geometri tidak bergeser.** Mengisi ruang yang sudah ada (pita angka, footer, sel kosong, teks dek
  yang tempatnya sudah disediakan) menaikkan. Menambah baris/blok baru menambah tinggi → semua di bawahnya turun → hampir selalu
  kehilangan poin walau isinya benar dan jujur.
- **Yang paling mahal: mengganti sistem gambar atau mengecilkan huruf.** Menukar ilustrasi utama + memangkas tipografi footer
  memakan 1,4 poin pada halaman yang isinya tidak berubah. Satu percobaan = satu perubahan; dua hal berubah sekaligus = tidak bisa
  ditafsirkan.
- **Menambah cerita/kartu bukan pengungkit.** 29 → 47 cerita turun karena kartu mengecil; juara dengan 47 cerita mencapainya dengan
  kerapatan yang tidak merusak keterbacaan.
- **Ukuran berkas ikut memberi tekanan.** Halaman yang membengkak (756 KB → 1,03 MB) tidak menaikkan skor; jaga dekat versi terbaik.
- **Buktikan area yang berubah:** `ImageChops.difference(ref, new).getbbox()` harus jatuh di dalam elemen yang diedit (mis. baris
  dek: y 30–60). Kalau bbox menyentuh pita angka/kartu/peta/footer, revert — jangan berdebat dengan hasil ukur.
- **Plafon harus diakui.** Empat percobaan berturut-turut dalam pita ±0,3 poin = derau. Patok entri tertinggi sebagai final
  (`makefun final <slug> <submission_id>`), lalu katakan plafonnya apa adanya.

## 3. Alat ukur (semua dari piksel, tanpa selera)

```bash
python3 <alat>/harness_winrate.py unduh <slug> 6 6      # 6 teratas + 6 median → lawan/<slug>/*.webp

python3 <alat>/ukur.py entry.png lawan/<slug>/*.webp
#  warna_unik   jumlah warna setelah kuantisasi 5 bit → kekayaan palet/ilustrasi
#  jenuh_pct    piksel bersaturasi tinggi → luas ilustrasi
#  gelap_pct    piksel gelap → berat tinta/judul
#  krem_pct     piksel terang → ruang kosong
#  baris_teks   pita horizontal bertinta → jumlah blok teks
#  kontras      simpangan baku luminance

python3 <alat>/adu.py kandidat.png lawan.webp            # dua gambar, satu pilihan
python3 <alat>/adu.py lawan.webp kandidat.png           # urutan dibalik = kontrol bias posisi
```

Patokan juara satu bounty berita: `warna_unik` 2.940–8.360 · `gelap` 6,4–17,6% · `krem` 59–82%. Entri kita 1.882 / 30,2 / 54,3.
Itu petunjuk DI MANA memeriksa, bukan target yang dijamin menaikkan skor.

## 4. Batas penilai tiruan (jangan dijadikan penentu)

- Model VL sebagai juri tiruan **tidak monoton**: halaman yang sama bisa 56–85 pada panggilan berbeda.
- **Tidak berkorelasi dengan juri asli.** Terukur: ia memilih kandidat 92 vs 84 (dan menang 14/24 adu melawan dua belas artefak
  teratas), tetapi skor server kandidat itu 0,29 LEBIH RENDAH. Ia juga menilai halaman berita dengan kacamata genre lain ketika
  system prompt-nya masih memuat kriteria genre tersebut — selalu tulis kriteria per-bounty.
- Karena itu penilai tiruan dipakai untuk menemukan **cacat nyata** (HUD hilang, busur jangkauan tidak tergambar, teks meluber,
  angka tak terikat cerita) dan membandingkan dua kandidat sendiri; keputusan kirim HANYA dari skor server.
- Adu berpasangan punya bias posisi (cenderung memilih gambar kedua) → jalankan dua urutan, perlakukan hasilnya sebagai saringan.

## 5. Metrik naik tetapi skor turun = salah sasaran

Gradien halus menaikkan `warna_unik` 1.882 → 1.936 dan juri menyebut dua halaman identik (seri 85:85); mengganti dua belas
ilustrasi menaikkan ke 3.331 tetapi skor turun 0,29. Kalau perubahan hanya menggerakkan angka metrik, kembalikan ke versi
sebelumnya — jangan kirim berharap skor ikut naik.
