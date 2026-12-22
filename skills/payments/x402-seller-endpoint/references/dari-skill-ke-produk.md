# Dari skill internal → endpoint berbayar

Tujuan: satu skill yang sudah lulus verifikasi diubah menjadi produk yang bisa dijual per panggilan
(`402` → bayar USDC → data), tanpa menulis ulang ilmunya.

## 1. Pilih kandidat yang layak dijual

Ambang yang dipakai (dan alasannya):

- **Deterministik**: keluaran bergantung pada input + sumber publik, bukan pada model bahasa. Endpoint LLM mahal,
  lambat, dan sulit dijanjikan latensinya; 11 produk pertama semuanya tanpa LLM.
- **Input kecil, keluaran terstruktur**: satu URL, satu token, satu paket, satu blok base64 — bukan unggahan besar.
- **Bisa diverifikasi pembeli**: hasilnya bisa dicocokkan sendiri (hash, angka, daftar) sehingga nilai terlihat
  dalam satu panggilan.
- **Bukan senjata**: triage/audit/recon untuk aset sendiri; jangan menjual pengurasan atau bypass.

Kelas yang terbukti bisa langsung dijual dari pustaka skill: katalog data terukur (dork, jalur CTF), audit spec
OpenAPI, JWT audit, kalibrasi soft-404, triase biner, skor risiko dependensi, audit GraphQL, markdown→HTML,
latensi RPC.

## 2. Pola kode yang menempel ke gerbang bersama

```php
declare(strict_types=1);
require __DIR__ . '/lib-x402.php';
x402_kepala();
header('Content-Type: application/json; charset=utf-8');
// … baca input, validasi ringan, KELUARKAN 400 bila parameter salah …
$gate = x402_gate('2000', 'deskripsi singkat hasil');   // 2000 = $0,002
// … kerjakan data …
echo json_encode(['ok' => true, 'settle' => x402_settle_ringkas($gate), …]);
```

- Gerbang dipanggil **setelah** validasi parameter, supaya pembeli yang salah parameter tidak tertagih.
- Sertakan `settle` di keluaran agar pembeli punya bukti pelunasan per panggilan.
- Tanpa `lib-x402.php` di folder yang sama, endpoint melempar fatal — pastikan berkas bersama ikut ada di origin.

## 3. Deploy: origin dulu, cermin belakangan

1. Tulis semua endpoint ke folder kerja di luar docroot, `php -l` tiap berkas (gagal satu = jangan unggah).
2. Salin ke `/var/www/x402/` di VPS origin (bukan ke hosting — lihat SKILL.md langkah 1).
3. `chown www-data:www-data` + `systemctl reload php8.1-fpm` bila opcache `validate_timestamps=0`.
4. Uji gerbang: `curl -s -o /dev/null -w '%{http_code}' https://<host>/x402/<slug>.php` → `402`.
5. Uji jalur-dalam: header `x-inside: <kunci>` → `200` + `"ok":true` + data nyata. Untuk endpoint berparameter,
   kirim parameter yang sah; `400` di sini berarti validasi bekerja, bukan gagal.

## 4. Pendaftaran supaya terlihat

- Tambahkan satu entri per endpoint ke `/.well-known/x402.json` (`resources[]`: `resource`, `mimeType`,
  `description`, `metadata.{title,price_usd,params}`) — jangan menimpa daftar lama, baca → append → tulis.
- Buat katalog terpisah `produk-baru.json` + halaman HTML yang membaca katalog itu (bukan daftar yang diketik di HTML).
- Hitung ulang: `len(resources)` sesudah penulisan dan sebutkan angkanya (mis. 129 → 140) sebagai bukti, bukan klaim.

## 5. Jebakan

- **Endpoint baru 404 padahal berkas ada di FTP**: hosting hanya proxy, bukan docroot.
- **`ok:true` tapi `settle` kosong** pada sebagian endpoint: penggantian kunci `'ok' => true` bisa mendarat di cabang
  yang salah; periksa keluaran per endpoint dan pastikan `settle` ada di cabang sukses yang benar.
