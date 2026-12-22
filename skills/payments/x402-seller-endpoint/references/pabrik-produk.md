# Pabrik produk (jangan tulis endpoint satu-satu)

Satu spesifikasi -> berkas PHP + contoh JSON + entri katalog + daftar harga. 51 produk dibuat dalam satu sesi
lewat jalur ini; menulis tangan tidak bisa menjaga kontrak `x402_gate` tetap seragam.

```
/root/ladang-dana/x402-new/
  pabrik_produk.py   gelombang 1 (toolkit dev, tanpa jaringan)  -> gen/<slug>.php + demo + produk.json
  pabrik2.py         gelombang 2 (web/sec/agent)                 (impor bikin() dari pabrik_produk)
  pabrik3.py         gelombang 3 (kripto/on-chain)
  gelombang.sh <n>   cetak -> php -l -> unggah (mcp_full.py tulis) -> uji (uji_gelombang.py)
  uji_gelombang.py <slug...>   panggil lewat jalur-dalam, tuntut ok:true + result berisi
  build_wellknown.py  manifest dari SEMUA produk (baca produk.json) -> wellknown-x402.json
  katalog_bangun.py   katalog.json + katalog.html (dari manifest) + unggah manifest & katalog
  daftar_semua.sh     manifest -> katalog -> UVD -> Dexter -> minia2a
```

## Gerbang wajib sebelum kirim (semuanya pernah gagal di produksi)

1. `php -l` per berkas. `/usr/bin/php` ADA di VPS. Tanpa ini, cacat tanda-kurung pada ekspresi bersarang
   (`max(3, min(50, (int)(ambil('n','12'))))`) lolos dan endpoint balas **HTTP 500 tanpa pesan**
   (display_errors mati di hosting DomaiNesia).
2. Literal PHP, BUKAN JSON: `json.dumps({'input': {...}})` menghasilkan blok kurung kurawal -> Parse error.
   Pakai pencetak sendiri: dict -> `array('k' => v)`, bool -> `true/false`, None -> `null`.
3. Shim mbstring di kerangka endpoint (`if (!function_exists('mb_strlen')) { function mb_strlen(...) }`)
   karena `mb_*` yang hilang = fatal untuk SELURUH produk yang memakainya.
4. Jangan sertakan `null`/`true` gaya JSON di dict Python saat menulis spesifikasi (NameError di pabrik).
5. Jangan menyunting skrip yang sedang dijalankan: bash membaca berkas separuh -> `unexpected EOF`.

## Kontrak endpoint (dari lib-x402.php)

```php
require __DIR__ . '/lib-x402.php';
require_once __DIR__ . '/lib-net.php';   // net_get(), net_json(), gagal_lapor()
require_once __DIR__ . '/lib-chain.php';
x402_kepala();
$gate = x402_gate('1000', $DESC, $OUT, array('param1'));   // 1000 = $0,001 (micro USDC)
echo json_encode(array('ok'=>true,'paid'=>true,'result'=>$r));
```

- `$OUT` = `array('input' => array('type'=>'http','method'=>'GET','queryParams'=>...), 'output' => array('type'=>'json','example'=>...))`.
- Jalur-dalam: header `x-inside: <kunci>` (kunci dibaca berurutan dari `/etc/x402/inside.key`, `/home/databotm/x402-inside.key`, `/root/.secrets/x402-inside.key`) -> gratis, untuk uji sendiri. Nama header lama `x-dalam` sudah tidak dipakai di origin VPS. Tanpa header ini uji-diri palsu: endpoint sehat tetap membalas 402.
- `lib-net.php` `net_get()` mengembalikan `{ok,body,http,cache?}` — TIDAK ada `headers`/`url`. Untuk membaca
  header/URL akhir, buat `http_of()` sendiri (CURLOPT_HEADER + CURLINFO_EFFECTIVE_URL, `$ikuti=false`
  untuk melacak redirect hop-by-hop).

## Dua jebakan yang WAJIB dicek sebelum kirim (keduanya jadi HTTP 500 senyap, 0 byte)

1. **Baris baru di kode yang dihasilkan.** Kalau PHP dirakit dari string Python, `\n` yang ditulis ganda di
   string NON-raw menjadi karakter `\` + `n`, bukan baris baru: seluruh blok jadi SATU baris komentar `//`
   sehingga variabel di bawahnya tak pernah diinisialisasi -> `array_filter(null)` = fatal, HTTP 500 tanpa
   badan, sedangkan `php -l` TETAP lulus (sintaksnya sah). Pakai baris baru sungguhan dan buktikan dengan
   `grep -c "" gen/x.php` (jumlah baris harus banyak, bukan 1) SEBELUM unggah.
