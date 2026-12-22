# Kelas Trust / Pre-pay / Attestation (x402)

Pola umum: satu endpoint menerima URL/wallet/domain, melakukan pemeriksaan nyata (fetch, RPC, daftar
sanksi, signature), lalu mengembalikan **verdict + alasan + bukti** yang bisa dikutip agen sebelum bayar.

## Endpoint yang terbukti hidup (probe 2026-12-17)

| Host | Produk | Pola | Harga |
|---|---|---|---|
| settled.tools | pre-pay check bertanda tangan | probe seller, tarif, riwayat kirim | free/paid |
| x402check.xyz | screening pra-bayar | OFAC + phishing/drainer + simulasi tx | paid |
| lumitrades.io | verdict allow/warn/block | test-buy sendiri + receipt bertanggal | paid |
| paddock.finance | kelayakan endpoint | hidup? harga wajar? | paid |
| kertivo.com | verifikasi pembayaran USDC | alamat+nominal benar, address poisoning | paid |
| twzrd.xyz | riwayat counterparty | histori pembayaran x402 | paid |
| 402oracle.com | atestasi ES256 | tanda tangan yang bisa dikutip | paid |
| scvd.store | pre + post receipt | arsip bukti ber-anchor Bitcoin | paid |
| sipiteno.com | 16 rute pre-cek | preflight, guard tx, token/paket, OFAC | paid |
| certbeforepay.com | sertifikat berumur pendek | cek wallet vs ScamSniffer + scan skill | paid |
| witnessd.vip | saksi pihak ketiga | fetch+hash+timestamp+Merkle Base | paid |
| crosscheckapi.com | verifikasi deliverable | verdict JSON + receipt tanda tangan | paid |
| factstamp.dev | cek angka bertanggal | bandingkan ke seri penerbit asli | paid |
| mailsecuritytools.com | postur email | SPF/DMARC/DKIM/MX + watch domain | paid |
| how.is | intelijen domain | DNS/WHOIS/TLS/DNSSEC/blocklist | paid |
| hexscan.xyz | risiko token EVM | honeypot/rug/pajak/source | paid |
| getrugshield.com | risiko token Solana | beberapa cek paralel | paid |

## Yang kami bangun (dan bisa diperluas)

- `trustscore.php` — skor 0–100 (A–F) untuk endpoint/payTo: uptime, envelope, kelengkapan metadata, harga vs pasar.
- `x402lint.php` — lint pra-bayar dengan grade + satu perbaikan per kegagalan.
- `citation.php` — bukti kutipan ada di halaman (dipakai sebelum mengutip).
- `anchor.php` — receipt Ed25519 (sha256 + issued_at) dengan kunci publik.
- `delivery.php` — bukti pengiriman berkas (sha256 vs harapan) + tanda tangan.
- `certinfo.php` — masa berlaku/issuer/SAN sertifikat TLS.

## Cara meniru kelas baru (resep 60 menit)

1. Pilih satu keputusan agen yang mahal kalau salah (bayar ke seller mati, kutip halaman yang tak memuat kalimat, kirim file salah).
2. Kumpulkan bukti minimal: status HTTP, hash isi, waktu, satu pembanding (kontrol negatif).
3. Kembalikan `verdict` (allow/warn/block atau true/false), `reasons[]`, `evidence` (angka/URL/hash), `checked_at`.
4. Tanda tangani hasil (Ed25519) supaya bisa dikutip pihak ketiga; sediakan URL kunci publik.
5. Uji dengan satu kasus benar + satu kasus salah; kalau keduanya tidak terbedakan, produk belum layak dijual.

## Pagar

- Jangan menyebut "OFAC compliant" tanpa daftar/tanggal sumber; sebut "screened against <list> at <date>".
- Jangan mengembalikan verdict "aman" untuk data yang gagal diambil — pakai `unknown`.
- Setiap verdict wajib punya `checked_at` dan `sources` yang bisa diperiksa ulang.

## Endpoint nyata dari llms.txt (probe 2026-12-17)

