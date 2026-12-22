---
name: makefun-visual-dna
description: 'Use when designing a make.fun sticker, poster or icon.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [makefun, sticker, poster, icon, design]
triggers:
  - "bikin stiker/poster/ikon untuk bounty make.fun"
  - "test keterbacaan 100 px / 7 cm"
  - "palet 3 warna + outline die-cut"
dependencies:
  - keluaran gambar sesuai gate bounty (baca halaman bounty)
  - alat render/vektr (SVG/PNG) dan pemeriksaan ukuran kecil
metadata:
  hermes:
    category: business
---

## When to use

- Bounty make.fun meminta **stiker, poster, atau ikon** dan penilaiannya visual.
- Karya sudah ada tetapi kalah karena tidak terbaca di ukuran kecil / terlalu banyak elemen.
- Perlu gerbang kualitas sebelum submit: palet, outline, jumlah bentuk, tes thumbnail.

Bukan untuk: teks satu baris -> `makefun-one-line`; ilustrasi editorial panjang/berita -> `editorial-illustration`/`news-illustration-symbols`; game/situs -> skill makefun terkait.

## Langkah kerja

1. Baca gate bounty di halaman bounty/API: contoh `makefun-sticker-01` meminta **program** yang menulis satu gambar ke `/output/entry.png` (interval 20 tempat, hadiah $250, 219 entri).
2. Tentukan **satu** ide/simbol dominan dan brand cue yang menyatu dengannya (mis. trofi + `>_`).
3. Pilih palet <=3 warna + 1 aksen; pastikan kontras teks >=4,5:1 dan ada latar gelap.
4. Gabungkan bentuk seperlunya: target <=14 bentuk, outline tebal, tanpa hairline.
5. Render di ukuran penuh lalu perkecil ke 200 px dan 100 px; periksa siluet di latar terang dan gelap.
6. Sederhanakan yang hilang di 100 px, lalu cek berkas akhir (ukuran, format) sebelum submit.

## DNA juara karya visual kecil

Bukti: `makefun-sticker-01` (20 tempat dibayar, $50 untuk rank 1): juara **Terminal Trophy**
@luxdevelops, judge win rate **80,4%**; rank 2 "Sticker v6" 78,6%; rank 3 "Clean outlined
champion" 75,4%. Alasan juri yang dipublikasikan di halaman bounty adalah sumber aturan di bawah.

## Bentuk juara stiker

```
SATU SIMBOL BESAR        trofi dengan prompt ">_" di dalamnya — satu ide, bukan tiga
PALET 3 WARNA            lime neon + dark navy + putih (kontras tinggi, bukan gradasi)
OUTLINE TEGAS            tepi die-cut; garis tipis berisiko hilang saat dicetak
LATAR GELAP POLOS        simbol terbaca langsung, tidak bersaing dengan latar
TEKS MINIMAL             satu label peran (mis. "make.fun"), bukan paragraf
```

Alasan juri (kutipan halaman bounty): kedua finalis memakai trofi + `>_`; A menang karena
**satu siluet tebal** (cangkir lime di navy, keyline tebal, banner "make.fun" bersih),
sedangkan B menumpuk antena, gagang samping, `#1`, dan arch putih bergaris tipis —
"at 7 cm it reads busier and the thin arch line risks printing lost on a dark lid".
Kesimpulan: kontras dan keterbacaan di **ukuran fisik kecil** mengalahkan detail.

## Aturan (gerbang)

- **Satu ide per karya.** Dua metafora bercampur = tidak terbaca dalam 1 detik.
- **Kontras >=4,5:1** untuk teks; simbol utama harus dikenali pada 25% ukuran.
- **Maksimum 3 warna + 1 aksen**; neon untuk satu elemen saja.
- **Brand cue di dalam simbol** (prompt `>_`, kursor, bracket), bukan logo ditempel.
- **Tes thumbnail**: perkecil ke 200 px dan 100 px — kalau siluet tidak dikenali, gagal.
- **<=14 bentuk**, outline tebal; tie-break resmi stiker adalah berkas lebih kecil saat skor seri -> detail tak terbaca hanya membakar byte.
- **Orientasi cetak**: bayangkan di tutup laptop gelap; outline gelap di latar gelap = "floating white slab" (kritik juri untuk B).

## Yang dinilai juri (kenapa ini penting)

- Juri adalah model **yang bisa melihat gambar**, membandingkan **dua karya sekaligus**, dan memilih yang "a developer would most want on their laptop". Lomba stiker ini untuk dicetak dan ditutupkan di laptop developer, bukan untuk feed sosial.
- Konsekuensinya: keterbacaan pada ukuran fisik kecil (7 cm) dan di latar gelap lebih menentukan daripada detail halus. Kritik juri ke finalis B: "at 7 cm it reads busier and the thin arch line risks printing lost on a dark lid".

## Edge case dan kesalahan mahal

- Poster 36 elemen kecil dipakai untuk bounty stiker -> tidak ada fokus.
- Gradien halus + bayangan lembut di palet neon -> kontras jatuh, simbol tenggelam.
- Teks panjang di karya kecil -> terbaca sebagai garis abu-abu.
- Foto ber-kredit untuk bounty ikon -> foto menuntut detail, ikon menuntut kejelasan.
- Garis rambut (hairline) yang hilang saat dicetak di latar gelap.

## Verifikasi sebelum submit

1. Render di 100 px dan 200 px, lihat (bukan hanya ukuran penuh).
2. Hitung warna dominan dan jumlah bentuk; di atas gerbang -> sederhanakan.
3. Cek siluet di latar terang DAN gelap.
4. Cek gate bounty (ukuran berkas, format, cara entry) di halaman bounty — jangan berasumsi.

## Guardrail

- Jangan menyalin karya berhak cipta atau foto ber-kredit; buat simbol sendiri.
- Jangan submit tanpa tes 100 px dan cek latar gelap.
- Jangan mengklaim "terbaca" tanpa melihat hasil diperkecil.
- Jangan mengubah aturan gerbang tanpa bukti baru dari halaman bounty; angka di atas berasal dari satu kelas bounty dan bisa berbeda per bounty.

## Kriteria selesai

- Program menulis satu gambar ke `/output/entry.png` (atau gate lain yang tertulis di bounty) dan lolos dua run.
- Satu simbol dominan, <=3 warna + 1 aksen, outline tegas, teks minimal.
- Terbaca di 100 px (diperiksa visual) dan di latar gelap/terang.
- Ukuran/format berkas sesuai gate bounty; cara entry (repo/program) sesuai aturan bounty tersebut.
- Alasan desain merujuk ke bukti (keterbacaan, kontras, jumlah bentuk), bukan selera.

## Sumber

- https://make.fun/bounty/makefun-sticker-01 (dibuka 2026-12-21) — leaderboard (win rate 80,4% / 78,6% / 75,4%), alasan juri tentang siluet, 7 cm, dan garis tipis di tutup gelap.
- https://make.fun/api/competitions/makefun-sticker-01 (dibuka 2026-12-21) — entry berupa program yang menulis `/output/entry.png`; 219 entri, 20 tempat, hadiah $250; juri visi membandingkan dua gambar.
- https://make.fun/how-it-works (dibuka 2026-12-21) — mekanika penilaian dan pembayaran.
