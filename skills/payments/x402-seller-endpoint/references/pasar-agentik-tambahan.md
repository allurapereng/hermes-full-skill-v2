# Pasar & router agentik di luar Bazaar — jalur masuk yang benar

Pelajaran dari menyemai katalog x402 ke banyak pasar tambahan. Setiap baris = perilaku yang TERUKUR dari server mereka, bukan dugaan.

## Bentuk kanal dan cara masuknya

| Kanal | Jalur masuk | Catatan operasional |
|---|---|---|
| YourAITools (`api.youraitools.co`) | `POST /listing/v1/submit` body `{name,url,payTo,category,description,manifest:{type:'x402',resources:[{path,method,description,price}]}}` | gratis, 0% potongan, pembeli bayar langsung ke payTo. Balas `202` + `id`; status di `/listing/v1/submit/<id>`; health check mereka memanggil semua resource dan menuntut `402`. Kuota 5/jam, 5/hari per payTo, dan **satu listing per base URL** (dobel = 409). |
| AgentTools Cloud (`agent-tools.cloud`) | `POST /api/v1/keys` → `atc_live_...` (simpan 0600), lalu `POST /api/v1/submit` body `{name,service_slug,url,payout_address,upstream_base_url,price_usdc,contact,description}` | field wajib dilaporkan satu per satu oleh galat (`name`, `url`, `contact`); limit 5/hari per IP → ulangi setelah reset, jangan paksa. |
| Bazaar Saylor (`bazaar.saylorinnovations.com`) | `POST /submit {manifestUrl}` | cukup satu panggilan untuk seluruh manifest; bisa balas 500 "Worker threw exception" (bug mereka) → ulangi berkala. |
| aayatai | — | `410 This service has closed`; jangan buang waktu. |
| conduitpay | hanya formulir web | halaman menuntut sign-in wallet ("Sign in to list your API") → langkah pemilik. |
| B402 (Binance) | listing hanya lewat settle V2 + `extensions.bazaar` ke `/papi/v2/b402/settle` | dari IP VPS semua path settle/verify membalas `202` + `text/html` (pagar WAF) untuk body sampah MAUPUN body V2 sah → tidak bisa diintegrasikan dari VPS; jangan klaim berhasil dari 202. |
| AgenticRouter (`agenticrouter.io`) | TIDAK ADA pendaftaran | `/docs`, `/submit`, `/providers`, `/api/*`, `/openapi.json` semua 404; X `@agenticrouter` baru (0 posting). Mereka mengindeks katalog x402 (skala 33 ribu ≈ ukuran CDP discovery). Model: beli ke penjual dulu, periksa jawaban, tagih pembeli hanya bila valid (10% + $0,002). UA mereka: `agentic-router/0.1`. Bukti mereka membeli = baris corong ber-UA itu + tx on-chain. |

## Dua cacat yang membuat entri katalog tidak terbaca router

1. **Penyemai membuang `extensions`.** Bila klien pembayaran tidak menyertakan `extensions` di `paymentPayload.accepted`, katalog menyimpan entri dengan deskripsi kosong dan parameter contoh `"example"`. Perbaikan: ikutkan `extensions` saat membangun `accepted`, lalu terbitkan ulang entri. **Terbit ulang membuat entri BERSIH BARU, bukan menimpa yang lama** — entri cacat tetap ada sebagai kembaran; yang penting minimal satu entri per resource sudah bersih (deskripsi + contoh parameter nyata).
2. **Self-send ditolak CDP.** `from == to` dibalas `self_send_not_allowed`; jadi settlement lewat CDP HARUS dari dompet yang berbeda dari payTo (pakai dompet uji berisi USDC kecil). Tanpa itu jalur CDP selalu jatuh ke payai dan indeks CDP tidak pernah terisi.

## Menghitung pembeli LUAR (jangan tertipu aktivitas sendiri)

- Sumber sah: on-chain `eth_getLogs` USDC `Transfer` dengan `topic2 = payTo`, potongan 4.000–5.000 blok, lalu **keluarkan dompet milik sendiri** (penjual, dompet uji, dompet penyemai).
- Log corong server memakai kunci `kind` (`402` | `bayar`), `payer`, `rute`, `ua` — BUKAN `jenis`. Baris `bayar` sering tanpa `price`; nilai uangnya ambil dari on-chain, bukan dari baris log.
- Laporkan apa adanya: pembayaran dari dompet sendiri adalah uji/penyemaian, bukan pendapatan. Sebut jumlah pembeli unik + nilai, dan bandingkan jendela 6/24/72 jam supaya kelihatan apakah benar-benar ada pembeli berulang.
- Baca UA pembeli: UA router/aggregator (mis. `agentic-router/0.1`) menandakan kanal baru yang sudah menyambung sendiri — kandidat yang layak dikejar, bukan kebetulan.
