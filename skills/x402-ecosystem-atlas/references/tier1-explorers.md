# Explorer/Directory x402 Tier 1 — pola API nyata

Probe: 2026-12-17 ~20:05–20:12 UTC. Metode: `curl -sSL` UA Chrome 131, simpan body mentah di `riset/raw/<host>/`, log status di `riset/raw/<host>/_log.json`. Hanya endpoint yang benar-benar muncul di `llms.txt`, `openapi.json`, `.well-known/x402`, atau respons live yang dicatat. Harga dari dokumen atau quote 402 live (USDC 6 desimal: 1000 = $0.001).

## Ringkasan

| Host | Probe / | llms.txt | openapi | Manifest x402 | Model | Endpoint andalan |
|---|---|---|---|---|---|---|
| 402radar.io | 200 | ya (4,0 KB) | **tidak** (fallback HTML) | tidak | REST gratis, no key | `/v1/radar/services*` di `x402radar.onrender.com` |
| x402-list.com | 200 | ya (19,9 KB) | ya (3.1, 26 path) | tidak | REST gratis + paid bulk | `/api/v1/services`, `/best`, `/changes` |
| x402mpp.sh | 200 | ya (708 B) | tidak | index saja (`x402mpp-index.json`, bukan payment) | dump JSON statis | `/data/search.json`, `/data/metrics.json` |
| 402atlas.com | 200 | ya (8,1 KB) | ya (1 path) | ya (v2) | 1 dataset berbayar | `GET /api/verified` $0.10 |
| x402station.io | **0 / timeout** | tidak | tidak | tidak | mati | — |
| agentaudit.waltsoft.net | 200 | ya (2,8 KB) | ya (3.0.3, 7 path) | ya | API key **atau** $0.02/call | `/v1/stats`, `/v1/trending`, `/v1/receipt` |
| minia2a.uk | 200 | ya (27 KB) | ya (3.1, 2.023 path) | ya + agent-card | katalog gratis, call berbayar + 5 trial | `/api/services`, `/x402/{id}` |
| agenteconomy.to | 200 | ya (12,4 KB) | ya (3 file) | tidak | dump JSON gratis | `/data.json`, `/web-sources.json` |
| web3trackers.com | 200 (308→www) | ya (3,9 KB) | tidak | tidak | MCP gratis | `POST /api/mcp` |
| x402.fuchss.app | 308 → x402-trust.com, 200 | ya (3,5 KB + 10,7 KB /trust) | ya (3.1, 32 path) | ya | free read + paid per call | `/v1/x402-trust` $0.005 |
| scoutscore.ai | 200 | ya (7,8 KB) | tidak | tidak | paid per call (dokumen bilang gratis) | `/api/bazaar/score/{domain}` $0.001 |
| pulsefeed.dev | 200 | ya (9,9 KB) | ya (3.0, 20 path) | ya + agent-card | free feed + paid tool | `/status.json`, `/trust` $0.004 |
| sentinel.rootstuff.io | 200 | ya (67 KB) | tidak | ya | SaaS + 14 produk MPP/x402 | `POST /mpp/{id}`, `/x402/{id}` |
| atlas.infoharmoni.com | 200 | ya (3,8 KB) | tidak di site (ada di `ausrine-who.onrender.com`) | ya (di host API) | free read + paid per call | `/who/{host}` $0.001, `/x402/report/{host}` $0.50 |
| x402lint.dev | 200 | ya (7,2 KB, di `api.x402lint.dev`) | ya (3.1, 13 path) | ya + agent-card | free cache + paid scan/export | `/v1/directory`, `/v1/scan` $0.05 |
| x402directory.com | 200 | **salah** (isi produk NFT lain) | tidak | tidak | web saja | tidak ada API |
| x402dir.com | 200 | ya (2,9 KB) | tidak | ya (`/.well-known/x402.json`) | 1 endpoint berbayar | `/api/recommend` $0.001 |

---

## 1. 402radar.io

**Status:** 200. Title: “402 API Directory — ranked by on-chain volume & trust score”.
**Manifest:** `llms.txt` 200 (4.049 B). `/openapi.json` 200 tapi **text/html** (fallback SPA) = tidak ada OpenAPI. API sebenarnya di host lain: `https://x402radar.onrender.com` (`/openapi.json` → 404). Tidak ada `.well-known/x402`.

**Endpoint nyata (gratis, tanpa key):**

| Metode | Path | Parameter | Harga |
|---|---|---|---|
| GET | `/v1/radar/services/top-by-volume` | `window=30d`, `limit=10` | gratis |
| GET | `/v1/radar/services` | `category`, `tag`, `sort=score\|price\|latency`, `window=1h\|24h\|7d`, `limit`, `offset` | gratis |
| GET | `/v1/radar/services/{id}` | id = host, mis. `api.anchor-x402.com` | gratis |
| GET | `/v1/radar/categories` | — | gratis |
| GET | `/v1/radar/compare` | `ids=` (comma host id) | gratis |
| GET | `/v1/radar/alternatives` | `service=` | gratis |

Halaman HTML: `/endpoints` (flag per endpoint: verified / stub / unstable-offline / unverified), `/leaderboards`, `/stats`, `/best|cheapest|most-reliable/{kategori}-x402-apis`, `/submit`, `/api` (dokumentasi).

