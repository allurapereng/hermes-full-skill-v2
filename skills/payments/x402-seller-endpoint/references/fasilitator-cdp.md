# Fasilitator CDP Coinbase — kredensial, JWT, izin berkas, dan urutan pelunasan

Tujuan: membuat pelunasan lewat fasilitator CDP supaya endpoint terindeks Coinbase Agentic Market /
Bazaar (indeks hanya dipicu oleh SETTLEMENT lewat CDP, bukan oleh registrasi).

## 1. Bentuk kredensial menentukan algoritma tanda tangan (jangan menebak)

Portal CDP memberi **Secret API key** = `Key ID` (UUID, mis. `25345aac-…`) + `Secret` (base64).
Klasifikasikan dari hasil decode, bukan dari asumsi:

```
Secret base64 → panjang 64 byte  ⇒ Ed25519 (seed 32 + publik 32) → JWT alg=EdDSA (sodium)
Secret berupa PEM diawali '-----BEGIN' ⇒ EC P-256 → JWT alg=ES256 (openssl)
```

Yang GAGAL dan gejalanya sama (HTTP 401 `Unauthorized` di semua endpoint CDP):
- HMAC HS256 atas secret base64 — header `alg=HS256` ditolak;
- memakai secret base64 sebagai string kunci;
- menganggap secret sebagai PEM.

Uji auth tanpa menyentuh uang: `GET https://api.cdp.coinbase.com/platform/v2/x402/supported` → **200** =
JWT diterima. `POST …/verify` dengan body kosong membalas **400 invalid_request** = juga tanda auth lolos.

## 2. Bentuk JWT EdDSA yang diterima

Header: `{alg:'EdDSA', typ:'JWT', kid:<uuid>, nonce:<base64url 8 byte>}`
Payload: `{sub:<uuid>, iss:'cdp', aud:['cdp_service'], nbf:now, exp:now+120,
uri:'<METHOD> <host><path>'}` — `uri` harus persis method + host + path yang dipanggil
(mis. `POST api.cdp.coinbase.com/platform/v2/x402/verify`).
Tanda tangan: Ed25519 detached atas `base64url(header).base64url(payload)`, hasilnya base64url.

PHP (8.1, ext-sodium ada di paket default):

```php
$raw = base64_decode(trim(file_get_contents('/etc/x402/cdp-secret.txt')), true); // 64 byte
$kp  = sodium_crypto_sign_seed_keypair(substr($raw, 0, 32));
$sig = sodium_crypto_sign_detached($pesan, sodium_crypto_sign_secretkey($kp));
```

## 3. Izin berkas: php-fpm bukan root

Kunci di `/root/.secrets` (0700 root) **tidak terbaca** `www-data` → `x402cdp_ready()` bernilai false di
FPM walau `php -r` dari root melihatnya (uji `sudo -u www-data php -r 'var_dump(is_readable("/etc/x402"));'`).

Bentuk yang bekerja:
```
mkdir -p /etc/x402 && chgrp www-data /etc/x402 && chmod 750 /etc/x402
cp kunci → /etc/x402/cdp-name.txt, /etc/x402/cdp-secret.txt
chown root:www-data ... && chmod 640 ...
```
`chmod 750` juga harus diikuti `chgrp www-data` pada DIREKTORINYA — `750 root:root` tetap menolak `www-data`
(traverse bit grup yang hilang), dan galatnya muncul sebagai "kunci tidak ada", bukan "permission denied".
Pustaka bersama membaca DAFTAR kandidat: `/etc/x402/cdp-*` → `/root/.secrets/cdp-*` → path hosting lama.

## 4. Latensi CDP: dingin ≠ hangat — UKUR PER TAHAP sebelum menyimpulkan "CDP lambat"

Angka yang menyesatkan: panggilan CDP PERTAMA sesudah idle terukur **≈26.000 ms** (koneksi TLS + cold start di sisi
mereka), lalu panggilan berikutnya **1.350–1.790 ms** — setara PayAI (≈1.270 ms). Jadi jangan mematikan CDP karena
angka 26 dtk; itu artefak panggilan dingin.

Cara mengukur yang benar (instrument sementara di pustaka bersama, log ke berkas, hapus/abaikan sesudah jelas):

```php
$t0 = microtime(true);
$rc = x402_cdp_fas('verify', [...]);
file_put_contents('/tmp/cdp-time.log', 'verify '.round((microtime(true)-$t0)*1000)."ms\n", FILE_APPEND);
// blok settle dibuat EKSPLISIT (if/else), bukan ternary satu baris, supaya bisa dibungkus timer
```

Terukur: `verify 182–456 ms` · `settle 634–1.037 ms` → total 0,9–1,5 dtk. Yang membuat total tampak 26 dtk hanyalah
panggilan pertama pada koneksi baru.

Konsekuensi yang dipasang:

