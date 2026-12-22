## 2b. Halaman bukti (status) untuk penjual API — angka dari artefak, bukan diketik

Halaman publik yang mengklaim mutu (status/seller/uptime/"measured") hanya berguna kalau angkanya bisa diperiksa.
Pola yang dipakai dan bertahan:

- **Satu skrip pembangun membaca artefak nyata**: hasil sapuan probe (`status.json`), ledger settlement, dan ukuran
  indeks pasar. Tidak ada angka literal di template selain label.
- **Tulis juga kembaran mesin** `api/v1/stats.json` (kunci: seller payTo, jaringan/asset, jumlah produk, p50/p90,
  jumlah settlement, pembeli luar, ukuran pasar, `generated` ISO) dan tautkan dari halaman + `llms.txt`/`openapi.json`.
  Agen membaca JSON; manusia membaca halaman — dua-duanya harus dari angka yang sama.
- **Tiap baris tabel menyebut sumbernya** (`status.json`, ledger, snapshot Bazaar). Ini yang membuat klaim bisa
  dibantah; tanpa kolom sumber, halaman status berubah menjadi marketing.
- **`generated` wajib tampil** dan halaman tidak boleh menyebut "live/realtime" bila datanya beku antar regenerasi;
  tulis "rebuilt <waktu> from the last sweep".
- **Dua tingkat warna untuk angka** (utama monospace besar + label kecil redup) cukup; jangan menambah grafik yang
  butuh JS di halaman bukti — targetnya 0 galat konsol dan < 25 KB terkirim.
- **Tautkan dari navigasi halaman lain** dan ikutkan di `sitemap.xml`; halaman status yang tidak ditautkan tidak
  pernah dibaca crawler.

