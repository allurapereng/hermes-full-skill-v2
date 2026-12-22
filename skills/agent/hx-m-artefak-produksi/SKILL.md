---
name: hx-m-artefak-produksi
description: 'Use when bikin artefak: pilih pdf/xlsx/docx/pptx.'
vendor: skillforge
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
  hermes_meta:
    kind: router
supersedes: [artifact-document, artifact-markdown, artifact-pdf, artifact-presentation, artifact-spreadsheet, artifact-testing]
---

# Artefak produksi (satu pintu, enam jenis)

Pola sama semua jenis: sumber editable disimpan di `.src/`, biner dibangun ulang dari sumber, gerbang dijalankan,
hasil dibaca segar sebelum tautan dikirim.

## When to use

- Membuat berkas kantor: laporan PDF, anggaran XLSX, deck PPTX, surat DOCX, atau catatan MD.
- Diminta "buat dokumen / PDF / deck / workbook / markdown" dari bahan yang sudah ada.
- Mengubah artefak ada: revisi teks, formula, edit slide, isi form PDF, bersihkan sisa scaffolding.
- Perlu memilih jenis artefak yang benar dulu sebelum memanggil mesin spesifik (`xlsx`, `docx`, `pptx`, `reportlab-security-pdf`).

Bukan untuk: halaman web (`web-build-ship`) atau diagram (`excalidraw`); untuk tugas satu jenis yang jelas, mesin
spesifik (`xlsx`/`docx`/`pptx`) lebih tajam — router ini berstatus **INDEKS** (lihat `verification.md`).

## Pilih jenis

| Permintaan | Jenis | Sumber disimpan | Gerbang |
|---|---|---|---|
| dokumen Word .docx | docx | `python-docx` + `.src/gen.py` | `references/gerbang.md#docx` |
| PDF tetap, form, gabung/potong | pdf | HTML + print CSS di `.src/` | `references/gerbang.md#pdf` |
| deck presentasi | pptx | HTML per slide + `deck.json` | `references/gerbang.md#pptx` |
| workbook, data tabular | xlsx | `openpyxl` + `.src/gen.py` | `references/gerbang.md#xlsx` |
| berkas teks .md | md | berkas itu sendiri | `references/gerbang.md#md` |

Rincian per jenis di `references/jenis.md#<jenis>`. Dua jenis dalam satu permintaan dikerjakan berurutan, gate
masing-masing.

## Prasyarat

- `python3 -c "import docx, openpyxl, pptx, reportlab, pypdf"`; pasang yang kurang dengan `pip3 install`.
- Cek alat gate: `command -v soffice pdftoppm qpdf unzip`. Tanpa LibreOffice pakai pengganti
  `references/gerbang.md#tanpa-libreoffice` dan catat gate yang dilewati.
- Folder kerja berisi `.src/`; biner tidak disunting tangan.

## Prosedur

1. Pilih jenis; baca `references/jenis.md#<jenis>` + `references/gerbang.md#<jenis>` penuh.
2. Tulis sumber di `.src/` dari bahan yang ada. Nilai tak diketahui = sel kosong atau pertanyaan.
3. Bangun biner dari sumber, jalankan gerbang sampai lulus.
4. Gagal tiga kali pada gate sama → berhenti, laporkan perintah + keluaran, minta arah.
5. Baca hasil segar (PNG/halaman), cek luapan/tumpang tindih/spasi/kontras/dekor sisa; pindai `TODO`, `lorem`,
   `[insert`, `xxx`, baris contoh tak diminta.
6. Simpan bukti: perintah, exit, ukuran, jumlah halaman/sheet/baris, satu tangkapan.

## Perintah nyata (gate per jenis)

```bash
python3 -c "import docx, openpyxl, pptx, reportlab, pypdf; print('libs ok')"
command -v soffice pdftoppm qpdf unzip

# docx -> pdf -> png (butuh LibreOffice)
soffice --headless --convert-to pdf --outdir .out laporan.docx
pdftoppm -jpeg -r 100 .out/laporan.pdf .out/page
unzip -t laporan.docx | tail -1

# pdf: cek struktur + hitung halaman + baca teks
qpdf --check laporan.pdf
python3 -c "from pypdf import PdfReader; r=PdfReader('laporan.pdf'); print(len(r.pages)); print(r.pages[0].extract_text()[:200])"

# xlsx: baca ulang nilai hasil + cari sel error
python3 -c "from openpyxl import load_workbook; w=load_workbook('anggaran.xlsx', data_only=True); s=w.active; print(s.title, s.max_row, s.max_column); print([c.value for c in s[2]])"

# pptx: hitung slide + baca notes
python3 -c "from pptx import Presentation; p=Presentation('deck.pptx'); print(len(p.slides)); print(p.slides[0].notes_slide.notes_text_frame.text[:100])"
```

## Kriteria selesai

- Biner >0 dan terbaca ulang oleh pustaka pembacanya.
- Gerbang exit 0 (xlsx: baca JSON `errors_found`, bukan exit code).
- Jumlah halaman/sheet/baris cocok dengan permintaan; placeholder scan bersih.
- Tidak ada tautan dikirim selama gate gagal.

## Jebakan

- Menyunting biner → revisi berikut menimpa; regenerasi dari `.src/`.
- xlsx diisi hasil Python, bukan formula; recalc lolos tetapi model mati.
- Sumber HTML "terlihat benar" tetapi meluber saat dirender.
- Gate dianggap lulus padahal `soffice` tidak ada.
- `recalc` exit 0 walau ada error formula; hanya JSON menentukan.
- `pdftoppm` tanpa `-r` menghasilkan PNG besar; pakai `-r 100` agar cepat dibaca.
- docx/pptx yang di-`unzip -t` OK belum tentu terbuka di Word — cek paragraf/slide lewat pustaka.
- Jangan menyalin klaim `verification.md` sebagai "router ini mengalahkan mesin"; statusnya INDEKS.

## Verifikasi

- Bangkitkan PDF kecil (reportlab) + XLSX kecil (openpyxl, satu formula): `wc -c` >0, jumlah halaman lewat
  `pypdf`, sheet + nilai formula lewat `load_workbook`.
- Ulangi satu gate dengan masukan salah (`=1/0`) dan pastikan terdeteksi.
- Tiap baris `parity.csv` punya tujuan di badan atau `references/`.
- Catat library/alat yang tidak tersedia dan gate yang dilewati; jangan klaim lulus untuk gate yang tak dijalankan.

## Sumber

- https://python-docx.readthedocs.io/en/latest/
- https://openpyxl.readthedocs.io/en/stable/
- https://python-pptx.readthedocs.io/en/latest/

## Rujukan

- `references/jenis.md` — struktur, properti wajib, jebakan per jenis.
- `references/gerbang.md` — gate per jenis, pengganti tanpa LibreOffice, aturan berhenti.
- `provenance.md` — 6 sumber, SHA, manifest arsip.
