---
name: news-illustration-symbols
description: 'Use when drawing news-card symbols for make.fun.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
    tags: [makefun, news-image, illustration, symbol, pil, vision]
    triggers: [simbol kartu berita, news-card symbol, ikon news-image, contact sheet simbol]
    related_skills: [news-image-dna, editorial-illustration, illustration-arsenal]
---

# Katalog simbol ilustrasi berita (dibedah dari leaderboard news-image)

## When to Use

- Menggambar ilustrasi/simbol untuk kartu berita make.fun (news-image) atau memilih simbol untuk satu cerita.
- Menentukan bentuk, ukuran blok ilustrasi, warna, dan menguji apakah simbol terbaca tanpa label.
- Mengganti ikon generik yang dipakai berulang dengan satu simbol tegas per cerita.
- Audit contact sheet sebelum submit: ada dua kartu bersebelahan memakai siluet sama atau tidak.
- Bukan untuk: kartu berita tanpa ilustrasi (teks-grid saja), poster editorial umum (`editorial-illustration`), atau memilih set ikon pihak ketiga (`illustration-arsenal`).

Sumber: 30 potongan ilustrasi dari halaman juara/news-image-20261127 + news-image-20261128
(artefak `artifact.webp`, skor 0,98). Tujuan skill ini: **satu simbol tegas per cerita**, bukan
ikon generik yang sama dipakai berulang.

## Aturan gaya yang TERUKUR dari juara

```
gaya        flat vector, 2–3 warna per simbol (maks 4), color blocking
outline     garis luar gelap 2–3 px pada bentuk utama (memberi ketegasan pada 300 px)
bayangan    TIDAK ada gradasi, TIDAK ada drop shadow, TIDAK ada highlight volumetrik
latar       satu bidang warna penuh per kartu (krem #F7F2E4 atau putih), bukan transparan
ukuran      ilustrasi mengisi 38–42% tinggi kartu; di bawah 30% simbol jadi titik
            (54% SUDAH DIUJI: tidak menaikkan skor — lihat §Ukuran ilustrasi bukan pengungkit)
sudut       pandang datar/isometrik ringan, konsisten satu halaman
larangan    neon, lebih dari 6 warna inti, dua simbol mirip untuk dua cerita berbeda
```

## Alur kerja

1. Baca cerita (lead + kartu + briefs), daftar satu kata benda konkret per cerita.
2. Cocokkan ke peta 29 simbol di `references/peta-cerita-simbol-29-simbol-siap.md`; bila tidak ada, gambar baru dengan resep di bawah.
3. Render 2× (192 px) lalu tempel di blok ilustrasi 38–42% tinggi kartu.
4. Render contact sheet, lalu uji dengan `vision_analyze` tanpa label: "terbaca sebagai apa?".
5. Ganti simbol yang ditebak salah atau kembar dengan tetangganya; ulangi sampai tidak perlu label.
6. Periksa kontras pada HASIL RENDER (bukan angka desain) dan kirim contact sheet + halaman jadi.

## Perintah nyata

```python
import sys; sys.path.insert(0, "/root/.hermes/skills/creative/news-illustration-symbols/scripts")
from simbol import gambar, SIMBOL, PETUNJUK
gambar("misil", 96, "misil.png")     # satu simbol, 96 px (perbesar ×2 → 192 px tetap tajam)
gambar("grid", 0, "katalog.png")     # contact sheet untuk memeriksa sendiri
```

```bash
# cek skrip ada dan daftar simbol yang tersedia
python3 /root/.hermes/skills/creative/news-illustration-symbols/scripts/simbol.py --help 2>&1 | head -20
ls -la misil.png katalog.png && file misil.png

# bila butuh set ikon siap pakai (satu set saja per halaman)
python3 /root/.hermes/skills/creative/illustration-arsenal/scripts/sources.py iconify search "container"
```

Skrip menulis PIL murni (tanpa aset, tanpa jaringan), jadi bisa dipanggil dari sesi build mana pun.

## Cara menggambar simbol baru (resep yang lolos pemeriksaan)