- **Fatal tanpa galat terlihat** bila `json_encode` menerima byte UTF-8 tak sah — tambahkan
  `JSON_INVALID_UTF8_SUBSTITUTE|JSON_UNESCAPED_UNICODE`.
- **Uji bayar ≠ uji gerbang**: `402` membuktikan gerbang hidup, bukan bahwa pembeli menerima data. Sesudah deploy,
  jalankan satu panggilan berbayar nyata untuk satu endpoint sebelum mengumumkan produk.
- Harga default $0,002 per panggilan; kelas ringan (katalog statis) boleh $0,001 bila ingin menonjol di direktori,
  tetapi ubah SEMUA tempat (manifest, katalog, halaman) dalam satu pass.
- **`php -S` lokal tidak bisa menguji gerbang**: tanpa `lib-x402.php` endpoint fatal. Uji lokal cukup untuk logika
  data (boleh dengan salinan tanpa gerbang), uji gerbang HANYA di origin.
- **Jangan kirim contoh `?param=...` di halaman**: pembeli menyalin apa adanya dan mendapat 400. Pakai nilai nyata
  (`?chains=base`, `?url=example.com`, `?eco=npm&paket=<nama>`).

## 6. Menambah produk ke katalog yang SUDAH hidup

Produk yang lulus uji tidak otomatis terlihat: katalog punya dua sisi yang harus ditulis bersamaan.

1. **Dua katalog, dua pembaca.** `gen/katalog.json` adalah MASUKAN generator situs (`situs.py` → index + katalog
   server-rendered + halaman `/x402/p/<slug>.html`), sedangkan `/var/www/x402/katalog.json` yang dibaca halaman live
   dan agen. Tulis entri ke **keduanya**, lalu jalankan generator (`python3 situs.py --tanpa-unggah`) dan salin
   hasilnya (`gen/index-en.html` → `/var/www/x402/index.html`, `gen/katalog-en.html` → `katalog.html`, `gen/p/*` → `p/`).
   Menulis satu sisi saja membuat tantangan 402 sudah berharga baru sementara halaman masih menyebut produk lama — tanpa galat.
2. **Normalisasi `params` sebelum render.** `params` bisa `list`, `dict`, atau string berkoma; renderer yang
   mengasumsikan list meledak `KeyError: 0`. Ubah ke list kunci di satu tempat sebelum dipakai.
3. **Sinkronkan SEMUA label angka.** Setelah produk bertambah, `grep -o '\b<angka-lama>\b' index.html` dan bawa ke 0:
   hero stat, teks tombol (`Browse N endpoints`), meta description, `og:*`/`twitter:*`, JSON-LD, label manifest.
   Angka lama yang tertinggal membuat operator menyimpulkan katalog belum diperbarui — dan memang benar untuk sebagian halaman.
4. **Bangun ulang halaman katalog alih-alih menambal HTML lama.** Generator kartu per produk (slug, nama, kategori,
   harga, parameter, satu `curl` utuh, badge BARU) + pencarian instan (`/` fokus, Esc reset), chip kategori, dan urut
   harga/nama; semuanya server-rendered agar tetap terbaca tanpa JS.
5. **Cacat tampilan yang terukur pada halaman katalog padat** — perbaiki ketiganya sebelum mengirim tangkapan layar:
   `pre{white-space:pre-wrap;word-break:break-word}` (curl terpotong di tepi kartu), deskripsi `-webkit-line-clamp:3`
   + `min-height` (tinggi kartu tidak rata), dan `margin-top` pada grid (baris filter menempel ke kartu).
6. **Verifikasi render, bukan teks.** Tangkapan layar di 1440 dan 390, lalu cek: luber horizontal 0 px, galat konsol 0,
   jumlah kartu = jumlah entri katalog, dan tiap produk baru muncul di HTML live (`grep -c <slug>`).
7. **Beranda butuh seksi khusus produk baru** + satu tautan ke katalog lengkap; tanpa itu produk baru hanya terlihat
   oleh yang sudah tahu URL katalognya.