- `x402_fas(..., $timeout)` + `CURLOPT_CONNECTTIMEOUT => 6`; panggilan CDP memakai **12 dtk** supaya kalau CDP
  memburuk, pembeli tidak menunggu 30 dtk dan pustaka cepat jatuh ke PayAI;
- saklar berkas `/etc/x402/CDP-UTAMA` tetap ada sebagai tombol darurat (matikan CDP tanpa mengubah kode), tetapi CDP
  boleh menjadi jalur default saat angka per-tahap sudah terbukti sehat;
- kalau ingin aman: nyalakan saklar hanya untuk "putaran pemicu indeks" (bayar 2–3 rute) lalu matikan.

Bukti wajib setelah perubahan: satu panggilan BERBAYAR yang balasannya memuat `"facilitator":"cdp"`, lalu
receipt tx-nya dibaca on-chain (`eth_getTransactionReceipt` → `status 0x1`, log `Transfer`).

## 5. Indeks Coinbase tidak instan

Sesudah settlement CDP, `GET /platform/v2/x402/discovery/resources?limit=100&payTo=<wallet>` masih bisa
memuat 0 entri kita selama beberapa jam. Jangan simpulkan gagal: pasang pemantau berkala (30 menit) yang
membandingkan jumlah entri ber-host kita, menulis log, dan mengirim notifikasi hanya saat angkanya NAIK.
Filter `?payTo=` juga dipotong ~100 entri — saring dengan nama host yang berlaku, bukan dengan nama berkas.

## 5b. Self-send DITOLAK: settle CDP butuh dompet LAIN

CDP menolak pembayaran yang pembayar dan penerimanya sama: `self-send not allowed: from and to addresses
cannot be the same`. Artinya pola penyemai payai (wallet penjual membayar endpoint-nya sendiri) **tidak bisa**
dipakai untuk memicu indeks CDP.

Bentuk yang bekerja: satu dompet burner terpisah (bukan `payTo`, bukan wallet penjual), diisi USDC di Base
secukupnya — 0,002–0,010 per produk, ±0,5 USDC untuk ratusan produk — lalu semua pembayaran pemicu berasal
dari burner itu. ETH tidak perlu: gas dibayar fasilitator (EIP-3009).

Gejala kalau salah dompet: skrip hanya mencetak ringkasan "selesai" sementara semua settle gagal di server;
selalu hitung `sukses`/`gagal` per transaksi dan baca hash tx-nya, jangan percaya baris penutup.

## 5c. `paymentPayload.resource` WAJIB ada di payload

Dokumentasi CDP: *"the payment payload your server sends to the CDP facilitator must include
`paymentPayload.resource` … Bazaar uses that value to associate the settlement with the resource to index."*
Tanpa field ini uang masuk dan settle sah, tetapi tidak ada resource yang dikaitkan → nol entri.

Tambahkan di klien bayar sebelum mengirim:

```python
pl["resource"] = accepted.get("resource") or url.split("?")[0]
```

Mengirim versi v2 (`x402Version:2`, `accepted`, `network:"eip155:8453"`) tidak menggantikan field ini —
keduanya diperlukan bersama.

## 5d. Verifikasi indeks: dua jalur baca, dan settle ≠ terindeks

Dua jalur berbeda yang sama-sama harus dicek, karena agen menemukan lewat keduanya:

- `GET /platform/v2/x402/discovery/resources?limit=200&offset=…` — saring dengan nama host yang berlaku;
  filter `?payTo=` diabaikan/dipotong.
- `GET /platform/v2/x402/discovery/search?query=<kata+produk>&limit=5` — indeks pencarian punya jalurnya sendiri;
  resource yang tidak muncul di sini praktis tidak akan ditemukan agen meski discovery memuatnya.

Laporkan dua angka terpisah: transaksi settle sukses, dan jumlah slug sendiri di kedua jalur. Jangan menyebut
"terindeks" dari keberhasilan settle, dan jangan menyebut "gagal" dari angka 0 pada menit yang sama — ulangi
sesudah 15 menit, lalu sesudah beberapa jam, sebelum menyimpulkan apa pun.

Kalau settle benar + `paymentPayload.resource` ada + v2 dipakai dan indeks tetap 0, **jangan** menyimpulkan
"CDP tertutup" dan jangan menyuruh manusia mendaftarkan lewat dashboard: CDP tidak punya endpoint tulis sama sekali
(`discovery/register`, `bazaar/register`, `resources`, `seller/resources`, `listings` → semuanya `not_found`;
`discovery/resources` hanya GET → 405). Langkah berikutnya SELALU validator di bagian 7 — cacat metadata membuat
discovery menolak resource tanpa satu pun galat di sisi settle.

## 7. Validator CDP: diagnosis gratis TANPA kunci — jalankan SEBELUM menuduh indeks

```bash
curl -s -X POST https://api.cdp.coinbase.com/platform/v2/x402/validate \
  -H 'Content-Type: application/json' \
  -d '{"resource":"https://<domain>/x402/<slug>.php","method":"GET"}'
```