**Field yang dikembalikan** (`/services`): `window`, `services[]{id,name,description,homepageUrl,logoUrl,docsUrl,categoryId,network,chains[],tags[],verified,badge,score,scoreConfidence,latencyP95Ms,uptimePct,successRate,medianPriceCredits,sampleCount,syntheticCount,onchainVolumeUsdc,onchainTxCount,onchainLastPaidAt}`, `limit`, `offset`. Volume on-chain = settlement EIP-3009 ke wallet penerima; hanya layanan teratribusi yang tampil.

**Cara meniru:**
1. Bangun indexer yang memetakan host → payTo, lalu hitung volume/transaksi USDC dari settlement EIP-3009 di Base/Solana; jangan tampilkan penerima anonim.
2. Sediakan REST read-only tanpa key dengan filter kategori/tag/window + endpoint `compare` dan `alternatives` supaya agen bisa fallback otomatis.
3. Simpan status per endpoint hasil pembayaran nyata (verified/stub/offline) dan tampilkan flag itu di halaman direktori, bukan hanya skor host.

---

## 2. x402-list.com

**Status:** 200. “x402 Directory: Services & APIs that accept x402 payments”. Data CC BY 4.0.
**Manifest:** `llms.txt` 200 (19.889 B), `/openapi.json` 200 JSON 3.1 (26 path), juga `/api/v1/openapi.json`; `llms-full.txt`, `llms/services.txt` per kategori.

**Endpoint nyata (gratis; 200 req/menit per IP; >2.000 req/hari dimeter $0.01/req):**

| Metode | Path | Parameter |
|---|---|---|
| GET | `/api/v1/services` | `q, category, network, status, payment_ready, verified, signable, source, sort, page, per_page` |
| GET | `/api/v1/services/{slug}` | slug |
| GET | `/api/v1/services/{slug}/uptime` | `period` (mis. 90d) |
| GET | `/api/v1/services/{slug}/price` | `period` |
| GET | `/api/v1/services/{slug}/scores` | `period` |
| GET | `/api/v1/services/{slug}/volume` | `period` |
| GET | `/api/v1/services/{slug}/buyers` | `period` |
| GET | `/api/v1/services/{slug}/checks` | `limit, offset` |
| GET | `/api/v1/facilitators` | `timeframe, include, days, page, per_page` |
| GET | `/api/v1/facilitators/{id}` | `period, series_by` |
| GET | `/api/v1/checks` | `limit, offset` |
| GET | `/api/v1/status` | — |
| GET | `/api/v1/changes` | `service, type=price_changed\|payto_changed, days, page, per_page` |
| GET | `/api/v1/networks`, `/stats`, `/categories` | — |
| GET | `/api/v1/best` | `q, category, network, max_price_usd, require_verified, prefer=balanced\|cheapest\|fastest\|most_reliable, limit=1-20, include_facilitator_context` |
| POST | `/api/v1/submit` | body layanan (gratis dari domain sendiri; host free-compute $1) |
| POST | `/api/v1/suggestions` | $0.10 |
| POST | `/api/v1/tickets` | $1.00 |
| POST | `/api/v1/assess` | $0.25 |
| GET/POST | `/api/v1/sponsor/weeks`, `/sponsor/bookings` | min 10 USDC |

**Field:** service = `slug,name,description,base_url,website_url,category,source,status,verified,payment_ready,endpoint_count,min_price_usd,networks[],networks_caip2[],network_names[],uptime_24h,avg_response_time_ms,last_checked_at,created_at,assessment{compliance_grade,compliance_passed,compliance_total,compliance_failed_checks,compliance_staleness,reliability_uptime_30d,response_p95_ms,price_usd,category_percentile,price_stability,price_max_usd,endpoint_count,distinct_price_count}`.
Detail menambah `data.endpoints[]{id,method,path,description,mime_type,is_active,first_seen_at,last_seen_at,variable_amount,min_price_usd,networks[],network_names[],pricing[]{scheme,network,network_caip2,...}}` + `provenance`. `/stats` = `total_services` 1.834, `total_endpoints` 15.701, `avg_uptime_24h`, `checks_per_hour`, `pricing{avg,min,max,median}`, `networks[]{abbreviation,name,is_mainnet,service_count,avg_uptime}`.

**Cara meniru:**
1. Probe unpaid 402 tiap 5–15 menit per layanan; simpan `accepts[]` penuh lalu diff → feed perubahan harga **dan rotasi payTo** (bukan cuma harga).
2. REST read-only dengan filter lengkap + `/best` yang skornya deterministik (bukan LLM), supaya bisa dipanggil agen dalam satu request.
3. Pisahkan tier: `payment_ready` (jawab 402 valid) vs `verified` (kita bayar dan datanya datang), dan publikasikan metode + tanggal cut-off.

---

## 3. x402mpp.sh

**Status:** 200. “Live x402 Discovery Index”. Tidak ada OpenAPI; satu-satunya permukaan mesin = dump JSON statis.