2. **Jangan anggap 'berhasil' hanya dari HTTP 200.** Setelah 200, periksa ISI-nya; hasil kosong padahal
   sumbernya punya data = cacat penyaring, bukan 'memang tidak ada'.

## Produk enumerasi dengan sumber berlapis (pelajaran `subdomains`)

- Hasil dari IP HOSTING bisa BEDA dari IP VPS: `crt.name` menjawab 26 baris dari VPS tapi **1 baris** dari
  hosting (pesan limit) -> rantai cadangan wajib, dan 'cadangan hanya dipakai bila body kosong/HTML' = SALAH.
- Saring secara affirmatif: token hanya diterima bila cocok `^([a-z0-9_-]+\.)+<domain>$`; token yang sekadar
  MEMUAT nama domain (mis. pesan galat yang mengutip apex) harus ditolak, kalau tidak jumlah = 0 palsu.
- Sertakan `debug_sumber` (bytes/baris/ok per sumber) di balasan: cukup satu panggilan untuk mendiagnosa
  endpoint berlapis tanpa akses log (error_log DomaiNesia tidak bisa dibaca).

## Membaca corong penjualan

- `logtail.php` **memotong `n` di 2000 baris** (`min(2000,(int)$n)`) -> jendela kecil, pembelian lama bisa
  tergeser keluar dan pengawas melaporkan 'pembeli luar 0' padahal ada. Untuk angka PENUH pakai `rekap.php`
  (baca seluruh berkas di sisi server, agregat per payer + `luar_n`).
- Corong **tidak menyimpan harga** di baris `jenis=bayar`; nilai USDC hanya dari RANTAI (`JUALAN-MASUK.jsonl`).
- Balasan `logtail.php`/`rekap.php` = SELUBUNG JSON berkunci `baris` (array string) / field agregat.

## Gelombang utilitas — kelas yang benar-benar dibeli agen

Penjual berulang adalah router agen (UA `agentic-router/…`) yang membeli tool kecil **berbeda** tiap 10–30
menit: konversi & ekstraksi (url2md, html2text, html2md, metaextract, jsonld, linklist, table2csv, jsonflat,
jsonmatch, xml2json, md2html), metadata (certinfo, dnsbl), data berubah (block, gas, feed, rpcfleet, kev).
Resep yang terbukti: harga $0,001–0,002, respons <1 ms, tanpa dependensi jaringan, satu helper
`ambil_html($url,$html)` yang menerima input **inline** (`html=`, `json=`, `xml=`, `md=`) ATAU `url=`.
Produk snapshot/recon berat tidak menghasilkan — jangan menambah ke kelas itu.

### Checklist mendaftarkan produk baru (satu langkah terlewat = produk tak terlihat)

1. `/var/www/x402/<slug>.php` — klon templat endpoint utilitas yang sudah hidup, ganti `$DESC`/`$OUT`/
   `queryParams`/`params`/gate/body. `x402_gate('1000', …)` tepat sesudah `x402_kepala()`.
2. `php -l` + uji TIGA arah (tanpa header `402`; parameter valid tanpa header tetap `402`; `x-inside` `200 ok:true`).
3. `katalog-final.json`: entri + `params_valid` (contoh nilai nyata) + `sample_call` (URL query ter-encode).
   Ini yang dibaca agen; parameter tanpa contoh = dipanggil asal → `400`.
4. `/var/www/x402/katalog.json` (dibaca beranda): samakan daftar produknya — pernah 144 vs 180 tanpa galat.
5. `.well-known/x402.json`: tambah ke `resources[]` (`x402Version` 2, `accepts[0].maxAmountRequired` =
   `price_units`) **dan** `items[]` (isi `input.queryParams` = `params_valid`). Dua-duanya; `items` pernah
   tertinggal di 101.
6. `katalog_modern.py` → `katalog.html` server-rendered + halaman `/p/<slug>.html` dari templat.
7. `POST https://api.cdp.coinbase.com/platform/v2/x402/validate` per slug → `valid:true`, `simulation:accepted`,
   preflight gagal 0. Baru setelah ini `daftar69.py` (pintu gratis) di latar.

### Dua cacat kode yang mudah lolos `php -l`

- **Ekstensi PHP tidak selalu ada.** `php -m` di VPS ini tidak memuat `simplexml`, `dom`, `xml_parser` (dan
  tidak `mbstring` — dipasang shim). `simplexml_load_string()` = fatal 500 tanpa badan. Untuk XML pakai parser
  manual (`preg_match_all` token tag + stack) — ±40 baris, sudah terbukti. Jalankan `php -m` sebelum memakai
  ekstensi non-inti.
- **Regex HTML harus menerima dua gaya kutip.** `href="…"` vs `href='…'`: contoh parameter dari agen sering
  kutip tunggal, regex satu gaya membuat link kehilangan URL tanpa galat. Pakai `["\']`.
