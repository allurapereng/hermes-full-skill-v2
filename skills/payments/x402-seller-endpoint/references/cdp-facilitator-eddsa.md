# Coinbase CDP sebagai fasilitator (JWT EdDSA)

Kunci "Secret API key" CDP = Key ID (UUID) + Secret base64 **64 byte** = Ed25519 (32 seed + 32 publik).
BUKAN PEM EC dan BUKAN HMAC. Menandatangani dengan HS256/ES256 menghasilkan `401 Unauthorized` walau
kuncinya benar.

## Membentuk JWT (PHP, sodium)

```php
$raw   = base64_decode(trim(file_get_contents('/etc/x402/cdp-secret.txt')), true); // 64 byte
$kp    = sodium_crypto_sign_seed_keypair(substr($raw, 0, 32));
$head  = b64(json_encode(['alg'=>'EdDSA','typ'=>'JWT','kid'=>$kid,'nonce'=>$nonce]));
$body  = b64(json_encode(['sub'=>$kid,'iss'=>'cdp','aud'=>['cdp_service'],
                          'nbf'=>$now,'exp'=>$now+120,
                          'uri'=>'POST api.cdp.coinbase.com/platform/v2/x402/verify']));
$sig   = sodium_crypto_sign_detached($head.'.'.$body, sodium_crypto_sign_secretkey($kp));
```

`uri` harus persis `<METHOD> <host><path>` yang dipanggil, `kid` = Key ID apa adanya.
Uji: `GET /platform/v2/x402/supported` harus 200 (auth lolos); `POST /verify` body kosong menjawab 400
(auth lolos, payload salah). 401 berarti JWT masih salah.

## Hak baca berkas (penyebab 401 / "cdp_ready=belum")

php-fpm berjalan sebagai `www-data` dan TIDAK bisa membaca `/root/.secrets` (700 root). Simpan kunci di
`/etc/x402/cdp-name.txt` + `/etc/x402/cdp-secret.txt`, `chown root:www-data`, `chmod 640`, direktori 750 dan
ber-group `www-data`. Uji sebagai user yang benar: `sudo -u www-data php -r '...is_readable...'`.

## Latensi

Settle CDP bisa ±26 detik pada panggilan PERTAMA (TLS + cold start) lalu ±0,7-1,0 detik saat hangat.
Ukur per tahap (verify vs settle) sebelum menyimpulkan "CDP lambat".

- Jangan buang jalur CDP karena satu pengukuran dingin.
- Beri timeout khusus CDP (mis. 12 dtk + connect 6 dtk) agar saat tersendat cepat jatuh ke fasilitator lain.
- Urutan fasilitator diatur saklar berkas (mis. `/etc/x402/CDP-UTAMA`), bukan hard-code: CDP saat butuh indeks,
  PayAI saat butuh kecepatan.

## Indeks

Coinbase/Bazaar mengindeks resource setelah ada SETTLEMENT lewat fasilitator CDP (bukan PayAI). Pemantau:
query `discovery/resources?limit=100&payTo=<alamat>` berkala; indeks tidak instan.
