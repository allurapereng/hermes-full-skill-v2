# Kecepatan, deploy, dan HTTP/3 (terukur 2026-12-17)

## Di mana waktunya habis (ukur dulu, jangan tebak)

Median 20 node check-host untuk `api.data-bot.my.id` (shared hosting, Imunify360, LiteSpeed):

| target | median |
|---|---|
| hosting PHP (`/x402/gas.php`) | 1,08 s |
| hosting statis (`/robots.txt`) | 0,74 s |
| VPS PHP (`api.<vps-host>/gas.php`) | 0,78 s |
| VPS statis | 0,61 s |
| aplikasi PHP sendiri | 0,4–0,6 ms |

Berkas statis 866 byte pun butuh 0,74 s di hosting → biayanya WAF + jarak, bukan kode. Optimasi PHP di sana sia-sia.

## Deploy PHP: opcache memblokir perubahan

Kalau `opcache.validate_timestamps=0`, menyalin berkas baru TIDAK berlaku sampai FPM dimuat ulang. Gejalanya menipu: respons lama (ukuran 402 tetap sama) padahal berkas di disk sudah baru.

```bash
php -l berkas.php && cp berkas.php /var/www/x402/ && chown www-data:www-data /var/www/x402/berkas.php \
  && systemctl reload php8.1-fpm
```

Jangan pernah `cp` ke produksi sebelum `php -l` lulus — pernah satu regex yang menghapus titik koma membuat semua endpoint 500 padahal gate 402 tetap terbit.

**Jangan menaruh `php -l` di dalam pipa saat gerbang copy.** `php -l berkas | sed …` mengembalikan status `sed`, bukan `php`, sehingga `&& cp` tetap jalan dengan berkas yang gagal parse — itulah cara satu koreksi regex menurunkan seluruh situs sementara 402 tetap terbit. Bentuk yang benar:

```bash
if php -l berkas.php | grep -q "No syntax errors"; then cp berkas.php /var/www/x402/; fi
```

**Berkas cadangan bukan salinan LIVE.** Memulihkan `lib-x402.php` dari cadangan bisa menghapus fitur yang ditambahkan SESUDAH cadangan dibuat (terukur: blok `how_to_pay` dan helper cache hilang; endpoint yang memanggil helper itu jadi fatal, dan 402 kembali tanpa blok pengajaran). Sesudah restore, wajib jalankan audit gerbang + data, bukan sekadar cek `402`.

**Gerbang kecepatan memakai pengukuran pengguna, bukan loopback.** Sebelum menyimpulkan "sudah cepat", ukur empat URL (PHP vs statis, di origin vs cermin) dari node jauh; yang menentukan adalah RTT + handshake, dan aplikasi sendiri cuma 0,4–0,6 ms.

## Badan 402

- `description` dipotong 160 char dan `outputSchema.example` dibuang di `accepts[]` (contoh tetap ada di `extensions.bazaar.info.output.example`): body 6,5 KB → 5,7 KB, header `PAYMENT-REQUIRED` 6,1 KB → 5,1 KB.
- **`Vary: *` memblokir gzip**; pakai `Vary: Accept-Encoding`. Meski begitu nginx **tidak** menggzip status 402 (hanya 200/403/404), jadi kompresi 402 hanya bisa dari PHP (`ob_gzhandler`) — bukan dari nginx.

## Cache sumber lambat

- `net_get()`: TTL bawaan 300 s untuk `dns.google`, `rdap.org`/`rdap.*`, `whois`, `crt.sh`.
- `x402_fetch($url, $timeout, $maks, $ua, $ttl)`: TTL berbasis berkas di `net_dir()`; dipakai `domain.php` dengan TTL 300 → panggilan kedua memakai cache.
- Efek terukur: `whoisrdap?domain=github.com` 270 ms → 37 ms.

## nginx 1.30.9 + HTTP/3

Ubuntu 1.18 menolak `listen 443 quic` (unknown directive). Upgrade paket nginx.org lalu tiga patch wajib:

1. `user www-data;` di `nginx.conf` — default paket `user nginx;` tidak boleh menyentuh `/run/php/php8.1-fpm.sock` (660 www-data) → 502.
2. `include /etc/nginx/sites-enabled/*;` — nginx.conf versi nginx.org hanya memuat `conf.d/*.conf`, sehingga semua vhost hilang setelah upgrade.
3. `add_header Alt-Svc 'h3=":443"; ma=86400' always;` di SETIAP location yang punya `add_header` sendiri (anak menimpa induk).

Konfigurasi QUIC di server block TLS:

```nginx
listen 443 quic reuseport;
http2 on;
http3 on;
quic_retry on;
```

Uji tanpa curl (7.81 tidak punya HTTP/3): `aioquic` — skrip siap di `/root/x402-vps/uji_h3.py`. Hasil: handshake 14 ms, `status HTTP/3: 402`, total 16 ms.

## Pendaftaran SIWX paralel

4 worker paralel selalu menyisakan 4–6 kegagalan `siwx_invalid_signature` (nonce tertukar antar-worker). Jalankan retry SERIAL setelah batch selesai: 91/91 lulus.