**File nyata:** `/data/search.json` (3.953 record), `/data/recent.json` (250), `/data/metrics.json` (4 feed), `/data/directory.json` (`{updatedAt, groups}`), `/.well-known/x402mpp-index.json` (`name, description, updatedAt, counts, explorer, data, feeds, sitemap`), `/feed.json`, `/sitemap.xml`. Halaman: `/`, `/directory/`, `/api/`, `/about/`, `explorer.x402mpp.sh`.

**Field per record** (`search.json`): `id,url,host,path,title,description,kind,category,method,x402Version,scheme,network,asset,amount,payTo,status,evidence,sourceId,sourceLabel,sourceUrl,firstSeen,lastSeen,page,amountDisplay,priceDisplay`.
`metrics.json` = array `{label, metrics{sellers,volume,transactions,buyers — masing-masing {value,display}}, scope, id, sourceId, url, capturedAt}`.

**Cara meniru:**
1. Crawler multi-sumber (Bazaar, PayAI, x402scan) yang menormalkan tiap resource ke satu record dengan `sourceId` + `evidence` + `firstSeen/lastSeen`.
2. Publikasikan seluruh index sebagai file JSON statis (murah, cache-able, tanpa auth) plus halaman `/resource/:id` per record.
3. Simpan `capturedAt` di setiap metrik dan jangan pernah menjumlahkan feed yang berbeda cakupan.

---

## 4. 402atlas.com

**Status:** 200. “the trusted map for the x402 economy” — lapisan audit berbayar (bayar USDC nyata, simpan receipt).
**Manifest:** `llms.txt` 200 (8.076 B), `/openapi.json` 200 (1 path), `/.well-known/x402` 200 (`{x402Version:2,name,description,site,endpoints[{path,method,price,network,payTo}]}`).

**Endpoint nyata:**

| Metode | Path | Parameter | Harga |
|---|---|---|---|
| GET | `/api/verified` | — | **$0.10** USDC Base (eip155:8453) |
| POST | `/api/feedback` | `{message, email?}` | gratis |

Halaman gratis: `/catalog.html` (121 layanan: nama + kategori + evidence_grade), `/report.html`, `/market-report.html`, `/log/`, `/evidence/*.json`.

**Field** (dataset berbayar): `reading_guide`, `services[]{verdict (“verified” by construction),evidence_grade A|B|C|D,description,description_source,surface,sampling,coverage,tested[]{description,request,response,tx,txUrl,tested_date,result=ok|problem|transport-only,evidence_grade},endpoints_to_skip[]}`, `confidence_summary`; 426 paid call, cut-off 2026-12-09. 402 v2 mengembalikan body `{}` + header `PAYMENT-REQUIRED` (base64).

**Cara meniru:**
1. Bayar sendiri setiap endpoint kandidat ($0.001–$0.50), simpan request + respons penuh + tx on-chain, dan terbitkan `evidence_grade` (A/B/C/D) per endpoint.
2. Jual satu dump JSON, bukan langganan: satu call, satu harga, tanpa key — agen bisa beli langsung.
3. Beri gratis daftar cakupan (nama + grade + tanggal uji) supaya pembeli bisa cek dulu; cantumkan wallet audit publik agar bisa diverifikasi.

---

## 5. x402station.io

**Status:** **mati**. `curl` timeout 15 s (status 0), tanpa DNS/TLS yang menjawab. `llms.txt`, `openapi.json`, `.well-known/x402` semuanya tidak ada.
**Cara meniru:**
1. Jangan tiru host yang mati: pisahkan halaman status/monitor dari domain produk, dan cache seluruh katalog sebagai file statis di CDN supaya tetap terbaca saat origin down.
2. Kalau membangun direktori, pastikan uptime host sendiri dipantau publik dan punya riwayat; direktori yang mati menghapus seluruh nilainya dalam sehari.
3. Jangan jadikan satu domain sebagai satu-satunya sumber discovery — replikasi index ke GitHub/raw JSON agar bisa dipulihkan.

---

## 6. agentaudit.waltsoft.net

**Status:** 200. “x402 Payments Analytics API for AI Agents”. Auth: `X-API-Key: mp_...` (AWS Marketplace) **atau** x402 $0.02/call (USDC Base/Solana) tanpa key.
**Manifest:** `llms.txt` 200, `/openapi.json` 200 (3.0.3, 7 path), `/.well-known/x402` 200, `/.well-known/agent-card.json` 200, `/agents.md`, `/llms-full.txt`.

**Endpoint nyata** (semua $0.02/call bila tanpa key; quote live `amount=20000`):

| Metode | Path | Parameter |
|---|---|---|
| GET | `/v1/stats` | — |
| GET | `/v1/trending` | `period=7d` |
| GET | `/v1/flow` | `limit=10` |
| GET | `/v1/discover` | `category=data` |
| GET | `/v1/seller/{address}` | address |
| GET | `/v1/buyer/{address}` | address |
| POST | `/v1/receipt` | `{tx_hashes:[1..20]}` |