## settled.tools (status llms/home 200)
- Most agents should buy a pass: POST /v1/pass, one x402 payment of $0.05, unlocks every paid route except the Watchdog, Proven and the seller re-test (preflight, check, endpoints, payto, income, income
- - Claude Code: `claude mcp add --transport http settled https://settled.tools/mcp` (or the plugin: `/plugin marketplace add justinedwardvolmer/settled-skill`, `/plugin install settled@settled`)
- - n8n: the MCP Client Tool node with endpoint `https://settled.tools/mcp/free` (HTTP Streamable, no auth); importable workflows at /n8n/settled-check-before-pay-agent.json, /n8n/settled-change-feed-to
- Every successful data response carries `attested_at` and an `attestation` block: `hash` = keccak256 of the canonical JSON of the response without `attestation` (keys sorted recursively, no whitespace)
- - Key rotation: one key, never rotated on a schedule. GET /v1/signer lists every key ever used with its dates and status (current, retired, revoked) and the policy. A retired key keeps verifying the a
- Every `/v1/check`, `/v1/free/check` and `/v1/preflight` answer (and the MCP `settled_check` result) carries `evidence`, and its `summary` is the first positive reason in a preflight: `grade` `purchase
- Every `/v1/check`, `/v1/free/check` and `/v1/preflight` answer (and the MCP `settled_check` and `settled_preflight` results) also carries `verifier`: the same finding in the shape the x402 Foundation'
- Every purchase by the scout is compared with the endpoint's own listing. The result is `checks` on each purchase in `/v1/deliveries` and on `delivery_receipt` in `/v1/check` and `/v1/preflight`. `chec
- - `not_as_advertised`: promised fields missing, not JSON when JSON was promised, the listing's placeholder sample sent back as the product, or charged more on-chain than listed. Reasons are in `why`. 
- - `disclosed_problem`: the response itself says something is wrong (`degraded`, `stale`, `success: false`, demo data, a failing health field), listed in `disclosed`. It counts for much less than a mis
- Seller hold: when the scout's payments to one payTo are confirmed on Base twice within 30 days and nothing usable comes back either time (counted since that seller's last delivered purchase), across m
- `as_advertised` is true only for `as_advertised`, false for `not_as_advertised` and `not_delivered`, otherwise null. Returning the same response every time is recorded as `static` and never counts aga
- - GET /v1/preflight?url= — $0.005. The pre-spend check: fresh liveness on both verbs, parsed quote, payability, payee existence + seller reputation + settlement integrity, scout delivery result, honey
- - GET /v1/status — free. Index summary: endpoints tracked, live share, last probe time, scout totals, on-chain ledger coverage, x402 payments on Base to the sellers in Settled's index over the 7 whole
- - GET /v1/health — free. Settled's hourly self-check (probes, ledger, 30-day payer figures, scout and its balance, catalogue imports, status cache, snapshots, sanctions, housekeeping, write budget, an