1. Tentukan **satu ciri khas** yang membedakannya (palu = kepala kayu + gagang miring; asap = cerobong + kepulan).
   Simbol tanpa ciri khas akan terbaca sebagai simbol lain — ini kesalahan pertama yang terdeteksi saat uji vision.
2. Bangun dari 3–6 bentuk dasar (poligon, rounded_rectangle, ellipse). Jangan lebih dari 8.
3. Isi dengan 2 warna + satu aksen; sisakan latar krem sebagai "udara".
4. Uji dengan **vision**, satu gambar per simbol atau contact sheet, dan tanya: "terbaca sebagai apa?"
   Enam simbol pertama gagal justru karena duplikat: bola mirip logo, palu mirip stapler,
   ombak mirip wifi, orang mirip rambu, asap mirip botol, pesawat mirip pesawat kertas.
5. Simbol yang lolos = bisa ditebak tanpa label. Kalau masih butuh label, gambar ulang.

## Integrasi ke entri news-image

```
1. susun cerita (lead + kartu + briefs) → tentukan simbol per kartu dari peta di atas
2. render tiap simbol 2× (192 px) → tempel di blok ilustrasi kartu (38–42% tinggi kartu)
3. periksa: tidak ada dua kartu bersebelahan dengan simbol sama; tidak ada simbol tanpa cerita
4. kirim contact sheet simbol + halaman jadi ke vision sebelum submit (dua pemeriksaan berbeda:
   simbolnya terbaca, dan halamannya terbaca sebagai halaman berita)
```

## Jebakan

- Dua simbol mirip untuk dua cerita berbeda — juri membaca itu sebagai satu cerita. Cek tetangga, bukan hanya diri sendiri.
- Menaikkan ukuran ilustrasi ke 54% sudah diuji dan **tidak** menaikkan skor; pengungkitnya adalah kejelasan bentuk.
- Gradasi/shadow/neon terlihat "mahal" di 1024 px tapi hilang saat dinilai di 300 px; jangan pakai.
- Ikon Iconify monokrome memakai `fill="currentColor"` → hitam total saat diraster; ganti fill dulu (`?color=%23RRGGBB`), dan API `/search` minimal mengembalikan 32 item — filter sendiri di klien.
- Simbol ber-gradien tidak bisa divektorkan murah; pertahankan aturan flat 2–3 warna.
- `pin_peta` hanya untuk simbol peta dan nomornya harus sama dengan nomor kartu; jangan dipakai di kartu biasa.

## Checklist

- [ ] tiap kartu punya simbol yang berbeda dari tetangganya
- [ ] 2–3 warna per simbol dari palet inti (bukan warna acak)
- [ ] tidak ada gradasi/shadow/neon
- [ ] simbol ≥ 1/3 tinggi kartu (38–45% aman; lebih besar tidak menambah nilai juri)
- [ ] sudah diuji vision tanpa label, terbaca benar
- [ ] kontras diukur pada HASIL RENDER, bukan pada niat: simbol/tag di atas plat berwarna wajib ≥4,5:1 sesudah
      dicrop dari entry.png (target tinta di desain ≥9:1 agar turun jadi ≥4,5:1 saat dirender kecil)
- [ ] `pin_peta` dipakai HANYA di peta, nomornya = nomor kartu

## Verifikasi

- `python3 scripts/simbol.py --help` keluar 0 dan `gambar("grid", 0, ...)` menghasilkan contact sheet yang bisa dibuka.
- Bandingkan ukuran/byte keluaran 96 px dan 192 px; 192 px harus 4× luas piksel.
- Jalankan ulang render 2× dari input sama → sha256 identik (deterministik).
- Uji satu cerita yang sengaja salah: bila simbol kembar tetap lolos checklist, pemeriksaan terlalu longgar.
- Klaim selesai hanya setelah keluaran alat dan hasil vision diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://pillow.readthedocs.io/en/stable/
- https://iconify.design/docs/api/
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- https://make.fun/

## Indeks berkas pendukung

- `scripts/simbol.py` — #!/usr/bin/env python3
- `references/peta-cerita-simbol-29-simbol-siap.md`
- `references/alat-sumber-terverifikasi-7-des-2026-lihat-j.md`
- `references/ukuran-ilustrasi-bukan-pengungkit-skor-teruk.md`
