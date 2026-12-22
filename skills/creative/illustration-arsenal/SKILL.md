---
name: illustration-arsenal
description: "Use when sourcing, generating, or vectorizing art."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- illustration
- icons
- svg
- vectorize
triggers:
- butuh ilustrasi atau ikon untuk artikel, poster, kartu
- PNG/JPEG perlu jadi SVG tajam
- butuh set ikon konsisten atau ilustrasi flat-3D
dependencies:
- python3 + vtracer/potracer
- scripts/sources.py dan scripts/vectorize.py
metadata:
  hermes:
    category: creative
---

# Illustration Arsenal — sumber gratis, vektorisasi, resep gaya (VPS tanpa GPU)

Amunisi ilustrasi untuk VPS tanpa GPU: ambil aset jadi (Iconify/OpenMoji/unDraw/SVGRepo),
buat ilustrasi orisinal bergaya flat-3D (Wiro/Leonardo), lalu jadikan **SVG asli** dengan
`vtracer`. Semua angka di bawah = hasil uji nyata di VPS ini, 7 Des 2026.

## When to Use

- Butuh ilustrasi/ikon untuk artikel, poster, kartu berita, sampul — tanpa GPU.
- Butuh **SVG tajam** dari PNG/JPEG yang sudah ada (vektorisasi).
- Butuh **set ikon konsisten** satu gaya (berita, UI, katalog simbol).
- Butuh ilustrasi bergaya 3D yang tetap rapi, terukur, dan murah.
- Ingin memilih lisensi & sumber aset yang aman dipakai komersial.

- Bukan untuk: melukis ilustrasi vektor tangan (pakai `concept-diagrams`/editor), membuat animasi atau video (pakai `ascii-video`/skill animasi), mengedit foto (pakai `image-edit-arsenal`), atau menggambar bagan arsitektur teknis (`architecture-diagram`); untuk foto bertekstur penuh yang tidak layak divektorkan, pakai foto langsung.

## Alat & sumber terverifikasi (diuji dengan curl dari VPS ini)

| Sumber | Cara pakai | Uji nyata | Lisensi |
|---|---|---|---|
| Iconify (API) | `sources.py iconify search/get` | 289 set, `mdi/rocket.svg` 382 B | per-set (MIT/Apache) |
| OpenMoji | `sources.py openmoji 1F680 x.svg` | 4498 B | CC BY-SA 4.0 (atribusi) |
| unDraw | `sources.py undraw search/get` | SVG 15,9 KiB | bebas, tanpa atribusi |
| SVGRepo | `sources.py svgrepo 207200/pattern x.svg` | 9055 B | per-ikon |
| vtracer (pip) | `vectorize.py in.png out.svg` | terpasang py3.14 | MIT |
| potracer (pip) | `vectorize.py ... --binary` | 137 path dari 1 PNG | GPL/PSF-style |
| Wiro/Seedream 5.5 | `wiro_image.py gen` | $0.028 · 19 s | berbayar (kita punya) |
| Recraft API | pembanding | vector $0.08 · vectorize $0.01 | berbayar |

Detail + angka lengkap: `references/free-sources-license.md`.

## Prosedur bernomor

1. **Pilih jalur**: (a) aset jadi siap pakai, (b) ilustrasi orisinal → generate, (c) PNG/JPEG
   yang ada → vektorkan. Jangan generate kalau aset jadi cukup.
2. **Ikon** → `sources.py iconify search "…"` lalu `get`; emoji warna → `openmoji`.
   Pakai SATU set untuk seluruh halaman.
3. **Ilustrasi orang/adegan** → `sources.py undraw search "…"` → ambil URL `media` apa
   adanya → `get`. Recolor ke palet halaman.
4. **Ilustrasi orisinal gaya flat-3D** → prompt Wiro dengan "solid colors, minimal gradients,
   plain white background, no text" (resep §1 di `references/recipes.md`).
5. **Vektorkan hasil** → `vectorize.py illo.png illo.svg --colors 16` (flat) atau
   `--binary` (line-art). Ukur: harus ≤15% ukuran PNG.
6. **Konsistensi palet** → ganti `fill`/`stroke` ke palet inti; satu aksen per halaman.
7. **Gerbang mutu** (bawah). Kalau lolos, lipat ke halaman/poster/kartu.

## Gerbang mutu berangka (ukur, jangan kira)

