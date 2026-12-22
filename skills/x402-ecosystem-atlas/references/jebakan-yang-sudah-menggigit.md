## Jebakan yang sudah menggigit

- `mb_*` tidak tersedia di hosting DomaiNesia → setiap endpoint baru wajib shim `mb_stripos/mb_substr/mb_strlen`.
- `x402_fetch()` mengembalikan **array** (`http_status`, `body`, `bytes`, `curl_error`), bukan string.
- Argumen `x402_gate($harga, $desc, $OUT, $params)` mudah tertukar; `$OUT` harus dict, `$params` list.
- `situs.py` membaca `gen/katalog.json`, sedangkan pendaftaran menulis `katalog.json` di akar → salin dulu.
- Upload ke hosting sudah tidak relevan; origin sekarang VPS (`/var/www/x402`), halaman cukup disalin lokal.
- `sites-enabled/*.conf` biasanya symlink ke `sites-available/`: edit targetnya, lalu pastikan dengan
  `nginx -T` file+server mana yang melayani Host itu — sisipan `location` bisa mendarat di server port 80
  (301) dan tidak berefek sama sekali.
- Menambah produk tanpa memperbarui `llms.txt` dan `openapi.json` membuat discovery basi: header llms
  tertinggal di angka lama dan crawler tidak menemukan path baru.
- `php -l` wajib sebelum reload; opcache `validate_timestamps=1` tapi reload tetap aman.
- Pemeriksa JSON yang memotong body (mis. `read(400000)`) akan melaporkan manifest 500 KB sebagai
  "corrupt JSON". Unduh penuh ke berkas dulu (`curl -o`) lalu parse; jangan menyimpulkan rusak dari
  respons terpotong.
- `status.json` dihitung oleh prober yang memanggil endpoint tanpa parameter; produk yang butuh parameter
  wajib akan tampak "bukan ok" (200 + pesan parameter required). Itu undercount, bukan endpoint mati —
  ukur ulang lewat `ukur_produk.py` dan sebutkan sebabnya saat melaporkan angka.

