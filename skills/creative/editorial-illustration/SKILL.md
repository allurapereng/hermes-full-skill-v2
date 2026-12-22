---
name: editorial-illustration
description: 'Use when drawing editorial illustrations for make.fun.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
    tags: [makefun, illustration, editorial, pil, typography, silhouette]
    triggers: [ilustrasi editorial, gambar per cerita, news-image, kartu berita bergambar]
    related_skills: [news-illustration-symbols, high-fidelity-rendering, news-image-dna]
---

# Ilustrasi Editorial (gambar per cerita, bukan teks telanjang)

## When to Use

- Membuat entri make.fun yang dinilai dari GAMBAR: `news-image-*`, poster, kartu ringkasan, sampul.
- Saat karya terasa "rapi tapi tidak menang": biasanya karena tidak ada objek yang bisa dikenali dari gambar.
- Butuh satu siluet pembeda per cerita (varian bentuk per judul, bukan ikon yang sama berulang).
- Butuh gate sebelum kirim: jumlah ikon = jumlah cerita, spill 0, kontras teks terukur.
- Bukan untuk: simbol kartu berita tunggal yang sudah ada katalognya (`news-illustration-symbols`), penajaman/16-bit (`high-fidelity-rendering`), atau desain UI/landing.

## 0. Hukum yang lahir dari lapangan (bukan teori)

Enam entri news-image kita semuanya grid headline teks: 94,13 · **96,80** · 95,94 · 94,35 · 94,44 · 93,69 (rata-rata 94,89,
12 game per entri → SE ±1–2 pp). Variasi jumlah cerita/region/ukuran huruf **tidak** menggerakkan skor.
Kriteria juri menyebut "**each story clear from its picture**" — selama tidak ada gambar per cerita, kriteria itu
kosong dan skor berhenti di pita noise. Maka: **satu cerita = satu gambar**.

## Alur kerja

1. Pilih cerita dan topik; tentukan satu siluet per cerita (pakai `varian_untuk(judul, n)`).
2. Cek kuota topik: jumlah cerita satu topik ≤ jumlah varian topik itu (maks 3 untuk topik 3 varian).
3. Susun grid editorial: masthead/tanggal, lead, kartu bergambar, briefs; skala tipe 5–6 ukuran saja.
4. Render; periksa spill, ikon hilang, headline terpotong, dan kontras.
5. Pratinjau 300 px: tanggal terbaca, siluet dikenali, headline utama terbaca.
6. Kirim: gambar ≤ batas bounty (mis. 512 KiB), dossier ≤ 1,5 MiB.

## 1b. Keunikan: varian bentuk per cerita

Dua cerita bertopik sama tidak boleh memakai siluet identik. `varian_untuk(judul, n)` memakai sha256 judul →
indeks stabil; tersedia 3 varian untuk `strike` (rudal / drone / kapal perang), `politics` (gedung / podium+bendera /
peta blok), `economy` (grafik naik / turun / batang), `climate` (badai / banjir / termometer).
Selalu panggil: `draw_ikone(d, topik, box, variasi=varian_untuk(judul, 3))`.

Jumlah cerita per topik **tidak boleh melebihi jumlah varian** topik itu. Renderer menolak halaman secara
eksplisit (`two stories of migration would print the same picture`) — jadi kalau seleksi menghasilkan 7 cerita
migrasi sementara hanya ada 1 bentuk, yang salah adalah **data**, bukan renderer: tambah varian, atau beri kuota
per topik di skrip seleksi (maks 3 untuk topik yang punya 3 varian).

## 1c. Edit gambar: pipeline terukur

`tools/edit_foto.py` (`edit()`, `metrik()`): supersample 2× → auto-level (clip 0,5%) → duotone (paper→ink, aksen di
area terang) → unsharp (1,2 · 80 · 3) → grain ≤2% hanya bila perlu → JPEG q88.
Bukti uji 26 Nov: ketajaman (variance of Laplacian) **1605,7 → 3041,1 (+89%)** pada downscale 0,5×; kontras RMS
4519 → 4967. Duotone menurunkan ketajaman (1263) karena menyatukan warna — pakai untuk kohesi, bukan untuk ketajaman.
Jangan menaikkan unsharp percent >100: halo muncul di tepi ikon dan terlihat sebagai artefak saat dinilai "craft".

## 2. Tipografi: hierarki lewat ukuran, bukan ketebalan

