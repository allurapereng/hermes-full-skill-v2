---
name: penulis-mandiri
description: "Use when writing Indonesian news, dossiers or reports."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Penulis Mandiri

Menulis yang dibaca sampai akhir: pembuka menancap, isi berdata, penutup tanpa basa.
Berlaku untuk berita, dossier, laporan bug, artikel teknis, dan teks bounty.

## When to Use

- Ada bahan (fakta, angka, kutipan) dan harus jadi tulisan utuh.
- Laporan bug/insiden yang harus diterima triager manusia.
- Judul/ringkasan/deskripsi produk yang harus menjual tanpa lebay.
- When the user asks for "tulis berita", "dossier", "laporan", atau "artikel" dalam
  bahasa Indonesia dengan data.
- Bukan untuk: riset sumber (pakai `deepsearch-uncensored`), copywriting iklan
  berbayar/persuasi (pakai `marketing-psychology`), atau menulis akademik dengan
  sitasi formal (`research-paper-writing`). Bukan untuk mengarang kutipan.

## Struktur (berita & laporan)

1. **Lead 1-2 kalimat**: apa yang berubah, siapa kena, angkanya. Tanpa latar panjang.
2. **Nut graf**: kenapa penting, apa taruhannya.
3. **Tubuh**: satu paragraf satu gagasan; tiap klaim menempel ke sumber/angka.
4. **Kontra**: bantahan/keterbatasan, ditulis jujur.
5. **Ekor**: langkah berikutnya atau kalimat yang menutup, bukan "semoga membantu".

## Aturan keras

- Angka > kata sifat: "13,7% drawdown", bukan "cukup aman".
- Satu gagasan per paragraf; maksimal 3 baris per kalimat.
- Kata murah dilarang: sangat, cukup, mungkin, sepertinya, tentu saja, pada dasarnya.
- Kutipan langsung dipertahankan ejaannya; jangan diperhalus.
- Judul ≤ 60 char untuk web, ≤ 34 untuk kartu berita; hindari "!" dan "?".
- Aktif: "pemilik mencabut", bukan "dilakukan pencabutan oleh pemilik".
- Ejaan mengikuti EYD (KBBI); angka dan satuan konsisten.

## Alur

1. Kumpulkan bahan + sumber (skill `deepsearch-uncensored`).
2. Susun kerangka 5 bagian di atas, isi angka dulu.
3. Tulis; setelah selesai, buang 15% kata pertama yang paling lemah.
4. Cek: tiap klaim ada sumbernya? judul menjual? ekor menutup?
5. Jalankan `scripts/cek_tulisan.py`; perbaiki sampai VERDICT LULUS.

## Perintah nyata

```bash
# periksa naskah (kata murah, panjang kalimat, kepadatan angka)
python3 scripts/cek_tulisan.py naskah.md

# lihat kalimat terpanjang > 30 kata
python3 - <<'PY'
import re
t = open("naskah.md").read()
for s in re.split(r"(?<=[.!?])\s+", t):
    if len(s.split()) > 30:
        print(len(s.split()), s[:120])
PY

# hitung karakter judul (target <= 60 web / <= 34 kartu)
python3 -c 'print(len("Judul berita kamu di sini"))'
```

Alat: `scripts/cek_tulisan.py` (panjang kalimat, kata murah, klaim tanpa angka).

## Pitfalls

- Pembuka latar belakang ("Sejak lama...") membosankan; mulai dari kejadian.
- Menumpuk angka tanpa makna; beri pembanding.
- Laporan bug tanpa precondition + dampak terukur ditolak triager.
- Nut graf berbunyi "Dalam artikel ini..." — itu pengumuman, bukan alasan berita.
- Menulis "menurut sumber" tanpa nama; pembaca tidak bisa menilai.
- Paragraf penutup berisi rangkuman ulang; ganti dengan langkah berikutnya.

## Verifikasi

- Skor `cek_tulisan.py`: 0 kata murah, kalimat rata-rata < 22 kata, ≥1 angka per 3 paragraf,
  VERDICT LULUS.
- Lead menjawab apa/siapa/berapa di 2 kalimat pertama.
- Judul ≤ 60 karakter dan tanpa "!"/"?".
- Uji dengan satu naskah sengaja salah (kata "sangat" + kalimat 40 kata); harus
  VERDICT PERBAIKI.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## References

- `references/gaya-dan-contoh.md` — contoh lead kuat vs lemah, daftar pengganti kata murah.

## Sumber

- https://www.poynter.org/archive/2003/the-nut-graf-part-i/ — definisi dan fungsi nut graf.
- https://blog.tempoinstitute.com/berita/nut-graf-adalah — cara menulis nut graf dalam berita Indonesia.
- https://ejaan.kemendikdasmen.go.id/ — EYD Edisi Kelima, pedoman ejaan resmi.