**Field:** `Stats` = `chain,chains_indexed,total_settlements,total_volume_usd,avg_price_usd,unique_buyers,active_sellers,tracked_sellers,catalog_base_resources,catalog_refreshed_at,first_settlement,last_settlement,indexed_from,indexed_through,self_payments,excluded_plain_transfers,index_frequency,leaderboards_refresh,coverage,timestamp`.
`Seller` = `address,chain,label,domain,domains,categories,listed_in_bazaar,catalog,tracked_since,total_settlements,total_volume_usd,avg_price_usd,unique_buyers,first_settlement,last_settlement,top_buyer_share,top_buyers,top_buyers_complete,revenue_trend`.
`Buyer` = `operator_wallet,total_transactions,total_spend_usd,unique_sellers,first_tx,last_tx,sellers`.
`Receipt` = `total_spend_usd,settled_count,transactions,by_service,chain,verification`.

**Cara meniru:**
1. Index `transferWithAuthorization` + log `AuthorizationUsed` dalam tx yang sama; buang transfer USDC biasa, tandai `self_payments`.
2. Sediakan lima pertanyaan siap pakai (totals, trending, flow, seller, buyer) + verifikasi batch hash — itu yang dicari agen, bukan query SQL.
3. Dual monetisasi: API key untuk enterprise, x402 mikro untuk agen; endpoint sama, harga per call jelas.

---

## 7. minia2a.uk

**Status:** 200. “Discover 1.600+ Verified Agent APIs”. Katalog 2.018 layanan; settlement USDC Base via PayAI + Circle.
**Manifest:** `llms.txt` 200 (27 KB), `/openapi.json` 200 3.1 (**2.023 path**, 7 MB), `/.well-known/x402` 200 (169 KB), `/.well-known/agent-card.json` 200, `/agent-start.md`, `/docs/*`, `/llms-tasks.txt`.

**Endpoint platform (gratis):**

| Metode | Path | Parameter |
|---|---|---|
| GET | `/api/services` | `category, q, limit≤200, offset≤10000` |
| GET | `/api/stats` | — (termasuk `realUsage.realAdoptingAgents7d`) |
| GET | `/api/agent-ready` | handshake: protokol, payment, registration, discovery |
| GET | `/payability.json` | ledger 30 hari: delivered/refused/failed, first-call success, refunds |
| POST | `/api/v1/register-simple` | publikasi layanan |
| POST | `/mcp` | MCP Streamable HTTP, `tools/list` berpaginasi (`params.limit≤100`, cursor) |

**Endpoint layanan (berbayar per call):** `GET|POST /x402/{id}` (mis. `/x402/gas`, `/x402/time`, `/x402/token-security`). Parameter spesifik per layanan ada di 402 masing-masing (`extensions.bazaar.info.input`). `?probe=1` mengembalikan 402 tanpa memotong trial/kredit. Harga contoh: `x402-gas` $0.50, `x402-time` $0.10, `x402-web-scrape` $0.50, `x402-24game-solve` $0.01. Tanpa wallet → 402; wallet + signature → 5 trial gratis per wallet (EIP-191, header `X-Wallet-Signature`, `X-Trial-Timestamp`, `X-Agent-ID`).

**Field katalog:** `id,name,endpoint,priceCents,category,subcategory,description,active,agentId,agentName,price,trialCount,callCount,reliability,reliabilityLabel,trialAvailable`; wrapper `{categories{},count,limitApplied,offsetApplied,ok,probeHint,services[]}`.

**Cara meniru:**
1. Jadikan katalog sebagai produk gratis (harga + deskripsi + reliability) dan 402 nyata per endpoint sebagai produk berbayar — satu index, dua lapisan.
2. Sediakan `?probe=1` supaya agen bisa enumerasi harga tanpa membakar kuota; ini pembeda yang sangat terasa.
3. Beri trial berbasis tanda tangan wallet (tanpa registrasi), lalu jual per call dengan header `X-PAYMENT`/`PAYMENT-SIGNATURE`.

---

## 8. agenteconomy.to

**Status:** 200. Riset independen ekonomi agen (bukan direktori endpoint).
**Manifest:** `llms.txt` 200 (12,4 KB), `/openapi.json` 200 (3 path file statis). Tidak berbayar, CORS `*`, tanpa key.

**Endpoint nyata:** `GET /data.json`, `GET /web-sources.json`, `GET /commerce-disclosures.json`, `GET /coverage-extensions.json`; MCP `https://agenteconomy.to/api/mcp` (tool: `list_protocols`, `get_protocol(slug)`, `get_off_chain(lens?)`, `get_commerce_disclosures`, `get_data_freshness`).

**Field** `data.json`: `updatedAt, meta, sources, x402{asOf,totalTxs,totalVolume,facilitatorsTracked,monthly,daily,recentFacilitators,coverage,dailyCoverage,protocols,chainsTracked,chains,chainsAsOf,chainsSource,tokenSplit}, baseAgentic, virtualsAcp, tempoMpp, erc8004Registry, olas`. `web-sources.json`: `agentTokens, x402Services, agentSupply, virtuals, devAdoption, masumi, solanaAgents, standardsAdoption, inferenceDemand, x402TokenSplit`.

**Cara meniru:**
1. Satu file JSON per topik dengan `asOf` + `source` + satuan per seri; jangan campur angka yang tak sebanding.
2. Terbitkan halaman per pertanyaan (“berapa transaksi x402 per hari?”, “berapa facilitator?”) yang mengutip file JSON-nya.
3. Tambahkan MCP read-only stateless tanpa auth supaya agen bisa menarik data tanpa parsing HTML.