Skala editorial (px): **12 · 14 · 16 · 20 · 28 · 40 · 56 · 80**. Pilih 5–6 per karya.
- Tanggal/masthead = terbesar (56–64). Lead headline 32–40 (maks 3 baris). Headline grid 13–17 (maks 4 baris). Sumber 8–9.
- Heading weight 400–600, tracking negatif (−0,02em) >40px; leading 1,15 display / 1,4 body.
- Kalimat panjang → condensed/narrow; pendek → bold besar (prinsip letterpress).
- Balanced wrap: bungkus baris agar baris terlebar seminim mungkin (hindari ekor 1 kata).

## 6. Alat di VPS

- `tools/ikon_pustaka.py` — 12 ikon siluet + varian per judul (`varian_untuk`), sheet uji `--sheet`.
- `tools/palet_pustaka.py` — 6 palet bernada berita + uji kontras WCAG (`--uji`).
- `tools/edit_foto.py` — supersample/level/duotone/unsharp/grain + metrik ketajaman & kontras.
- `vision_analyze` untuk audit 300 px — **verifikasi angka dari kode/data**, karena vision pernah berhalusinasi angka.

## Perintah nyata

```bash
# dari root kerja make.fun (/root/makefun)
python3 tools/ikon_pustaka.py --sheet out/ikon-sheet.png
python3 tools/palet_pustaka.py --uji
python3 tools/edit_foto.py out/hero.png out/hero-edit.jpg 2>&1 | tail -5

# cek batas byte keluaran
stat -c '%s %n' out/hero-edit.jpg out/entry.png

# render ulang dan bandingkan hash (harus identik)
sha256sum out/entry.png; python3 build.py && sha256sum out/entry.png
```

Gate sebelum kirim (ringkas; lengkap di `references/5-gate-sebelum-kirim-ukur-jangan-kira.md`):
`spill=0`, `ink_missing=0`, jumlah bertanggal = jumlah cerita, palet ≤3 warna inti, kontras ≥4,5:1.

## Ketajaman akhir (skill `high-fidelity-rendering`)

- Sebelum ekspor: `tools/edit_foto.py` untuk supersample/unsharp, lalu ukur acutance + PSNR.
- amt=1,0 aman, 1,6 agresif; ≥2,0 halo. Teks <10 px: amt 0,6 atau lewati.
- Master 16-bit (`scripts/png16.py`) hanya untuk arsip/cetak — bukan untuk entri yang mewajibkan 8-bit.

## Jebakan

- Tujuh cerita satu topik dengan satu bentuk → renderer menolak halaman; perbaiki data/kuota, jangan matikan cek.
- Mengarang jam untuk cerita tanpa jam: ambil `pubDate`; bila tidak ada, tulis tanggal edisi (`26 Nov`).
- Judul yang mengklaim "dated" atau "N regions" harus bisa dihitung dari data, bukan diketik.
- Duotone menurunkan ketajaman; jangan dipakai bila target metrik adalah acutance.
- `unsharp percent >100` memberi halo yang dinilai sebagai artefak craft.
- Vision bisa berhalusinasi angka; selalu verifikasi angka (jumlah ikon, tanggal, kontras) dari kode/data.
- Render dua kali harus sha identik; bila berbeda ada state acak (urutan dict, waktu, random seed) di pipeline.

## Verifikasi

- Bandingkan `sha256sum` dua render berturut-turut → identik.
- Hitung jumlah ikon == jumlah cerita dari data (bukan mata), cetak hasilnya.
- Pratinjau 300 px dibuka dan diperiksa; spill/ink_missing dicetak 0.
- Uji satu masukan sengaja salah (dua cerita satu siluet) → harus gagal dengan pesan eksplisit.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://pillow.readthedocs.io/en/stable/
- https://www.w3.org/TR/css-text-4/#text-wrap
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- https://github.com/nsimona/hairline

## Indeks berkas pendukung

- `references/referensi-github.md` — Referensi yang diserap (GitHub + publik), 26 Nov 2026
- `references/1-warna-fungsional-bukan-selera-6-palet-teru.md`
- `references/3-ilustrasi-siluet-resep-gambar-kode.md`
- `references/4-tata-letak-yang-terbukti-terbaca.md`
- `references/5-gate-sebelum-kirim-ukur-jangan-kira.md`
- `references/alat-sumber-terverifikasi-7-des-2026-lihat-j.md`
