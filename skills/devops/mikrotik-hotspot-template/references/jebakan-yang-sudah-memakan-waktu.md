# Jebakan yang sudah memakan waktu

## Jebakan yang sudah memakan waktu

- **Regex non-greedy untuk blok `$(if)…$(else)…$(endif)` bisa memakan SELURUH berkas** (keluaran 0 byte) karena
  blok bertingkat saling cocok. Pakai parser berbasis tumpukan (lihat `scripts/render_template_uji.py`), atau
  jangan hapus penandanya sama sekali.
- **Regex bersarang `(?:"[^"]*"|[^>])*?` menggantung** (timeout 180 dtk) saat menyunting atribut tag.
  Untuk mengubah tag HTML, pakai pemindaian indeks karakter: cari `<tag`, cari `>` pertama di luar tanda kutip.
- **Periksa `<script>` inline sebelum membuang jQuery/Bootstrap**: template ini umumnya self-contained
  (fungsi seperti `readablizeBytes` didefinisikan inline), jadi pustaka aman dibuang — tapi kalau ada fungsi
  yang dipanggil tanpa definisi, tambahkan versi mini-nya di halaman itu.
- **Kelas CSS baru di dalam selektor bertingkat wajib diprefix** (`.nam span.dhidup`, bukan `.dhidup`) — rule
  induk menang specificity walau dideklarasikan lebih dulu, sehingga warna/ukuran baru "tidak terpakai".
- **`col-xs-4` wajib didefinisikan mobile-first** (dasar 50%); kalau aturan 3-kolomnya hanya ada di dalam
  `@media (min-width:700px)`, kartu status jatuh jadi 1 kolom penuh di HP dan boros ruang.
- **PNG RGBA bisa MEMBESAR setelah resize+optimize** (57 KB → 72 KB). Kalau hasilnya naik, konversi
  `convert("RGB").quantize(colors=180, method=Image.MEDIANCUT)` — baru turun ke 24 KB.
- Kata kunci penyaring log/tabel **jangan terlalu longgar** (`invalid` ikut menangkap pesan login hotspot) dan
  jangan menyimpulkan dari satu bacaan bila buffer log hanya mencakup beberapa jam.