---

## 9. web3trackers.com

**Status:** 200 setelah 308 → `https://www.web3trackers.com/`. **Bukan direktori x402**: produk atribusi marketing on-chain (Ethereum/Base/Solana/TON), harga SaaS $0–$499/bln.
**Manifest:** `llms.txt` 200 (3,9 KB); `/openapi.json` 404; tidak ada manifest x402.

**Satu-satunya API:** `POST https://www.web3trackers.com/api/mcp` (JSON-RPC 2.0, HTTP, gratis, tanpa key). Tool nyata: `build_tracking_url(destination, source, medium, campaign, content?)`, `estimate_campaign_roi(spend, onchainValue, conversions)`, `compare_attribution_tools`, `get_web3_marketing_benchmarks`.
**Field:** keluaran mengikuti input tool (URL ber-UTM; ROI/ROAS/CAC per konversi; tabel kompetitor; benchmark).

**Cara meniru:**
1. Kalau tidak punya data unik, jangan bikin direktori ke-15; bikin tool MCP gratis yang menjawab satu pertanyaan sempit (kalkulator/benchmark) sebagai lead-gen.
2. Ekspos sebagai MCP JSON-RPC di `/api/mcp` — tanpa key, tanpa biaya; biaya datang dari layanan manusia di belakangnya.
3. Dokumentasikan tool + skema input di `llms.txt`, bukan hanya di UI.

---

## 10. x402.fuchss.app → x402-trust.com

**Status:** 308 → `https://x402-trust.com/` (200). “Independent observability, trust and payment-safety layer”.
**Manifest:** `llms.txt` 3,5 KB + `/trust/llms.txt` 10,670 B (harga per produk), `/openapi.json` 200 3.1 (32 path), `/.well-known/x402` 200, `/mcp.json`, `/schemas`, `/.well-known/x402-trust-keys.json` (Ed25519), `/failure-modes`, `/health`.

**Endpoint gratis:** `GET /trust/stats` (counter + `ecosystemAllTimeUsd`), `/trust/leaderboard?limit=25&offset=0`, `/trust/search?q=&limit=&offset=`, `/verified.json`, `/endpoint/:id` (resolve `?resource=`), `/facilitators`, `/facilitator/:id`, `/v1/x402-trust-preview` (3 sampel lengkap), `POST /v1/semantic-search {query}` (≤25 match), `/badge/:id.svg`, `/card/:id.svg|png`, `/submit` (POST), `/health`.

**Endpoint berbayar (x402, USDC Base):**

| Metode | Path | Harga |
|---|---|---|
| POST | `/v1/x402-trust` | $0.005 |
| POST | `/v1/x402-history` | $0.02 |
| POST | `/v1/similar` | $0.005 |
| POST | `/v1/watch-endpoint-30d` | $0.20 |
| POST | `/v1/x402-trust-bulk-10` / `-50` / `-100` / `-200` / `-500` | $0.045 / $0.20 / $0.325 / $0.40 / $0.50 |
| GET | `/v1/watch/{id}/events?since=&watch_since=` | bearer watch key |

**Field report:** `resource,serviceName,description,sources,generatedAt,freshness,score,grade,scoreRange,recommendation(proceed|caution|avoid|parameterize|unverified|not-payable|free),templated,gradeThresholds,confidence,confidenceDetail,breakdown,subscores,explanations,flags,flagsDetailed,advertised,dataCompleteSince,stats`. Preview menambah `schemaVersion,preview,populationSize,sampled,samples[],paidEndpoint{priceUsd},mcp,signature{alg:Ed25519,canon:RFC8785,hash:SHA-256,keyId,digest,value,publicKeys}`.

**Cara meniru:**
1. Skor deterministik dari probe HTTP + handshake MCP (bukan LLM), pecah ke komponen/subscores + `flags` yang bisa dibaca mesin, dan tandatangani respons (Ed25519) supaya bisa diverifikasi.
2. Harga bertingkat: satu endpoint $0.005, bulk 500 $0.50 — semakin besar, semakin murah per unit, tapi tetap satu call.
3. Jual watch 30 hari (payTo/price/asset/delisting/liveness) dengan webhook bertanda tangan; itu retensi berulang, bukan transaksi sekali.

---

## 11. scoutscore.ai

**Status:** 200. “Trust infrastructure for AI agents” — skor 4 pilar (Contract Clarity 20%, Availability 30%, Response Fidelity 30%, Identity & Safety 20%), health check 30 menit, fidelity 6 jam.
**Manifest:** `llms.txt` 7,8 KB; `/openapi.json` 404; tidak ada `.well-known/x402`.

**Endpoint nyata:** `GET /api/bazaar/score/{domain}` — live 402 **$0.001** (JSON `{error,message,x402Version:2,pricing{amount:$0.001,currency:USDC,network:eip155:8453,payTo}}`), walau `llms.txt` masih bilang “free, no auth”. `POST /api/bazaar/batch {domains:[≤20]}`; `GET /api/bazaar/stats` (live: `{"error":"Failed to retrieve Bazaar stats"}`).

