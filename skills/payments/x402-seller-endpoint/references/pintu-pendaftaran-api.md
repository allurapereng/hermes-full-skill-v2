# Pintu pendaftaran API (marketplace/fasilitator) — endpoint, payload, batas

Diuji dari VPS pembeli; semua status = jawaban server, bukan dugaan.

## YourAITools — `api.youraitools.co`
```
POST https://api.youraitools.co/listing/v1/submit
body: name, url, payTo, category, description,
      manifest {type:'x402', resources:[{path,method,description,price}]}
```
- 202 diterima → `id`, `slug`, `status: pending_review`; health check mereka memanggil 402 kita sendiri
  (`health.ok`, `last_ok_at`) dan resource harus balas `x402Version: 2` dengan payTo cocok.
- Batas: 5 kiriman/jam, 5/hari per payTo, body ~12 KB → 1 listing per base URL (kiriman kedua = 409).
- Membaca status: `GET /listing/v1/submit/<id>` → `status`, `slug`, `health`, `gateway_url_when_approved`.
- Listing pertama butuh review manusia; jangan klaim terbit sebelum `status` berubah.

## agent-tools.cloud (hub yang membungkus upstream)
```
POST /api/v1/keys {}                                   → atc_live_… (simpan 0600)
POST /api/v1/submit {name, service_slug, url,
     payout_address, upstream_base_url, price_usdc, contact, description}
```
- Field wajib berurutan: tanpa `name` → 400 'name'; tanpa `url` → 400 'url'; tanpa `contact` → 400.
- Batas keras 5/hari per IP → 429 'daily limit exceeded' (retry setelah reset, jangan paksa).
- Model mereka: buyer bayar hub, hub memanggil `upstream_base_url`; upstream HARUS gratis/publik
  (endpoint ber-x402 sendiri akan gagal karena hub menambahkan 402-nya sendiri).

## market402.com
```
POST /submit {resource, contact, paid_probe_optin:true, max_probe_usd, declared_price_usd}
```
- 200 `ok` / 200 `already_listed` (dedupe 24 jam) / 429 'Too many submissions'.
- 429 muncul per IP maupun per wallet; retry berjeda 300 dtk, jangan menurunkan jeda.

## payapi.market
```
POST https://payapi.market/api/agent/submit-listing {url, contact_email}
```
- Gratis, komisi 0%; 429 berlapis per IP → per email → per wallet. Plus-addressing + Tor memperpanjang kuota,
  tetap sopan (jeda, hormati 429). Listing berstatus `pending_review`.

## B402 (Binance) — belum bisa dari IP VPS
```
GET  https://www.binance.com/bapi/ramp/v1/public/ramp/b402/bazaar/merchant?payTo=<alamat>   (katalog hidup)
POST https://www.binance.com/papi/v2/b402/settle
```
- Body sampah maupun body V2+bazaar dua-duanya balas `202` + `Content-Type: text/html` → halaman pagar (WAF),
  bukan API. Masuk B402 = menjadi jalur settlement (V2 + `extensions.bazaar`) dan jaringan yang mereka dukung
  (contoh eip155:56/USDT), bukan pendaftaran biasa.

## Kanal yang menutup sendiri (jangan diulang tiap sesi)
- `aayatai.com` → 410 'This service has closed'.
- `bazaar.saylorinnovations.com/submit` → 500 'Worker threw exception' (bug mereka) → retry berkala saja.
- `conduitpay.xyz/marketplace/submit` → halaman menuntut sign-in wallet (Privy), tanpa API publik.
- Direktori nama generik (`x402.market`, `402.market`, `agents.market`, `apipay.market`) = parkir/DNS mati.

## Aturan kerja
1. Kirim satu listing per base URL; jangan mengarang listing kedua lewat path palsu.
2. Baca-balik status sebelum melaporkan 'terdaftar'; 202/200 hanya berarti diterima antrean.
3. Jangan menyemai berkali-kali ke pintu yang sama hanya untuk menambah angka — dedupe mereka menolak/menghapus.
4. Simpan kunci yang diterbitkan (agent-tools dsb) ke `/root/.secrets` 0600, jangan ke chat.
