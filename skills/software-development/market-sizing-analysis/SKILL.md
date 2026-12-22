---
name: market-sizing-analysis
description: 'Use when sizing TAM, SAM, and SOM for a startup market.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [market-sizing, tam, sam, som, startup, finance, research]
triggers:
  - "butuh TAM / SAM / SOM untuk pitch deck atau fundraising"
  - "hitung pasar dari laporan industri (top-down) atau dari jumlah pelanggan × harga (bottom-up)"
  - "valuasi peluang produk baru dengan value theory / willingness to pay"
  - "pertanyaan investor: seberapa besar pasar dan berapa yang realistis diambil"
dependencies:
  - data riset pasar (laporan industri, statistik resmi) atau asumsi yang bisa diaudit
  - kalkulator/spreadsheet atau python untuk cek ulang aritmetika
metadata:
  hermes:
    category: software-development
---

# Market sizing analysis

Menghitung TAM, SAM, SOM dengan tiga metode yang saling menguji: top-down, bottom-up,
dan value theory. Output: satu model yang angka nya bisa dilacak sumber dan asumsinya.

## When to Use

- Menyusun angka pasar untuk pitch deck, proposal investor, atau rencana bisnis.
- Butuh satu pasar yang dikecilkan bertahap: TAM → SAM → SOM dengan filter geografis/segmen.
- Produk baru/kategori baru yang belum ada laporan pasar: pakai value theory + bottom-up.
- Investor menantang "how did you get this number?" dan perlu jejak asumsi per baris.

- Bukan untuk: proyeksi keuangan multi-tahun (`startup-financial-modeling`), riset kompetitor kualitatif (`competitive-platform-analysis`), atau memilih pasar yang belum divalidasi — sizing tidak membuktikan demand.

## Tiga metode

1. **Top-down** — mulai dari ukuran kategori yang sudah dipublikasikan, kalikan filter geografi lalu segmen.
   `SAM = TAM × Geographic % × Segment %`
2. **Bottom-up** — jumlah pelanggan yang bisa dilayani × pendapatan per pelanggan per tahun.
   `SAM = Σ (Eligible Customer Count × Annual Revenue per Customer)`
   `SOM = SAM × Realistic Penetration Rate (tahun 3–5)`
3. **Value theory** — untuk kategori baru: biaya masalah yang diselesaikan × persen yang bisa dipecahkan × willingness to pay (umumnya 10–30% dari nilai).
   `Price per Customer = Problem Cost × % Solved × WTP%`

## Alur

1. Tentukan pertanyaan: pasar untuk produk **apa**, di **wilayah mana**, tahun **berapa**, dan **pelanggan siapa**.
2. Kumpulkan 2–3 sumber top-down (laporan industri, statistik resmi); catat judul, tahun, dan definisi kategori — definisi antar sumber sering beda.
3. Bangun bottom-up dari jumlah unit: jumlah perusahaan/individu di segmen × penetrasi adopsi × harga tahunan.
4. Bandingkan top-down dan bottom-up. Kalau selisih >2×, cek definisi dan asumsi; jangan diam-diam pilih yang terbesar.
5. Kecilkan ke SAM dengan filter yang bisa dipertahankan (bahasa, regulasi, kanal, kemampuan produk).
6. Tentukan SOM dengan pangsa realistis tahun 3–5, bukan "1% dari pasar dunia".
7. Tulis asumsi, sumber, dan sensitivitas (mis. SAM ±30% mengubah SOM berapa).

## Contoh kerja (angka fiktif, cek ulang)

```
Segmen: 12.000 toko e-commerce di Amerika Utara yang memenuhi syarat
Harga tahunan: $600
SAM = 12.000 × $600 = $7.200.000
SOM (penetrasi 3% tahun ke-3) = $7.200.000 × 0,03 = $216.000
```

Sensitivitas: jika jumlah toko yang memenuhi syarat hanya 6.000, SAM turun separuh
menjadi $3.600.000 dan SOM $108.000 — tampilkan rentang, bukan satu titik.

```python
# cek ulang aritmetika sebelum masuk deck
eligible, price, penetration = 12_000, 600, 0.03
sam = eligible * price
som = sam * penetration
print(f"SAM={sam:,.0f} SOM={som:,.0f}")   # SAM=7,200,000 SOM=216,000
```

## Jebakan

- **Menyebut TAM sebagai "pasar yang bisa kami ambil".** TAM adalah seluruh kategori; tanpa filter itu klaim tidak bisa dipertahankan.
- **Mencampur metode tanpa label.** Top-down dan bottom-up boleh dipakai bersamaan sebagai triangulasi, tetapi setiap angka harus menyebut metodenya.
- **Double counting.** Menjumlahkan dua segmen yang saling tumpang tindih (mis. "SME" dan "retail") membuat TAM membesar tanpa dasar.
- **SOM 2–5% sebagai aturan mati.** Itu kebiasaan presentasi, bukan hukum; SOM harus diturunkan dari kapasitas, kompetisi, dan panjang sales cycle.
- **Harga tahunan vs bulanan.** Kalikan dengan 12 atau sebutkan periode; kesalahan ini biasanya 12×.
- **Mata uang dan tahun tercampur.** Catat kurs dan tahun data; jangan membandingkan laporan 2022 dengan harga 2026 tanpa penyesuaian.
- **Persen berlaku pada basis yang salah.** "10% pasar" untuk SAM vs TAM memberi hasil sangat berbeda; tulis basisnya.
- **Sumber tanpa definisi.** Laporan "global email marketing" bisa mencakup jasa agensi; cek cakupannya sebelum dipakai.

## Verifikasi

- Setiap angka di model punya sumber atau asumsi tertulis; tidak ada sel tanpa jejak.
- Hitung ulang semua formula dengan python/spreadsheet; hasil harus identik dengan yang ditulis.
- Uji kasus batas: penetrasi 0% → SOM 0; filter 100% → SAM = TAM.
- Jalankan ulang perhitungan 2×; hasil harus stabil.
- Klaim selesai hanya setelah angka dan sumber diperiksa, bukan setelah slide ditulis.

## Rujukan

- references/asli.md
- references/data-sources.md

## Sumber

- https://stripe.com/resources/more/tam-sam-and-som — definisi TAM/SAM/SOM dan contoh perhitungan.
- https://breakline.partners/insightspages/tam-sam-som-how-to-size-your-market-for-investors — pendekatan investor-facing dan kesalahan umum.
- https://primaryinsight.com/insights/tam-sam-som — cara investor menilai asumsi sizing.