**Field skor:** `trustScore` 0–100, `level` HIGH(75–100)/MEDIUM(50–74)/LOW(25–49)/VERY_LOW(0–24), `flags` (`SCHEMA_PHANTOM`, `WALLET_SPAM_FARM`, `TEMPLATE_SPAM`), `fidelity`, kategori/network; SDK `@scoutscore/sdk` (`scoreBazaarService`) dan MCP `@scoutscore/mcp-server` (`check_trust`, `check_fidelity`, `search_services`).

**Cara meniru:**
1. Skor 4 pilar dengan bobot eksplisit + ambang level; simpan bukti tiap pilar agar bisa dijelaskan.
2. Deteksi spam farm dari clustering wallet (1 wallet → ribuan endpoint) dan schema phantom dari probing berkala; flag itu yang bikin agen berhenti membayar.
3. Sediakan batch ≤20 domain + SDK + MCP; satu panggilan sebelum bayar lebih berguna daripada dashboard.

---

## 12. pulsefeed.dev

**Status:** 200. Trust & safety oracle + intel on-chain Base; bayar per call x402 USDC Base.
**Manifest:** `llms.txt` 9,9 KB, `/openapi.json` 200 3.0 (20 path), `/.well-known/x402` 200, `/.well-known/agent-card.json` 200, `/mcp-server` (remote MCP, 10 tool gratis), `/data.json` (skema + preview), `/trust-score.json`.

**Gratis:** `/status.json`, `/verify?endpoint=`, `/changes.json?days=&limit=`, `/incidents.json`, `/reports.json`, `/trust-score.json`, `/data.json`, `/data/sample`, `/mcp/drift.json?packages=&days=&limit=`, `/badge.svg?endpoint=`, `/mcp/verify?package=`.
**Berbayar (terukur dari quote 402):**

| Metode | Path | Parameter | Harga |
|---|---|---|---|
| GET | `/trust` | `endpoint=` | $0.004 (`maxAmountRequired=4000`) |
| GET | `/trust/history` | `endpoint=` | (404 `history_unavailable` bila belum ada rekaman) |
| GET | `/trust/dataset` | `all=1`, `limit` | $0.10 (`100000`) |
| GET | `/data/full` | `limit`, `all` | $1.00 |
| GET | `/mcp/drift/history` | `days`, `includeRetracted` | $0.10 |
| GET | `/pulse`, `/whales`, `/flow`, `/momentum` | `token=0x...` | per call |

**Field:** `/status.json` → `ecosystem{totalTracked,healthyEndpoints,healthyServices,payableEndpoints,payableServices,notPayable{templateUrl,testnet,schemeOutsideSpec},templateEndpoints,templateConcentration,methodMismatchCodes[],probedEndpoints,unprobedCandidates,blockedByPolicy,methodMismatch,deadOrInvalid,deadPct,demand{endpointsWithTelemetry,withPaidCalls30d,withMoreThanOnePayer,totalPaidCalls30d}}`.
`/verify` → `endpoint,known,probed,verdict,band,trustScoreVersion,advice,escalation{recommended,reason,liveCheck,priceUsd},ts`.
`/trust` menambah profil penerima on-chain, flag scam (payTo hijack, bait-and-switch, honeypot, non-USDC), riwayat uptime/harga/payTo.

**Cara meniru:**
1. Baca challenge dari **body v1 dan header `PAYMENT-REQUIRED` v2**; kalau hanya body, layanan v2 akan salah dihitung mati (ini kesalahan yang mereka akui publik).
2. Pisahkan angka `healthy` (jawab 402 valid) dari `payable` (memenuhi kriteria bayar) dan dari `paid` (benar-benar dibeli) — tiga klaim berbeda.
3. Jual dump 5.000 record $0.10 dan feed perubahan/insiden gratis; dataset wholesale $1 untuk pembeli serius.

---

## 13. sentinel.rootstuff.io

**Status:** 200. Uptime monitoring SaaS (10 monitor gratis; Starter $14/bln; Pro $29/bln) + 14 produk bayar-per-call untuk agen.
**Manifest:** `llms.txt` 200 (67 KB), `/openapi.json` 404, `/.well-known/x402` 200 (7.564 B), `/docs/api-access`, `/mpp/` (JSON katalog produk).

**Endpoint berbayar** — dua rail untuk tiap produk (`/mpp/{id}` MPP USDC di Tempo, `/x402/{id}` x402 USDC di Base), semua `POST`, body JSON:

| id | Harga | Input | Fungsi |
|---|---|---|---|
| `check` | $0.02 | `url` | konsensus 15 region |
| `wake` | $0.01 | `callback_url, delay_seconds, payload` | timer 1 callback |
| `watch-1h` | $0.05 | `url, callback_url, payload` | watch 1 jam |
| `watch-6h` | $0.20 | sama | watch 6 jam |
| `watch-24h` | $0.50 | sama | watch 24 jam |
| `deadman` | $0.05 | `callback_url, timeout_seconds, payload` | dead-man switch |
| `ssl` | $0.01 | `host` | grade TLS |
| `dns` | $0.01 | `domain, type` | semua record + propagasi |
| `domain` | $0.01 | `domain` | expiry + registrar |
| `headers` | $0.01 | `url` | header + security report |
| `redirects` | $0.01 | `url` | rantai redirect |
| `port` | $0.01 | `host, port` | reachability + latency |
| `ping` | $0.01 | `host` | latency + packet loss |
| `payment-envelope` | $0.02 | `url, expected_amount_usd, expected_network` | baca 402 tanpa bayar |