- [ ] ilustrasi flat → SVG **≤15%** ukuran PNG, **path ≤1500**, **warna ≤16** (uji: 12% / 1466 / 16).
- [ ] screenshot/foto TIDAK divektorkan bila hasil >100% (uji: 373% → pakai `--colors`/`--binary`).
- [ ] ikon: `viewBox="0 0 24 24"` (Iconify) atau 72 (OpenMoji); `currentColor` diganti bila perlu warna.
- [ ] tidak ada teks di dalam SVG ikon; jumlah ikon == jumlah slot; tidak ada simbol kembar.
- [ ] palet inti **≤5 warna**; kontras teks/ikon pada HASIL RENDER ≥4,5:1.
- [ ] raster-ulang SVG ke PNG 300 px lalu cek dengan `vision` sekali sebelum kirim.

## Pitfall (GEJALA + OBAT)

- **GEJALA**: SVG hasil vektorisasi 3–4× lebih besar dari PNG (uji: 373%).
  **OBAT**: sumber bergradien/foto → `vectorize.py --colors 8..16` atau `--binary`;
  jangan vektorkan foto penuh.
- **GEJALA**: vtracer "default" mengeluarkan 900+ warna acak (946 warna).
  **OBAT**: set `max_colors` (8–16) sebelum vektorkan.
- **GEJALA**: vtracer preset `poster`/`photo` membengkak (4229 path).
  **OBAT**: hindari preset itu untuk aset web; pakai `mode=polygon, hierarchical=cutout`.
- **GEJALA**: `iconify search --limit 5` mengembalikan 32 hasil.
  **OBAT**: API limit minimum 32; filter sendiri di sisi klien.
- **GEJALA**: URL unDraw dari slug → 404. **OBAT**: pakai `media` dari `api/search` verbatim.
- **GEJALA**: `svgrepo.com/show/<id>/<slug>` → 404. **OBAT**: pakai `/download/<id>/<slug>.svg`.
- **GEJALA**: ikon Iconify tampil hitam total di PNG. **OBAT**: monokrome `currentColor`;
  tambah `?color=%23RRGGBB` atau ganti `fill`.
- **GEJALA**: hasil vektorisasi punya warna acak di luar palet. **OBAT**: `--colors 8..16` lalu remap `fill` ke palet inti.

## Perintah teruji

```bash
S=/root/.hermes/skills/creative/illustration-arsenal/scripts
python3 $S/vectorize.py illo.png illo.svg --colors 16      # PNG -> SVG 12%, 1466 path, 0,5s
python3 $S/vectorize.py line.png line.svg --binary         # line-art -> 19%, 137 path
python3 $S/sources.py iconify search "container"           # daftar ikon (>=32 hasil)
python3 $S/sources.py undraw search "team"                 # -> URL media, unduh verbatim
python3 $S/sources.py openmoji 1F680 rocket.svg            # emoji SVG warna (CC BY-SA)
```

## Indeks berkas pendukung

- `references/free-sources-license.md` — sumber gratis + status uji + harga API berbayar
- `references/recipes.md` — resep flat-3D, editorial, ikon set, vektorisasi, palet
- `scripts/vectorize.py` — raster → SVG + metrik (ukuran, path, warna, waktu)
- `scripts/sources.py` — pengambil aset Iconify/OpenMoji/unDraw/SVGRepo (stdlib)

## Guardrail

- Jangan pernah memakai aset berlisensi tidak jelas untuk komersial; catat lisensi per ikon/set.
- Jangan vektorkan foto bertekstur penuh yang hasilnya >100% ukuran PNG; pakai foto langsung.
- Jangan mencampur lebih dari satu set ikon dalam satu halaman.
- Jangan menyebut ilustrasi sebagai karya orisinal bila berasal dari Iconify/unDraw/SVGRepo; sebut sumbernya.

## Kriteria selesai

- [ ] Setiap aset lolos gerbang mutu berangka (≤15% ukuran, ≤1500 path, ≤16 warna untuk flat).
- [ ] Palet inti ≤5 warna, kontras ≥4,5:1 pada hasil render.
- [ ] Lisensi tiap aset tercatat atau diketahui.
- [ ] SVG dirender ulang ke PNG 300 px dan diperiksa sekali dengan `vision`.
- [ ] Perintah di atas dijalankan nyata dan keluarannya diperiksa, bukan diasumsikan.

## Sumber

- https://iconify.design/docs/api/
- https://openmoji.org/
- https://undraw.co/
- https://github.com/visioncortex/vtracer
