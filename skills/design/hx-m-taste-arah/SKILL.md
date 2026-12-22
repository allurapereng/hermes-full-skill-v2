---
name: hx-m-taste-arah
description: 'Use when arah Taste: poster, foto, maskot, index, logo.'
vendor: skillforge
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: design
  hermes_meta:
    kind: router
supersedes: [taste-style-character, taste-style-index, taste-style-objects, taste-style-operations, taste-style-photographic, taste-style-print, taste-style-signal, taste-style-space, taste-style-type, taste-style-workspace]
---

# Arah desain Taste (satu pintu, sepuluh arah)

Satu arah dipilih lebih dulu, baru digambar. Aturan sama di semua arah: satu keputusan pengunjung, komposisi
nyata (bukan dekor), ponsel diuji sebelum klaim selesai.

## When to use

- Membuat halaman/poster/deck yang mengandalkan taste visual dan arahnya belum ditetapkan.
- Arah sudah ada (tipografi, foto, cetak) tetapi butuh aturan komposisi + perintah alatnya.
- Merapikan karya generik: figur, grid index, panel kerja tanpa hierarki.

Bukan untuk: artefak dokumen/lembar kerja (`hx-m-artefak-produksi`) atau memilih palet saja (`design/*`).

## Pilih arah

| Tanda awal | Arah | Berkas |
|---|---|---|
| maskot, ilustrasi, pose, gerak | character | `references/arah.md#character` · `references/alat.md#character` |
| portofolio, arsip karya, daftar | index | `references/arah.md#index` |
| produk, still life, sudut barang | objects | `references/arah.md#objects` |
| dashboard, antrean, laporan angka | operations | `references/arah.md#operations` · `references/alat.md#operations` |
| foto orang, film, crop ponsel | photographic | `references/arah.md#photographic` · `references/alat.md#photographic` |
| poster cetak, dua tinta, lipat | print | `references/arah.md#print` · `references/alat.md#print` |
| audio, data hidup, gradien | signal | `references/arah.md#signal` · `references/alat.md#signal` |
| arsitektur, venue, rute | space | `references/arah.md#space` · `references/alat.md#space` |
| tipografi jadi struktur, logotype | type | `references/arah.md#type` · `references/alat.md#type` |
| editor, panel kerja, inspector | workspace | `references/arah.md#workspace` |

Ragu: pilih arah yang paling dekat dengan bukti yang sudah ada (foto, angka, karya asli). Satu berkas satu
arah; arah kedua masuk bagian lain halaman, tidak dicampur.

## Prasyarat

- `node --version` ≥20; `node "<skill>/scripts/<x>.mjs" --help` keluar 0 sebelum dipakai.
- Skrip arah hidup di folder pemasangan Taste (`<skill>`), bukan di folder router ini; cari dulu:
  `find /root -maxdepth 5 -name "mascot.mjs" 2>/dev/null | head`.
- Bahan nyata ada (foto, angka, judul). Tanpa bahan hasil hanya dekor.
- Uji 320px + zoom 200% disiapkan.

## Perintah

```bash
node --version                       # harus ≥ 20
node "<skill>/scripts/poster.mjs" "Judul" --image object.webp --alt "deskripsi"
node "<skill>/scripts/sign.mjs" "Nama"              # proof.html lebar + sempit
node "<skill>/scripts/gradient.mjs" "#f4f1ea,#c9d6c2,#22301f" --shape prism --at mid-left
node "<skill>/scripts/aperture.mjs" room.webp --mode light --fill hull
```

Semua flag wajib ada di `references/alat.md`; `--help` dulu, baru jalankan. Keluaran diperiksa
(`proof.html`, `pairs.jpg`, PNG) — bukan diasumsikan dari exit 0.

## Prosedur

1. Pilih satu arah, baca bagiannya di `references/arah.md` penuh sebelum menggambar.
2. Tetapkan satu keputusan pengunjung; tulis di berkas kerja.
3. `--help` lalu jalankan skrip arah dengan bahan nyata (`references/alat.md`).
4. Periksa keluaran alat (proof.html, pairs.jpg, PNG), bukan asumsi skrip berhasil.
5. Uji 320px, zoom 200%, satu masukan salah (nama panjang/kosong, angka nol) sesuai daftar uji arah.
6. Simpan bukti: perintah, exit, tangkapan hasil, catatan perubahan.

## Kriteria selesai

- Satu arah tertulis dan hanya satu; bagian lain tidak mencampur aturan arah lain.
- Hasil diperiksa mata (render segar), bukan hanya exit 0.
- 320px + zoom lulus: tak ada teks tertimpa/terpotong, kontrol hilang.
- Masukan salah memberi status berbeda, bukan halaman rusak diam-diam.

## Jebakan

- Dua arah dicampur → hierarki hilang. Skrip tanpa `--help` → flag salah dianggap sukses.
- Foto direntangkan atau satu foto diputar untuk sudut kedua. Rate dari total, bukan count terfilter.
- Klaim selesai dari exit code tanpa membuka proof.

## Verifikasi

- Render satu contoh SVG/HTML, ukur (`wc -c`), pastikan >0 dan bisa dirender.
- Ganti arah pada bahan sama; tabel harus menunjuk berkas lain. Tiap baris `parity.csv` punya tujuan.

## Rujukan

Kembar yang sudah digabung:
`lama-taste-frontend.md`, `lama-taste-image-direction.md`, `lama-taste-data-picture.md`, `lama-taste-illustrate.md`, `lama-taste-brand-mark.md`, `lama-taste-copywriting.md`, `lama-taste-mascot.md`

## Rujukan asli

- `references/arah.md` — aturan komposisi 10 arah.
- `references/alat.md` — perintah skrip + flag wajib.
- `provenance.md` — 10 sumber, SHA, manifest arsip (tidak dibundel di skill ini; cek manifest arsip).

## Sumber

- https://www.w3.org/WAI/WCAG22/quickref/ — kontras, fokus, dan target sentuh untuk semua arah.
- https://www.nngroup.com/articles/visual-hierarchy-ux-definition/ — hierarki lewat ukuran, warna, posisi.
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/aspect-ratio — crop/rasio gambar tanpa distorsi.
