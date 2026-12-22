# Per jenis

## docx
Generator `python-docx` di `.src/gen.py`; biner dibangun ulang. `core_properties.title` non-kosong, nama berkas +
judul terbaca. Struktur nyata: numbering asli (bukan karakter bullet), heading style untuk daftar isi, border
bawah paragraf untuk garis, paragraf terpisah alih-alih newline dalam run. Edit: tracked change/komentar lewat
`xml`; baca isi `Document(p)`; .doc lama → `soffice --convert-to docx`.

## pdf
HTML + print CSS di `.src/`; biner diregenerasi. A4, margin 18mm, nomor halaman footer, `@page` untuk ukuran.
PDF lama: `pypdf` baca/gabung/potong, ekstrak teks, isi form dari `get_fields`, jangan menambah field. Chart:
satu pesan per gambar, label sumbu + satuan, sumber di bawah.

## pptx
HTML per slide + `deck.css` + `deck.json`, id tidak renumber. Sentence case semua, tanpa uppercase/letter-spacing,
tanpa furniture (pill, subtitle, eyebrow, badge, caption); cover = judul di atas hero. Deck lama: baca `deck.json`,
edit per slide. Ekspor: PNG tervalidasi → `python-pptx`, judul slide ke speaker notes.

## xlsx
Generator `openpyxl` di `.src/gen.py`. `workbook.properties.title`, nama berkas terbaca, ikut spec user persis.
Tulis formula, bukan hasil Python: `ws["B10"]="=SUM(B2:B9)"`. Nilai tak ada = sel kosong, bukan angka karangan.
Asumsi + hardcode di komentar sel, sumber disebut. Berkas isian: legenda sel + satu baris contoh; berkas edit
tanpa baris contoh. `muse.read` hanya lihat cepat. Model formula: dua `load_workbook` pass.

## md
Tulis langsung dengan alat berkas, tulis kecil, perbaikan bedah. Heading/list/tabel markdown asli, tabel hanya
bila baris-kolom benar-benar sejajar. Tanpa scaffolding build, tanpa HTML kecuali diminta, tanpa komentar ekor.
Berkas dikirim sebagai teks pengguna.

## web
Artefak web memakai `web_artifacts.build` + `web_artifacts.audit`; aturan render-segar dan placeholder scan
tetap sama.
