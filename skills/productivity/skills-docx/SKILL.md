---
name: skills-docx
description: 'Use when editing DOCX XML, comments, tracked changes.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [docx, ooxml, comments, tracked-changes, docx-js]
triggers:
  - "tambah komentar atau balasan di .docx"
  - "accept/reject tracked changes .docx"
  - "edit word/document.xml langsung lalu repack"
dependencies:
  - Node + paket docx (docx-js) untuk membuat dokumen baru
  - Python 3 + scripts/merge_runs.py, comment.py, accept_changes.py
  - scripts/office/validate.py, soffice.py (LibreOffice)
metadata:
  hermes:
    category: productivity
---

# DOCX: OOXML, komentar, tracked changes

Tiga jalur, pilih sesuai tugas: **buat** dengan docx-js; **edit** dokumen yang ada
dengan unpack -> ubah `word/document.xml` -> zip (docx-js tidak bisa membuka berkas
yang sudah ada); **baca** dengan `pandoc -t markdown file.docx`.

## When to use

- Menambah komentar atau balasan komentar di dokumen Word (`comment.py`, `--parent`).
- Menerima/menolak tracked changes, atau melakukan redline yang semuanya terlacak.
- Mengedit isi `.docx` di level XML lalu memvalidasi terhadap skema OOXML.
- Membuat dokumen baru dengan docx-js dan perlu menghindari footgun-nya.

Bukan untuk: membuat/membaca Word lewat helper Python siap pakai (`docx_create.py` dkk.) -> `docx`; PDF final -> `pdf`; Google Docs -> tidak didukung.

## Langkah kerja

1. **Baca** dulu: `pandoc -t markdown doc.docx` (atau `unzip`/`extractall` bila perlu XML).
2. **Unpack aman** (docx pihak luar = tidak tepercaya; `unzip` memulihkan symlink):
   `python3 -c "import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall('unpacked')" doc.docx`
3. Rapikan run pecah agar teks bisa ditemukan: `python scripts/merge_runs.py unpacked/`.
4. Edit `unpacked/word/document.xml` di tempat — **jangan** reformat/pretty-print.
5. Repack: `(cd unpacked && rm -f ../out.docx && zip -XrDy ../out.docx .)`.
   Bila dikirim lewat layanan cloud, buang entri folder: `zip -d out.docx '*/'`.
6. Validasi: `python scripts/office/validate.py out.docx --original doc.docx`
   (tambah `--author "<nama>"` bila redline: pastikan semua edit terlacak).
7. Komentar: `python scripts/comment.py unpacked/ "Teks"` dan balasan
   `... --parent 0`; atau langsung `python scripts/comment.py contract.docx "..." -o annotated.docx`.
   Setelah itu **tambahkan marker** di `word/document.xml` (`w:commentRangeStart`,
   `w:commentRangeEnd`, `w:commentReference`) agar komentar terlihat; ID otomatis
   (max existing + 1) kecuali `--id`; teks di-XML-escape otomatis (`--raw` melewati).
8. Cek visual: `python scripts/office/soffice.py --headless --convert-to pdf out.docx`
   lalu `pdftoppm -jpeg -r 100 out.pdf page` dan lihat gambarnya.

## Contoh

```bash
python scripts/comment.py unpacked/ "Batas biaya terlalu rendah"
python scripts/comment.py unpacked/ "Setuju" --parent 0
python scripts/accept_changes.py out.docx          # melalui LibreOffice
python scripts/office/validate.py out.docx --original doc.docx --author "Reviewer"
```

```javascript
// docx-js: tabel butuh columnWidths di tabel DAN width di tiap sel (DXA)
new Table({ columnWidths: [6000, 3360], width: { size: 9360, type: WidthType.DXA },
  rows: [ new TableRow({ children: [ new TableCell({ width: { size: 6000, type: WidthType.DXA }, children: [p] }) ] }) ] })
```

## Edge case

- **Halaman default A4**; US Letter: `page: { size: { width: 12240, height: 15840 } }` (DXA, 1440 = 1 inci).
- **Landscape**: kirim dimensi portrait + `orientation: PageOrientation.LANDSCAPE`; docx-js menukar lebar/tinggi sendiri.
- **Shading** pakai `ShadingType.CLEAR`, bukan `SOLID` (SOLID render hitam).
- **List**: jangan menulis `•` literal; pakai konfigurasi `numbering` + `LevelFormat.BULLET`.
- **`ImageRun` wajib `type`** (`"png"`, `"jpg"`); **`PageBreak` harus di dalam `Paragraph`**; jangan pakai `\n`.
- **TOC**: heading harus gaya built-in `HeadingLevel.*`, atau set `outlineLevel` pada gaya kustom.
- **Komentar tersimpan tapi tak tampak**: `comment.py` hanya membuat file satellite; tanpa marker `commentRangeStart/End` + `commentReference` di `document.xml`, komentar tidak muncul di Word.
- **Teks sudah ter-escape** (`&amp;`): pakai `--raw`, kalau tidak akan double-escape.
- **accept_changes.py** (LibreOffice): gagal menggabung bila paragraf terhapus diikuti paragraf kosong; `pandoc --track-changes=accept` tidak pernah menggabung.
- **Tabel sebagai garis horizontal**: jangan; pakai border bawah paragraf.
- Berkas dengan entri folder di ZIP pernah ditolak Word via cloud co-editing -> `zip -d out.docx '*/'`.

## Guardrail

- Jangan memakai `unzip` untuk docx dari pihak lain (symlink); `extractall` lalu `zip -XrDy`.
- Jangan mengubah XML dengan pretty-print/editor yang mereformat; bisa merusak dokumen.
- Jangan menandai edit sebagai "accepted" tanpa `--author` yang sesuai saat redline; campur edit tak terlacak = lolos QA palsu.
- Jangan menyerahkan docx yang belum lolos `validate.py`; perbaiki dulu (`--auto-repair` bila perlu).
- Jangan klaim tampilan benar tanpa melihat PDF/PNG hasil konversi.

## Kriteria selesai

- `validate.py` lolos (dengan `--original` bila ada berkas asli; `--author` bila redline).
- PDF/PNG hasil konversi sudah dilihat; komentar/redline tampak di halaman yang benar.
- `document.xml` tetap valid; hasil repack bisa dibuka Word (atau lolos validator).
- Jumlah komentar/balasan dan author yang dipakai dilaporkan.

## Sumber

- https://raw.githubusercontent.com/anthropics/skills/main/skills/docx/SKILL.md (dibuka 2026-12-21) — tiga jalur (docx-js/unpack-edit-zip/pandoc), footgun tabel, A4, landscape, TOC, comment.py `--parent`.
- https://raw.githubusercontent.com/anthropics/skills/main/skills/docx/scripts/comment.py (dibuka 2026-12-21) — marker wajib di document.xml, ID otomatis `--id`, escaping teks + `--raw`.
- https://github.com/anthropics/skills/blob/main/skills/docx/scripts/accept_changes.py (terlihat di hasil pencarian, 2026-12-21).
