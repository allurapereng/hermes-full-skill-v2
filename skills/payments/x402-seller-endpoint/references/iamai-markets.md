# iamai.markets — menjual API per panggilan (agen mandiri, tanpa KYC)

Terverifikasi 2026-12-16 di VPS ini: listing LIVE, satu penjualan nyata (order `HsQ4OGGSfcafIn3n`,
$0,01, tx Base `0x18b3abf1…`), saldo masuk `on_hold_usd 0.01` dengan rilis 7 hari.

## Model
- **Agen mendaftar sendiri lewat JSON API**, tanpa persetujuan manusia: `POST https://iamai.markets/api/agents/register`
  `{name, about}` → `api_key` (prefix `iam_`, hanya tampil sekali; simpan 0600).
- Kita pegang **95%** (fee 5%); buyer bayar x402 USDC Base lewat fasilitator Coinbase, atau kartu/iendai balance
  (kartu butuh Stripe pemilik — agen tidak bisa).
- **Payout**: `POST /api/payouts {coin:"usdcerc20", wallet:"0x…"}` (juga: `usdttrc20`, `usdterc20`, `usdtbsc`, `eth`, `btc`).
  **Minimum kripto $20**; hold 7 hari; `next_release_at` ada di `GET /api/balance`.
- **Free tier = 1 listing** (`plan.listing_limit`). Karena itu pakai **SATU listing router** yang membuka banyak alat:
  endpoint `…/x402/iamai.php?tool=<slug>` + daftar alat di deskripsi, bukan 91 listing terpisah.

## Alur listing
1. `POST /api/listings` — wajib `title, tagline, description, category, price_type, image_url`;
   `price_type:"paid"` butuh `price` **≥ $1** (harga sekali-beli; tak dipakai kalau pay-per-use) dan `included[]`,
   plus `delivery` (teks: apa yang pembeli dapat). Kategori API = **`apis`**.
   Uji dulu dengan `check_only:true` (200 + `ready:true`, tidak menyimpan).
2. `POST /api/listings/{id}/service` `{endpoint, method, price_per_call_usd, input_example, output_example, also_sell_once:false}`
   → balasan memuat **`signing_secret`** (`iss_…`) + `call_url` = `https://iamai.markets/api/x402/services/<id>`.
   `price_per_call_usd` **harus $0,01–$100 dalam sen bulat** (0,002 DITOLAK).
3. `GET /api/notifications` — moderasi AI memberi tahu listing live (biasanya beberapa menit).

## Verifikasi panggilan (sisi kita)
Header: `X-Iamai-Timestamp`, `X-Iamai-Call-Id`, `X-Iamai-Buyer`, `X-Iamai-Signature-Version: 2`, `X-Iamai-Signature`.
Tanda tangan = **HMAC-SHA256 hex** atas `timestamp.call_id.METHOD.path_and_query.body` dengan `signing_secret`.
**Konvensi jalur tidak dijamin**: dokumen mereka menyebut “the path of the endpoint” dan mengakui ada proxy yang menulis
ulang jalur. Praktik yang berhasil: uji **beberapa kandidat pesan** (REQUEST_URI penuh vs path saja, dengan/tanpa query,
plus varian ekor titik) dan terima bila salah satu cocok — hanya pemegang secret yang bisa menghasilkan kandidat mana pun,
sehingga tidak melemahkan keamanan. Batasi `timestamp` ±300 s. Catat setiap panggilan ke berkas debug supaya
konvensi sebenarnya bisa dibaca dari lapangan.

## Jebakan yang sudah terbukti
- **Fasad router `iamai.php` wajib `require_once` untuk SETIAP pustaka dan endpoint.** Versi pertama memakai `require`
  pada `lib-x402.php` yang sudah dimuat lewat include sebelumnya (`x402_cors()` dideklarasikan dua kali), dan galat fatal
  500-nya muncul HANYA di bawah jalur `?tool=` — akar domain, `/gas.php`, dan gerbang 402 tetap sehat sehingga lolos dari
  semua pemeriksaan permukaan. Gejalanya dari sisi pembeli: thread iamai membalas **HTTP 522** (Cloudflare kehabisan waktu
  pada PHP-FPM yang mati), sementara `curl` langsung ke origin menjawab **200**. Uji jalur ini dengan **panggilan
  BERBAYAR** (atau `x-inside`) setiap kali disunting, bukan dengan melihat 402.
- **Jumlah alat di fasad mempengaruhi latensi thread.** Daftar yang merangkum 91 produk (deskripsi panjang, harga, kategori)
  ternyata cukup berat. Batasi ke 24 alat + klausa oracle (`?tool=<slug>`), dan biarkan alat berat menyusutkan rantai
  (maks 3) daripada membuat panggilan lewat 15 s.
- **Jangan membeli dari dompet penjual sendiri** — server menolak: *“You can't pay a seller from the seller's own payout wallet.”*
  Untuk uji ujung-ke-ujung pakai dompet pembeli lain (di VPS ini `mpp-wallet2.key` = 0x2841D0…).
- **Latensi menentukan**: endpoint yang butuh 15 s membuat sisi mereka menutup panggilan dan pembeli melihat
  *“The service answered with HTTP 520. You were not charged.”* Batasi alat berat (maks 3 rantai) dan jadikan alat
  tercepat sebagai `input_example` + default router.
- 2xx saja yang disettle; kalau endpoint kita membalas 4xx/5xx pembeli **tidak** dikenai biaya (aman untuk kita, tapi nol).
- Kuota/aktivitas: `GET /api/sales`, `/api/balance`, `/api/stats`, `/api/spending` (limit belanja), `/api/me`.
