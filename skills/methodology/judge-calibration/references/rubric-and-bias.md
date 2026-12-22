# Rubrik & bias: mekanik juri dan cara mengujinya

## 1. Mekanik juri make.fun (kutipan RULES, 30 Nov 2026)

| Hal | Nilai | Sumber |
|---|---|---|
| Kriteria | 5, **berurut**; yang pertama berbeda menang, kecuali kriteria berikutnya berbeda jauh lebih besar | RULES "Rank by these criteria" |
| Format panggilan | dua entri per panggilan, label A dan B, **tanpa seri** | RULES |
| Skor panggilan | `0,5 + margin/10` (margin 1..5 → 0,6..1,0); tanpa vonis → 0,5 keduanya | RULES |
| Skor pertandingan | rata-rata **dua panggilan, satu di tiap urutan** | RULES |
| Yang dilihat juri | 1 lembar kontak (kontak sheet 768×480) + garis besar sumber | RULES |
| Anggaran | **1.536 token input** per entri; lembar kontak menghabiskan sebagian besar | RULES |

Konsekuensi yang tidak selalu disadari:

1. **Sampul = panggung.** Tangkapan pertama menurut nama ada di atas lembar kontak.
2. **Satu perbedaan mencolok > banyak perbaikan kecil** (margin 5 = 1,0; margin 1 = 0,6).
3. **Garis besar sumber hanya "nama berkas + deklarasi"** → penamaan fungsi/berkas
   ikut dinilai (kriteria 5), isi kode tidak dibaca penuh.

## 2. Bias yang terukur di alat kita

| Bias | Cara menguji | Hasil |
|---|---|---|
| Posisi (yang pertama dipilih) | dua berkas **identik**, juri selalu memilih yang pertama | "win rate" 70% (7/10), bias posisi 1,00, selang 0,397–0,892 |
| Ukuran (yang lebih panjang menang) | berkas 4.000 B vs 100 B, juri memilih yang lebih besar | 10/10, selang 0,722–1,0 |
| Keyakinan berlebih | melaporkan persen tanpa n | 97,96 → "98" = klaim palsu +0,04 |

Aturan: setiap kali memakai juri model, jalankan **uji identik** sekali
(`pairwise.py --a x --b x`). Kalau bias posisi > 0,7, prompt juri yang salah
(biasanya tidak menyebut kriteria berurut), bukan karyanya.

## 3. Prompt juri tiruan (yang tidak menipu)

```
Kamu juri. Kriteria, berurut, yang pertama berbeda menang:
1. <kriteria 1 dari RULES>
2. ...
Bandingkan dua entri, A dan B, pada artefak yang diberikan.
Jawab: "A" atau "B", lalu "margin N" (1 = tipis, 5 = jauh lebih baik), lalu satu kalimat alasan.
Tidak ada seri. Jangan menilai hal di luar kriteria.
```

Tiga hal yang membuat prompt juri tiruan menipu:
- memberi contoh jawaban yang menguntungkan satu sisi;
- membiarkan juri "menilai keseluruhan" tanpa kriteria berurut;
- menambahkan "pilih yang lebih lengkap" padahal RULES tidak begitu.

## 4. Selang Wilson (kenapa bukan persen saja)

Untuk kemenangan k dari n percobaan, selang 95% dihitung dengan Wilson (bukan
normal) karena n kecil. Contoh nyata dari alat ini:

| k/n | win rate | selang 95% | Boleh diklaim? |
|---|---|---|---|
| 10/10 | 1,00 | 0,722–1,0 | ya (unggul jelas) |
| 7/10 | 0,70 | 0,397–0,892 | **tidak** (memuat 0,5) |
| 8/10 | 0,80 | 0,490–0,943 | **tidak** (batas bawah < 0,5) |
| 12/12 | 1,00 | 0,758–1,0 | ya |

Untuk 8/10 diperlukan ±14 percobaan agar batas bawah melewati 0,5. Karena itu
aturan "≥ 10 perbandingan" adalah minimum, bukan target.

## 5. Juri manusia vs juri model

- Juri manusia membaca konteks (cerita, tujuan); model membaca artefak yang
  diberikan. Karena itu artefak harus **berdiri sendiri**: kontak sheet yang
  menunjukkan keadaan mulai/main/akhir, bukan satu frame acak.
- Model sangat sensitif pada ukuran & keterbacaan (teks kecil hilang saat
  diperkecil). Juri manusia bisa membuka gambar penuh; model tidak.
- Jangan menyimpulkan "model salah" saat ia memilih versi yang lebih mudah
  dibaca: kemungkinan besar penilaian final juga begitu (terbukti: 13 kartu
  lega kalah dari 29 kartu padat — kepadatan yang terbaca menang).
