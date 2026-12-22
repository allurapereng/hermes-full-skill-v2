# Build recipes — 8 endpoint baru yang sudah live

Semua dibuat dengan pola yang sama: `require lib-x402.php` → `x402_kepala()` → `$DESC` + `$OUT` →
`x402_gate($harga, $DESC, $OUT, $params)` → kerja → `echo json_encode($hasil)`.

Harga seragam $0,002. Tambah ke katalog: entri di `katalog.json` + dua manifest
`/var/www/x402/.well-known/x402.json` dan `/var/www/x402/x402/.well-known/x402.json`,
lalu **salin `katalog.json` ke `gen/katalog.json`** sebelum `situs.py` (kalau tidak, halaman produk tidak lahir).

| Slug | Produk | Parameter | Bukti uji |
|---|---|---|---|
| `citation` | kutipan benar-benar ada di halaman | `url`, `quote` | "Example Domain" → found true, position 0 |
| `url2md` | halaman → teks agen | `url`, `links` | judul + deskripsi + links, 200 |
| `anchor` | receipt Ed25519 sha256 | `text` atau `sha256` | signature + public key URL |
| `delivery` | bukti kirim berkas | `url`, `expect_sha256` | robots.txt sha cocok → match true |
| `uptimecheck` | 3 probe + stabilitas | `url`, `n` | 402/402/402, ms 20/21/23, stable |
| `cve` | NVD 2.0 | `id` | CVE-2024-3094 → CVSS 10.0 CRITICAL |
| `pkgrisk` | OSV.dev | `ecosystem`, `name`, `version` | lodash 4.17.20 → 4 vuln, fixed 4.17.21 |
| `certinfo` | sertifikat TLS | `host`, `port` | LE, 89 hari, SAN 2, ecdsa-SHA384 |

## Template minimal

```php
<?php
require __DIR__ . '/lib-x402.php';
x402_kepala();
$DESC = 'What it does, what it returns, in one sentence.';
$OUT = array('input' => array('type' => 'http', 'method' => 'GET', 'queryParams' => array('x' => 'sample')),
  'output' => array('type' => 'json', 'required' => array('ok', 'paid', 'result'),
    'example' => array('ok' => true, 'paid' => true, 'result' => array('k' => 'v'))));
$gate = x402_gate('2000', $DESC, $OUT, array('x'));
$start = microtime(true);
$hasil = array('ok' => false);
// ... kerja ...
$hasil['paid'] = true;
$hasil['facilitator'] = $gate['facilitator'];
$hasil['settle'] = x402_settle_ringkas($gate);
$hasil['ms'] = (int)round((microtime(true) - $start) * 1000);
echo json_encode($hasil, JSON_INVALID_UTF8_SUBSTITUTE | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
```

## Jebakan (semua pernah menahan deploy)

1. `mb_stripos/mb_substr/mb_strlen` TIDAK ada di hosting → pasang shim di atas berkas.
2. `x402_fetch($url, $timeout, $maxbyte, $ua, $ttl)` mengembalikan **array**, pakai `$r['body']` dan `$r['http_status']`.
3. Urutan argumen `x402_gate`: `$OUT` dict, `$params` list. Tertukar = fatal 500 tanpa pesan.
4. Regex dengan kutip di dalam string PHP single-quote mudah rusak → pakai pola `"..."` atau `[^"]+`.
5. `php -l` wajib; lalu `systemctl reload php8.1-fpm` (opcache masih menyajikan versi lama untuk berkas baru).
6. Uji jalur-dalam dengan `curl -H "x-inside: $(cat /etc/x402/inside.key)"`; uji luar harus 402.
7. Bila NVD membalas kosong (rate limit), laporkan `not_found_or_rate_limited` apa adanya — jangan mengarang CVE.
8. Halaman produk baru tidak muncul kalau `situs.py` membaca `gen/katalog.json` yang basi.

## Setelah katalog berubah — 6 artefak yang wajib dibangun ulang

1. Entri baru di `katalog.json` + dua manifest (`/var/www/x402/.well-known/x402.json` dan
   `/var/www/x402/x402/.well-known/x402.json`).
2. `cp katalog.json gen/katalog.json` — `situs.py` membaca yang di `gen/`.
3. `python3 situs.py` lalu salin hasil lokal (origin sekarang VPS, uploader hosting tidak dipakai):
   `cp gen/p/*.html /var/www/x402/p/` · `cp gen/katalog-en.html /var/www/x402/katalog.html` ·
   `cp gen/sitemap.xml /var/www/x402/sitemap.xml`.
4. `llms.txt` dibangun dari `katalog.json` (satu baris per produk: slug, harga, URL, deskripsi);
   samakan angka di judul dengan jumlah produk.
5. `openapi.json`: tambah path baru dengan `x-payment-info` (price/currency/network).
6. Verifikasi dengan angka, bukan perasaan: jumlah `loc` di sitemap, jumlah `^- ` di llms, `len(paths)`
   di openapi, dan `curl -o /dev/null -w '%{http_code}'` untuk 3 halaman produk baru.

Sitemap yang hanya berisi 1 URL atau memakai origin lama (mis. `*.sslip.io`) adalah tanda artefak tidak
pernah dibangun ulang, bukan tanda crawler menolak.

`llms.txt` menghitung produk yang benar-benar dijual: kecualikan demo gratis (`coba`) dan feed gratis
(`delta.json`) supaya angka di judul sama dengan jumlah baris `^- `. Kalau angkanya beda, pembaca akan
mengira ada produk hilang.

## Audit visual halaman produk (wajib sebelum lapor)

Jalankan browser headless untuk setiap halaman baru pada 1440 px dan 390 px; lulus bila
`document.documentElement.scrollWidth - window.innerWidth == 0` dan tidak ada `pageerror`. Halaman yang
lulus 402 belum tentu lulus dibaca: tabel/daftar parameter mudah membuat luber horizontal di 390 px.
Catat hasilnya sebagai angka (`overflow 0 · errors 0`) per halaman, bukan sebagai klaim "sudah dicek".

## A2A JSON-RPC di akar domain (nginx server 443)

Registry A2A memanggil akar domain, dan nginx membalas 405 untuk POST ke berkas statis. Tambahkan satu
blok di server 443 (bukan server port 80 yang hanya 301):

```nginx
location = / {
    if ($request_method = POST) { rewrite ^ /a2a.php last; }
    try_files /index.html =404;
}
```

Uji dua arah: `POST /` harus 200 JSON-RPC (`message/send`), `GET /` harus tetap 200 halaman. Sesudahnya
registry melaporkan uptime dari 0% menjadi 100% pada pendaftaran ulang card.
