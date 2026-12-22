# Konformansi dokumen discovery x402 (agar crawler menghitung rute kita)

Direktori/prober (x402scan, market402, x402apis, dexter, robotsshop, hive402) memanggil rute kita sendiri, bukan
membaca daftar kita. Tiga lapisan harus benar bersamaan: body 402, CORS, dan openapi.

## 1. Body 402: v1 vs v2

```
v1: {x402Version:1, accepts:[{network:"base", maxAmountRequired:"3000", payTo, asset, resource}]}
v2: {x402Version:2, accepts:[{network:"eip155:8453", amount:"3000", payTo, asset, resource:{...}}], resource:{...}}
```

Negosiasi di satu fungsi gerbang, bukan per endpoint:

```php
function x402_minta_v2() {
  $v = $_SERVER['HTTP_X_X402_VERSION'] ?? '';
  if ($v !== '' && strpos($v, '2') !== false) return true;
  $ua = $_SERVER['HTTP_USER_AGENT'] ?? '';
  return (bool)preg_match('/x402scan|market402|x402apis|x402-list|x402mpp|402radar|dexter|agentic|bazaar|402registry|robotsshop|hive402|nohumans|agentpay/i', $ua);
}
```

Header `PAYMENT-REQUIRED` tetap v2 untuk semua, karena pembaca header sudah v2-only.
Uji: UA crawler → `x402Version 2`, satu accept, `network eip155:8453`, `amount`; UA biasa → `x402Version 1`,
dua accepts. Lalu **satu pembayaran nyata** dengan UA crawler: harus 200 + `X-PAYMENT-RESPONSE.success=true`.

## 2. CORS

Tanpa CORS, prober berbasis browser melaporkan `Failed to fetch` untuk semua rute walau `curl` sehat.

```php
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, X-PAYMENT, PAYMENT-SIGNATURE, X-X402-Version');
header('Access-Control-Expose-Headers: PAYMENT-REQUIRED, X-PAYMENT-RESPONSE, PAYMENT-RESPONSE, X-402-Facilitator');
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') { http_response_code(204); exit; }
```

Dokumen discovery statis juga butuh CORS — pasang di server 443 (blok port 80 tidak berlaku untuk TLS):

```nginx
location ~* ^/(openapi\.json|\.well-known/x402\.json|katalog\.json|llms\.txt|status\.json|api/v1/stats\.json)$ {
    add_header Access-Control-Allow-Origin * always;
    add_header Access-Control-Allow-Methods "GET, OPTIONS" always;
    add_header Access-Control-Expose-Headers "PAYMENT-REQUIRED, X-PAYMENT-RESPONSE" always;
    add_header Cache-Control "public, max-age=300" always;
    try_files $uri =404;
}
```

Verifikasi: `curl -sD - -o /dev/null https://<host>/openapi.json | grep -i access-control`.

## 3. openapi.json yang bisa diprobe

Tiap operasi berbayar minimal:

```json
"x-payment-info": {
  "price": {"mode": "fixed", "amount": "0.003000", "currency": "USD"},
  "protocols": [{"x402": {"network": "eip155:8453", "asset": "0x8335…"}}]
},
"responses": {"402": {"description": "Payment Required (x402 challenge)"}, "200": {}},
"parameters": [{"name": "price", "in": "query", "required": true,
                "schema": {"type": "string", "example": "0.003"}}]
```

Contoh parameter HARUS nilai nyata, bukan `"example"`. Sumbernya challenge 402 endpoint itu sendiri:
`accepts[].extensions.bazaar.info.input.queryParams`. Skrip: loop semua rute, ambil queryParams, tulis ke
`parameters[].schema.example` + `required:true`, tambah `x-payment-info` + `responses.402`, simpan ke
`openapi.json` akar domain dan salinan `/x402/openapi.json`.

`info.x-guidance` (satu paragraf: cara bayar + network) dan `info.contact.email` menaikkan keterbacaan agen.

## 4. Angka kanal yang sering disalahartikan

- **x402scan** memprobe dari browser; "N endpoints with errors" adalah hasil fetch prober mereka, bukan putusan
  atas paywall. Uji ulang dengan menambahkan origin lagi di `/resources/register`. Bila masih `Failed to fetch`
  padahal fetch dari halaman mereka ke endpoint kita balas 402, itu sisi prober mereka — laporkan dengan bukti,
  jangan ubah paywall lagi.
- **market402** memverifikasi pada putaran mingguan (Senin 03:00 UTC); `verified 0` di antara putaran normal,
  entri kita ada di `optin.json`.
- **x402dash** 5 register/jam; **x402apis** ±13 kiriman/jam. Kena 429 → tunggu jendela, jangan ganti email/UA.
- **dexter** `GET /api/x402/resources` bisa 500 (outage mereka) sementara `POST /resources/register` tetap 200;
  skema memakai `resourceUrl` (bukan `url`). Jangan menyimpulkan gagal daftar dari endpoint baca yang error.
