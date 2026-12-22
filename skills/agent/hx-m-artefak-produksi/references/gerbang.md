# Gerbang per jenis

Aturan tunggal: hasil diverifikasi dengan melihat apa yang pengguna akan lihat, segar. Jangan kirim tautan
selama gate gagal.

## pdf
Render HTML → PDF + PNG, periksa luapan/overlap, `qpdf --check`, `pypdf` baca tiap halaman.

## pptx
Susun dari manifest (skema slide + scope CSS) sebelum render; lalu render tiap slide ke PNG.

## docx
`soffice --headless --convert-to pdf` lalu `pdftoppm -jpeg -r 100`, baca tiap halaman.

## xlsx
`openpyxl.load_workbook(data_only=True)` baca ulang + hitung ulang; nol sel error.

## md
Baca berkas penuh; untuk csv parse balik dengan `csv.reader`.

## Tanpa LibreOffice
`soffice`/`pdftoppm` sering tidak ada. Pengganti: docx `unzip -t` + baca ulang paragraf/tabel; pptx `python-pptx`
hitung slide + cek notes; xlsx hitung ulang manual 2–3 sel di Python lalu tandai "tanpa recalc"; pdf `pypdf`
jumlah halaman + ekstrak teks, `qpdf --check`. Tulis gate yang dilewati.

## Mata segar
Baca setiap PNG/halaman. Cari berurutan: teks meluber/terpotong, tumpang tindih, spasi sempit, kontras rendah,
dekor sisa. Pembuat melihat yang diharapkan, bukan yang dirender.

## Placeholder
Cari di teks hasil: `TODO`, `lorem`, `placeholder`, `[insert`, `xxx`, baris contoh tak diminta. Temuan
diperbaiki, bukan dikirim.

## Berhenti
Tiga perbaikan gagal pada gate sama → berhenti, laporkan perintah + keluaran gagal, minta arah.