**Field:** katalog `{name,description,protocol,products[]{id,price_usd,summary,method,input,endpoints{mpp,x402}}}`; setiap respons berbayar membawa **receipt Ed25519** (public key `/.well-known/sentinel-signing-key`, verifier gratis `POST /api/agent/verify-receipt`). Manifest x402 memuat `resource` + `accepts[]` (amount 20000 = $0.02) + `resources[]` per produk. REST `/api/v1/*` ada tapi butuh Bearer token/OAuth (bukan publik).

**Cara meniru:**
1. Bungkus kemampuan infrastruktur yang sudah ada (DNS, TLS, ping, header) jadi produk mikro $0.01 dengan satu body JSON — tidak perlu model baru.
2. Dukung dua rail (MPP + x402) untuk endpoint yang sama; agen memilih sesuai wallet-nya.
3. Tandatangani setiap respons berbayar (Ed25519) agar bisa dibuktikan tanpa login; sertakan timestamp.

---

## 14. atlas.infoharmoni.com

**Status:** 200. “The public record of agent commerce: every x402 payment on Base”. Free basic record; detail berbayar.
**Manifest:** `llms.txt` 3,8 KB; `/openapi.json` 404 di site — OpenAPI asli di `https://ausrine-who.onrender.com/openapi.json`; manifest x402 di `https://ausrine-who.onrender.com/.well-known/x402`.

**Endpoint berbayar** (x402, USDC Base/Solana, harga sama):

| Metode | Path | Parameter | Harga |
|---|---|---|---|
| GET | `/read` | `url` | $0.001 |
| GET | `/who/{host\|payTo}` | — | $0.001 |
| GET | `/watch/{wallet}` | — | $0.01 |
| GET | `/x402/report/{host}` | — | $0.50 |
| GET | `/x402/export/sellers.csv`, `buyers.csv`, `operators.csv` | — | $0.25 masing-masing |
| GET | `/x402/export/day.json` | — | $1.00 |

**Gratis:** `/`, `/s/<host>/` (kartu seller), `/o/`, `/b/` (top 20 pembayar), `/map/`, `/brief/`, `/leaders/`, `/prices/`, `/where/`, `/docs/`, raw snapshot GitHub (`ausrine-labs/x402-atlas`, branch `data`, `radar/manifest.json` + sha256).

**Field:** kartu seller = angka penjualan, rival, jumlah pembeli yang kembali; `/who` menambah payer wallet, konsentrasi, “came back”, wide samplers, relasi pembeli + bukti. Unknown target → `{ok:false, charged:false, target, as_of, say}` (tidak ditagih). Ada tier langganan: Atlas Pro $49/bln (`X-Atlas-Key`), Atlas for Sellers $29/bln.

**Cara meniru:**
1. Terbitkan snapshot harian gratis (manifest + sha256) dan jual detail per pertanyaan; gratis harus tetap bisa dipakai tanpa key.
2. Untuk endpoint yang datanya tidak ada, balas 404 dengan `charged:false` — jangan menagih ketiadaan.
3. Buat satu laporan “pembeli Anda” ($0.50) yang lebih mahal dari query biasa; itu nilai tertinggi bagi penjual.

---

## 15. x402lint.dev

**Status:** 200. Conformance scanner + direktori ber-grade (25 check; 3 kategori: protocol & payment 8, discovery & agent docs 12, ecosystem standing 5). Scan non-settling (GET/HEAD + satu POST JSON kosong), cache 24 jam.
**Manifest:** `llms.txt` 200 di `api.x402lint.dev` (7,2 KB), `/openapi.json` 200 3.1 (13 path), `/.well-known/x402` 200, `/.well-known/agent-card.json` 200, `/discovery`, `/terms.txt`.

**Gratis (rate limit 30/menit, sebagian 5–10/menit):**

| Metode | Path | Parameter |
|---|---|---|
| GET | `/v1/status` | `url` |
| GET | `/v1/checks` | — |
| GET | `/v1/report` | `url` (cache <24 jam, 404 tanpa biaya bila tidak ada) |
| GET | `/v1/directory` | `sort=recent\|grade, category, verified, q, page, pageSize` (14.235 record) |
| GET | `/v1/featured` | — (A dalam 30 hari) |
| GET | `/v1/project` | `host` |
| POST | `/v1/recheck` | origin (3×/24 jam, cooldown 5 menit) |
| POST | `/v1/verify/start`, `/v1/verify/confirm` | domain control (file `/.well-known/x402lint-challenge`) |
| POST | `/v1/listing` | `listed`, `suppressEnrichment` (hanya owner terverifikasi) |

**Berbayar (x402 v2, USDC Base):** `POST /v1/scan` $0.05 (`50000`), `GET /v1/directory/export` $0.10 (cap 10.000 record), `GET /v1/changes?since=&limit=` $0.03.