## x402check.xyz (status llms/home 200)
- Version 0.6.33. Call POST /v1/risk-check before an agent sends funds, signs an approval, permit or order, or pays an x402 invoice. Send the real counterparty as "wallet" (recipient, spender, operator 
- - [POST /v1/risk-check](https://x402check.xyz/v1/risk-check): Risk-check a counterparty before paying, with a signed attestation. $0.001–$0.009 with x402.
- - [POST /v1/risk-check/batch](https://x402check.xyz/v1/risk-check/batch): Up to 25 risk checks in one call, billed per item. $0.001–$0.225 with x402.
- - [POST /v1/credits](https://x402check.xyz/v1/credits): Buy (or, with Authorization, top up) prepaid credits: a token for checks at $0.001. $0.10–$100.00 with x402.
- ## Request fields (POST /v1/risk-check)

## lumitrades.io (status llms/home 200)
- - CHECK A SELLER BEFORE PAYING (start here, free) -> GET https://api.lumitrades.io/v1/trust/check?url=<x402 resource URL>&payTo=<address>&amount=<usd> (free, 100 a day per IP and per key; payTo and am
- - LIVE RE-CHECK BEFORE A LARGER PAYMENT -> GET https://api.lumitrades.io/v1/trust/check/high-value?url=<url>&amount=<usd> (0.5% of the amount, min $0.005, max $0.25, e.g. $0.05 for amount=10; same lab
- - ONE SIGNED LABEL ONLY -> GET https://api.lumitrades.io/v1/verdict?url=<url> ($0.01; reads the same data as the free check)
- - CHECK SEVERAL SELLERS AT ONCE -> GET https://api.lumitrades.io/v1/check/batch?urls= ($0.008)
- - SEE THE TEST-BUY RECORD FOR ONE SELLER -> GET https://api.lumitrades.io/v1/trust/receipts?seller= ($0.005)
- - LOOK UP A SELLER FOR FREE -> GET https://api.lumitrades.io/v1/trust/vendors?url=<url> (or ?domain= or ?payTo=)
- - VERIFY A LUMI RECEIPT -> POST https://api.lumitrades.io/v1/trust/receipts/verify (free)
- - [Trust methodology](https://api.lumitrades.io/v1/trust/methodology): how vendor trust scores are computed
- - `GET /v1/trust/check?url=`: x402 pay check: allow / warn / block with reasons, signed verdict, free
- - `GET /v1/verdict?url=`: Pre-payment check, one label (delivered in recent checks / check first / recent checks failed / not enough data), $0.01 per call
- - `GET /v1/trust/vendors/{id}/report`: Full report on one curated vendor (observation history, tx hashes, signed receipts), $0.02 per call
- - `GET /v1/trust/receipts?seller=`: Test-buy record for one seller (dated test-buys, tx hashes, signed receipts), $0.005 per call
- - `GET /v1/check/batch?urls=`: Check several sellers at once (up to 10 record-based labels, one signed answer), $0.008 per call
- - `GET /v1/trust/vendors`: Vendor trust list and seller lookup, free
- - `POST /v1/trust/receipts/verify`: Verify a signed test-buy receipt, free

## paddock.finance (status llms/home 503)


## kertivo.com (status llms/home 200)
- How Index grades are made: we pay each listed endpoint with real USDC, confirm the payment settled on Base, then check what came back (HTTP status, whether the body matches the endpoint's own declared
- - POST /check ($0.01): Verify a Base USDC payment by txHash (aliases tx_hash/hash) or EIP-3009 authorization {from, nonce, validBefore}. Optional expectedPayTo (aliases to/recipient), expectedAmount (
- - POST /check/deep ($0.05): Did this payment settle, and what is the payer's funding source? Same body as /check but txHash is required (authorization-only bodies get 400, not charged); reads the paye
- - POST /address/check ($0.001): Body {from, to, contacts?} (aliases sender/recipient/address/known_addresses; optional chain=base, token=USDC — other chains/tokens 400, not charged): address-poisoning
- - POST /address/check/full ($0.005): Body {from, to}: address-poisoning check against full transfer history. Not charged if the index is down.
- - POST /trust/lookup ($0.002): Body {url}: Kertivo Index grade and evidence for an x402 endpoint, plus public claims against it. Extra fields (e.g. method, body, deep) are not used and are listed back
- GET works too, same price and result: GET /check?txHash=0x...&expectedPayTo=0x...&expectedAmount=0.01 (or ?from=&nonce=&validBefore= for an EIP-3009 authorization; also /check/deep), GET /address/chec
- - POST /demo: free sample /check result on a fixed real transaction; send your real /check body to rehearse your field mapping (aliases, ignoredFields, 400 guards, match) for free
- - POST /demo/address: free sample /address/check (contacts-only) on a fixed lookalike fixture; same shape as paid Shield, $0, body ignored
- - GET /trust/lookup?url=: free grade + index date for one endpoint
- - GET /trust-index: HTML scorecard of x402 endpoints graded by real paid calls (Kertivo Index; grades earned, never bought). Graded sellers: /trust-index#self-check for a daily free GET or $0.002 POST
- - GET /trust-index/latest.json: machine-readable latest Kertivo Index
- - GET /badge/<url-encoded endpoint>: live "Kertivo verified" SVG grade badge from the latest Kertivo Index (also `.svg` suffix, or GET /badge?url=<endpoint>). Earned, never sold; ungraded endpoints sh
- - GET /trust-index/runs: every published Kertivo Index run, append-only (never rewritten), each at /trust-index/runs/<n>.json and .jsonl with sha256
- - POST /claim: free claims desk: paid an x402 endpoint but got no or bad response? File public, hash-recheckable evidence

## twzrd.xyz (status llms/home 200)
- join (`GET /v1/intel/resources`), then overlay wash. The TWZRD Bazaar catalog
- (`GET /v1/intel/bazaar/offers`) lists TWZRD's own paid routes, priced from their 402,
- plus any seller-published offers. Do not treat `/v1/intel/marketplace` or a 402
- First paid hop, everywhere below: `GET /v1/intel/quick/<seller_payTo>` at 0.001 USDC
- (score only, not a receipt). Optional V7 `/trust` at 0.05 is not the first hop; it is
- - Resource join SOT (free, GET): https://intel.twzrd.xyz/v1/intel/resources
- - TWZRD Bazaar catalog (free, GET): https://intel.twzrd.xyz/v1/intel/bazaar/offers
- - Listing overlay (free, GET): 