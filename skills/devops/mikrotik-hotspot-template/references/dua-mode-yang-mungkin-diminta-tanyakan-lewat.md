# Dua mode yang mungkin diminta (tanyakan lewat hasil kerja, bukan lewat pertanyaan)

## Dua mode yang mungkin diminta (tanyakan lewat hasil kerja, bukan lewat pertanyaan)

- **Mode RINGAN (jangan ubah tampilan)** — dipakai bila operator bilang "jangan merubah tampilannya,
  tata letak sama, warna tombol tetap sama, tapi lebih ringan & responsif". Untuk mode ini JANGAN
  menulis CSS baru bergaya sendiri: **purge `bootstrap.css` asli** (aturan diambil apa adanya) dan
  **pertahankan `style.css` asli** — warna tombol & tata letak otomatis identik.
  1. Petakan kelas yang dipakai dari HTML + semua kelas yang dirujuk `style.css`, tambah daftar
     struktural (`container row col-* well panel* modal* navbar* collapse in btn table glyphicon
     form-control img-responsive sr-only`).
  2. Parser aturan CSS sendiri (pemindai kurung, sadar `@media`), simpan aturan yang seluruh bagian
     selector-nya memakai kelas terpakai, atau selector tag-dasar (`html body a table input button …`).
     Hasil nyata: bootstrap.css 142 KB → 43 KB (361 aturan).
  3. Font ikon: subset dari TTF asli — `python3 -m fontTools.subset fonts/glyphicons-halflings-regular.ttf
     --unicodes=U+E013,… --flavor=woff2` (perlu `pip install fonttools brotli`); 44 KB → **1,7 KB**, ikon
     tetap ikon asli. Ambil daftar `U+` dari `.glyphicon-X:before{content:"\eXXX"}` di bootstrap/style.
  4. JS mini (~6 KB) menggantikan jQuery+Bootstrap — **siap pakai: `templates/anaz-mini.js`**:
     `collapse` (data-toggle/data-target/data-parent),
     `modal` (+ `.modal-backdrop` + `body.modal-open`), `carousel`, `tooltip/popover` minimal — markup HTML
     tidak perlu disentuh sama sekali (jadi tampilan pasti sama).
  5. `document.write(unescape('…'))` (kredit penulis template) **JANGAN dibuang** di mode ini — dekode jadi
     HTML biasa supaya tampilannya sama tapi berkas lebih kecil & tidak lagi menyembunyikan backlink.
- **Mode MODERN (boleh diubah tampilannya)** — pendekatan lama: satu `css/anaz.css` baru, navbar CSS-only,
  ikon emoji, kartu status berwarna. Pakai hanya bila operator memang minta tampilan baru.

