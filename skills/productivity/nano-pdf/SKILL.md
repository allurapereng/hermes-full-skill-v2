---
name: nano-pdf
description: 'Use when editing PDF pages with nano-pdf prompts.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [pdf, slides, gemini, cli, ocr]
triggers:
  - "edit halaman PDF pakai bahasa natural"
  - "nano-pdf edit atau nano-pdf add"
  - "ganti teks atau judul di slide PDF"
dependencies:
  - nano-pdf (pip install nano-pdf), Python 3.10+
  - poppler-utils (pdftoppm) dan tesseract-ocr
  - "GEMINI_API_KEY dengan billing aktif (Gemini 3 Pro Image)"
metadata:
  hermes:
    category: productivity
---

# nano-pdf

CLI yang mengedit halaman PDF lewat prompt bahasa natural. Alurnya: halaman dirender
jadi gambar (Poppler) -> Gemini 3 Pro Image mengedit gambar -> Tesseract melakukan
OCR re-hydration agar lapisan teks tetap bisa di-search -> halaman asli ditukar di
dokumen, struktur PDF dipertahankan. Output ditulis ke berkas baru
(`edited_<nama>.pdf`), bukan menimpa input.

## When to use

- User minta mengganti teks/judul/tanggal/typo pada halaman PDF yang sudah ada, dengan instruksi kalimat ("ganti judul jadi ...").
- User minta menambah slide baru ke deck PDF yang gayanya harus ikut deck (`add`).
- Memperbaiki beberapa halaman sekaligus dengan daftar prompt per halaman.

Bukan untuk: merge/split/watermark/form/encrypt atau membuat PDF dari nol -> pakai `pdf`; mengambil teks dari scan image-only -> pakai `ocr-and-documents`; mengedit teks secara struktural tanpa AI (mahal/rugi) -> `pdf`.

## Langkah kerja

1. Cek prasyarat sebelum jalan: `which pdftoppm tesseract`, `echo ${GEMINI_API_KEY:+ada}`,
   `nano-pdf --help`. Kunci free-tier akan gagal di tahap generate.
2. Hitung halaman: `pdfinfo deck.pdf | grep Pages`. Nomori halaman dari 1.
3. Edit satu halaman: `nano-pdf edit deck.pdf 2 "Change the title to 'Q3 Results'"`.
4. Edit banyak halaman: argumen `halaman prompt` harus berpasangan (jumlah genap).
5. Tambah slide: `nano-pdf add deck.pdf 5 "Summary slide ..."`; `after_page=0` berarti paling depan.
6. Verifikasi: `pdfinfo out.pdf | grep Pages` (edit = sama, add = +1), lalu
   `pdftotext -f <hal> -l <hal> out.pdf -` dan cek teks barunya benar-benar ada.

## Contoh

```bash
# satu halaman
nano-pdf edit deck.pdf 1 "Change the title to 'Q3 Results' and fix the typo in the subtitle"

# banyak halaman dalam satu perintah (pasangan genap)
nano-pdf edit deck.pdf 3 "Fix the typo 'recieve' to 'receive'" \
  7 "Change 'Q4 2024' to 'Q1 2025'"

# slide baru di akhir deck
nano-pdf add deck.pdf $(pdfinfo deck.pdf | awk '/Pages/{print $2}') "Closing slide with contact"

# set resolusi lebih murah/cepat, dan output eksplisit
nano-pdf edit report.pdf 3 "Update the date to February 2026" --resolution 2K --output report-feb.pdf
```

## Edge case

- **Halaman di luar rentang** ditolak validasi; semua nomor 1-indexed (bukan 0-indexed; hanya `after_page` pada `add` yang memakai 0 = awal).
- **Dua prompt untuk halaman yang sama** digabung otomatis dengan pemisah `ALSO:`; satu halaman tetap diproses sekali.
- **Kunci free tier** -> `PAID API key required`. Harus billing aktif di Google Cloud.
- **OCR tidak sempurna** untuk font bergaya/teks sangat kecil; cek dengan `pdftotext`, dan untuk teks penting jangan andalkan edit ini.
- **`edit` default tanpa konteks dokumen**; kalau perubahan harus konsisten dengan seluruh deck, tambah `--use-context` (atau `--style-refs 2,3`).
- **Biaya/waktu**: 4K default paling lambat; 2K/1K lebih cepat. Batch banyak halaman = banyak panggilan gambar.
- **Output default** `edited_<nama>.pdf`; kalau perlu nama lain, pakai `--output`.

## Guardrail

- Jangan menimpa berkas input; biarkan output di nama baru dan laporkan path-nya.
- Jangan pakai nano-pdf untuk merge/split/form/watermark/encrypt — itu ranah `pdf`.
- Jangan klaim hasil visual benar tanpa melihat: render halaman hasil
  (`pdftoppm -f N -l N -png out.pdf /tmp/hal`) lalu periksa gambarnya.
- Sebut jumlah halaman yang diedit dan perkiraan biaya panggilan sebelum batch besar.

## Kriteria selesai

- Berkas output ada; `pdfinfo` menunjukkan jumlah halaman sesuai (edit: sama, add: +1).
- `pdftotext` pada halaman yang diedit memuat teks baru yang diminta.
- Halaman hasil sudah dilihat (atau alasannya dicatat jika tidak bisa dirender).
- Path output + daftar halaman yang berubah dilaporkan ke user.

## Sumber

- https://github.com/gavrielc/Nano-PDF (dibuka 2026-12-21) — README: Gemini 3 Pro Image, kebutuhan Poppler/Tesseract, `add`, `--style-refs`, `--resolution`, `--output`, syarat paid tier.
- https://deepwiki.com/gavrielc/Nano-PDF/3.2-add-command (dibuka 2026-12-21) — semantik `after_page`, default context ON untuk `add`, style ref otomatis halaman 1.
