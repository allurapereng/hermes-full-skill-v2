# Kelas cacat: respons 200 kosong (json_encode gagal senyap)

## Gejala

Endpoint mengembalikan **HTTP 200 dengan badan 0 byte**, tanpa galat di log nginx maupun PHP, dan eksekusi tetap selesai (shutdown handler melaporkan `error_get_last() = null`). Terjadi intermiten — bergantung isi data.

## Sebab

`json_encode()` mengembalikan **false** bila ada satu byte UTF-8 tidak sah (mis. judul feed berita ber-encoding campur). `echo false` mencetak string kosong, jadi respons 200 kosong tanpa pesan apa pun. Data eksternal (RSS/HTML/RDAP/whois) hampir selalu membawa byte seperti itu, sehingga cacat ini muncul acak dan sulit ditiru.

Bukti satu baris:

```php
var_dump(json_encode(array('t' => "\xB1\x31")));            // bool(false)
var_dump(json_encode(array('t' => "\xB1\x31"), JSON_INVALID_UTF8_SUBSTITUTE)); // string(15) {"t":"\ufffd1"}
```

## Perbaikan

Semua titik keluaran wajib memakai flag:

```php
echo json_encode($hasil, JSON_INVALID_UTF8_SUBSTITUTE | JSON_UNESCAPED_UNICODE);
```

Termasuk: fungsi `keluar()` per-endpoint, `echo json_encode($result)`, blok 402, dan jalur `err()`. Perbaikan ini menyentuh 111 berkas di katalog 91 produk — semuanya lolos `php -l`.

## Cara mendiagnosis cepat (jangan menebak)

1. Reproduksi via CLI — kalau CLI berisi keluaran sedangkan HTTP kosong, masalahnya bukan logika bisnis:
   ```bash
   php -r '$_GET=[...]; $_SERVER["HTTP_X_INSIDE"]=trim(file_get_contents("/home/databotm/x402-inside.key")); include "/var/www/x402/<slug>.php";'
   ```
2. Kalau CLI juga kosong → periksa `json_encode` (penyebab tersering) sebelum menuduh opcache/JIT/nginx.
3. Matikan kandidat satu per satu dengan bukti: JIT (`opcache.jit=off`) dan `opcache.validate_timestamps=1` tidak mengubah gejala → bukan opcache.

## Catatan pendamping

- `display_errors` di FPM sebaiknya **off** untuk produksi, tapi `log_errors` + `error_log` per-situs **on**, supaya fatal tetap terekam.
- `memory_limit` FPM 128 MB terlalu sempit untuk endpoint yang mengambil beberapa feed besar sekaligus; 256 MB aman dan tidak menambah biaya.