Tidak butuh API key, tidak butuh uang, tidak butuh settle. Balasannya memuat `valid`, `statusCode`,
`bazaarExtension` (persis yang dibaca crawler mereka), `preflight[]` (25 cek: `url_https`, `returns_402`,
`valid_json`, `x402_version`, `has_accepts`, `accepts[0].*`, `has_bazaar_extension`, `bazaar.info.input`, `parse`),
dan `simulation.outcome` (`accepted` / `rejected` + `rejectionReason`).

Bacaan yang benar: cetak HANYA item `preflight` dengan `passed:false` beserta `detail`-nya. `valid:true` +
`simulation.outcome:"accepted"` = resource siap diindeks otomatis pada settle berikutnya; `index:null` pada balasan
BUKAN kegagalan (index hanya terisi untuk resource yang sudah masuk katalog).

### 7a. Cacat PHP yang menahan seluruh katalog: array kosong `[]` vs objek `{}`

Gejala di validator:
```
parse | v2 discovery extension extraction failed: json: cannot unmarshal array into Go struct field
        DiscoveryExtension.info.queryParams of type map[string]interface {}
parse | v2 discovery extension validation failed: [Schema validation failed: properties must be of type object]
```
Sebab: `json_encode(array())` di PHP menghasilkan `[]`, sedangkan skema `extensions.bazaar` menuntut OBJEK.
Satu tempat salah = seluruh resource ditolak discovery, sementara gerbang 402 dan settle tetap tampak sehat
(uang masuk, produk tidak pernah terlihat). Perbaikan:

```php
'queryParams' => empty($qp) ? new stdClass() : $qp,
'properties'  => empty($props) ? new stdClass() : $props,   // di schema.properties.input.properties
```

Rute yang membangun skema bazaar-nya SENDIRI (probe/preflight gaya lama) punya salinan kode yang sama — perbaiki
di kedua tempat, bukan hanya pustaka bersama. Uji: `valid:true` + `simulation.outcome:accepted` + 0 item gagal,
baru bayar satu rute sebagai pemicu indeks. Alat siap pakai: `scripts/cdp_validate.py` (menyapu semua slug,
mengelompokkan sebab gagal).

### 7b. v1 gagal untuk resource ber-query-string — pakai v2

Resource dengan `?url=…` panjang bisa membalas `settlement_failed` di jalur v1 walau saldo dan `payTo` benar,
lalu sukses `200` begitu payload dikirim sebagai v2 (`x402Version:2`, `accepted`, `network:"eip155:8453"`).
Kalau satu rute menolak v1, ulangi rute itu dengan v2 sebelum menyalahkan dana atau izin.

### 7c. `/discovery/search` hanya melayani `limit<=10`

`limit=50` membalas `resources:[]` tanpa galat — terbaca seperti "tidak terindeks" padahal hanya parameter yang
ditolak senyap. Pakai `limit=10` (atau ≤10) dan ulangi beberapa kueri. Pencarian dengan **nama domain sendiri**
(`query=data-bot.my.id`) adalah uji diri tercepat: kalau ia mengembalikan resource kita, indeks bekerja dan sisanya
hanya soal waktu/judul produk.

### 7d. Endpoint GRATIS selalu "gagal" validator — jangan dihitung cacat

Resource berharga 0 yang by design membalas `400` (registry/conformance) akan selalu gagal `returns_402`,
`valid_json`, `x402_version`. Itu bukan temuan: tandai di ledger sebagai `gratis: bukan produk berbayar` dan
keluarkan dari target penyemaian. Angka yang jujur adalah `valid / (total − gratis)`, bukan `valid / total`.
Memaksanya membalas 402 justru merusak fungsinya.

### 7e. Penyemai indeks harus idempoten dengan log per-slug

Semai ratusan resource dengan skrip yang menulis satu baris `{slug, ok, tx}` per transaksi, lalu lewati slug
yang sudah `ok:true` saat dijalankan ulang. Ketika metadata diperbaiki SETELAH penyemaian pertama, seluruh
riwayat lama tak berguna: pindahkan log ke `*.pra-patch` (jangan hapus) supaya putaran baru dimulai dari nol
dan hitungan `sukses/gagal` tetap bisa dibandingkan antar-putaran. Jalankan di latar dengan pola selesai yang
bisa dipantau (`SELESAI sukses=N gagal=M`), dan hitung sukses dari tx hash yang benar-benar ada — bukan dari
baris penutup skrip.

## 6. Yang harus dilaporkan ke operator

Sebut tiga angka saja: `facilitator=cdp` (bukan teori), tx hash + status on-chain, dan jumlah entri kita di
discovery CDP (0 = belum terindeks, bukan gagal). Kredensial yang pernah melewati chat → sarankan rotasi
setelah indeks muncul.