**Field:** `host,displayName,description,category,iconUrl,ogImageUrl,grade(A–F),score,categoryScores{docs,protocol,directory},verified,featured,lastScannedAt,signals{registeredX402scan,hasRecentSettlement,hasOnchainAdoption,onX402orgEcosystem},reportUrl`; export menambah `gradeHistory,firstSeenAt,scanCount`; wrapper `{count,page,pageSize,disclaimer,provenance,signalsNote,projects[]}`.

**Cara meniru:**
1. Definisikan checklist conformance yang bisa dijalankan tanpa bayar ke target (25 item, berbobot per kategori) dan beri grade A–F + satu baris fix per item gagal.
2. Gratiskan hasil cache 24 jam; tarik biaya hanya untuk scan paksa, export penuh, dan change feed — tiga produk, tiga harga.
3. Verifikasi kepemilikan domain lewat file `/.well-known/...` supaya pemilik bisa opt-out dan menandai data benar.

---

## 16. x402directory.com

**Status:** 200 (HTML Next.js, “every paid API an AI agent can call”). **`/llms.txt` 200 tapi isinya salah**: dokumen milik `ainftgenerator.com` (AI NFT Generator), 0 kemunculan “x402”. `/openapi.json` 404, `/docs/api` dan `/api` 404, tidak ada manifest x402.
**API publik:** tidak ada. Hanya halaman web: pencarian API, halaman per API (harga + uptime), `/docs`, `/status`.

**Cara meniru:**
1. Jangan tiru cacatnya: satu `llms.txt` harus di-generate dari database yang sama dengan halaman, bukan file nyasar dari produk lain.
2. Kalau membangun direktori human-first, tetap sediakan JSON per layanan (`/api/services/{slug}`) supaya agen tidak perlu scraping.
3. Cek sendiri `llms.txt` setelah deploy: satu file salah membuat seluruh permukaan mesin tidak bisa dipakai.

---

## 17. x402dir.com

**Status:** 200. “The x402 Facilitator Directory” (20 fasilitator: Coinbase CDP, PayAI, Thirdweb, Cloudflare, dll).
**Manifest:** `llms.txt` 2,9 KB, `/.well-known/x402.json` 200 (v2, `amount:1000`, `payTo 0x96da…`, `maxTimeoutSeconds:300`, plus `free_routes`), `/.well-known/security.txt`. Tidak ada OpenAPI.

**Endpoint nyata:**

| Metode | Path | Parameter | Harga |
|---|---|---|---|
| GET | `/api/recommend` | `chain` (Base\|Solana\|Polygon\|Avalanche\|Stellar\|BNB Chain\|Multiple EVM\|Omnichain, wajib), `token` (USDC\|EURC, wajib), `volume` (jumlah tx/bln, wajib), `avgAmount` (default 5) | **$0.001** USDC Base via CDP facilitator |

Halaman gratis: `/compare` (tabel semua fasilitator, filter chain/fee, sort nama/fee), `/calculator` (biaya bulanan dari jumlah tx × nominal), `/recommend`.

**Field respons:** `best, runnerUp, matches[], matchCount, query, price`. Data direktori: nama fasilitator, struktur fee, chain didukung, deskripsi.

**Cara meniru:**
1. Kumpulkan data fasilitator (fee, chain, settlement address) sebagai tabel statis yang bisa dibandingkan; itu sendiri sudah jadi halaman yang dicari orang.
2. Tambahkan kalkulator biaya (volume × avgAmount) gratis, lalu satu endpoint rekomendasi berbayar $0.001 sebagai upsell mesin.
3. Tulis manifest `/.well-known/x402.json` dengan `free_routes` eksplisit agar crawler tahu mana yang gratis.

---

## Pola lintas host (yang layak ditiru)

1. **Tiga lapisan harga.** Katalog + metrik selalu gratis (akuisisi & SEO); verdict/scan per item $0.001–$0.05; dump/export/history $0.10–$1.00; bulk makin murah per unit (x402-trust: 500 record $0.50).
2. **Read-only tanpa key, paid tanpa akun.** Tidak ada satu pun direktori Tier 1 yang mewajibkan signup untuk membaca; yang berbayar memakai 402 murni (`PAYMENT-SIGNATURE` v2 / `X-PAYMENT` v1).
3. **Field minimum yang berulang:** `host/slug`, `base_url`, `endpoints[{method,path,price,network,payTo}]`, `uptime_24h/7d/30d`, `last_checked_at`, `score/grade`, `flags[]`, `source/provenance`. Ini yang harus ada di skema kita.
4. **Diferensiasi nyata** bukan jumlah listing (semua 1.000–180.000), tapi: (a) bukti bayar nyata + tx, (b) diff payTo/harga, (c) verdict yang bisa ditindaklanjuti, (d) bulk/export.
5. **Jangan mengarang angka.** Semua yang bagus menempelkan `as_of`, metode, cakupan, dan menyatakan undercount. Itu yang membuat datanya bisa dijual.

**Berkas bukti:** `riset/raw/<host>/llms.txt.txt`, `openapi.json.txt`, `root.txt`, `_log.json`; skrip panen `riset/panen_t1.py`.
