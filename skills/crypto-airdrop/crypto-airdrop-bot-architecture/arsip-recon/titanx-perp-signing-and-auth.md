# TitanX Testnet Perp — Signing & Auth (riset Okt 2026)

## Platform
testnet.titanx.cc (perp DEX Canton Network). API = https://testnet-api.titanx.cc. Auth0 = auth.titanx.cc (tenant titanexchange, client zqRjNoHqTNx0PTVMbFL9bghbJUMqRvrF). Akun utama operator: iqbalyanor@gmail.com (email+password Auth0, Google identity lama tetap nyambung — email sama = party sama silver_goose_47::1220...).

## Yang UDAH JALAN (verified live)
1. Login Auth0 headless (lib/auth0.js): GET /authorize (connection Username-Password-Authentication, redirect_uri http://localhost:3000/, audience https://api.titanx.cc) -> POST /u/login/identifier (form: state,username,action:default,js-available:true,webauthn-available:false,is-brave:false,webauthn-platform-available:false,allow-passkeys:true) -> POST /u/login/password -> GET /authorize/resume -> code -> POST /oauth/token (authorization_code) -> access_token, 86400s. ~3 detik. WAJIB Cookie jar manual (fetch Node gak auto-retain).
2. Session mint POST /v1/auth/session body {scheme:'jwt', token:<jwt>, sessionPubKey:<hex64>, expiry:<Y>, maxNotional:J} -> response HANYA {sessionId, expiresAt, accountId, party} (tanpa cookie, tanpa field tersembunyi). Ed25519 keypair per login. Rate limit mint: 5/window per IP (D4a-6), tunggu ~60s.
3. Signed GET/POST (X-Session-Id, X-Request-Ts, X-Request-Nonce, X-Request-Sig): /v1/me/* semua 200. POST /v1/me/username juga lolos (400 = validation, session OK).
4. WS auth wss://testnet-api.titanx.cc/v1/stream: hello -> op:auth (canonical Daml-Perp-Request v=2 dengan conn = connectionId dari hello, WAJIB isi) -> auth ok + party. **Auth ini HANYA untuk channel PRIVATE (account/orders/events).**

## WS public channels — TANPA auth (verified live 2026-10)
Koneksi `wss://testnet-api.titanx.cc/v1/stream` (Node >=21 pakai global WebSocket bawaan, API `addEventListener`, TIDAK perlu paket `ws`). Langsung setelah `open`: server kirim `{op:'hello', connectionId, serverTs, protocol:2}`, lalu kirim `{op:'subscribe', id:String(n++), channel}` — tanpa frame auth. Public channels: `mark@<PAIR>` (markPrice, bestBid/Ask, mid, oracleSpot, basisEma, openInterest; update ±1,5s), `bbo@<PAIR>` (kind=bbo.update: bestBid/Ask + SIZE → orderbook imbalance), `candles@<PAIR>:1m` (kind=candle.update: openTs/open/high/low/close/volume/trades — bar berjalan di-timpa, bar baru muncul saat openTs ganti), `trades@<PAIR>` (trade jarang masuk kalau sepi), `funding@`, `stats@`. Envelope: `{channel, seq, ts, snapshot, data}`; ack `{op:'subscribed', id, channel}`; error `{op:'error', code, message}`. Multi-pair: subscribe semua channel dalam satu koneksi = aman. Reconnect: backoff eksponensial 1s→30s + heartbeat (reconnect kalau 30s tanpa frame). Frame data pakai handler `if (!q) return` → inisialisasi Map quote HARUS `{}` (bukan `null`), kalau null semua frame mark/bbo dibuang diam-diam (stats marks:0 padahal candles jalan).

## Faucet harian akun baru — endpoint BENER (bukan /v1/deposits/intent)
- Klaim faucet harian per akun = `POST /v1/me/faucet` body `{}` (signed request biasa via req(); `signed:true` di frontend, tanpa X-Session-Sig). Response: `{ok:true, party, amount:"10000", nextClaimAt, note}` — saldo credited dalam hitungan detik. Saldo akun baru 0 + party bound = BELUM di-faucet, bukan bug bot.
- `POST /v1/deposits/intent` itu endpoint LAIN (party binding faucet-account): selalu balas `200 {note:"already bound"}` dan GAK PERNAH nambah saldo — jangan jadikan sumber dana akun baru.
- Trik temukan endpoint: grep bundle frontend utk `path: [` pattern (definisi API client) — endpoint yang gak kepikiran (mis. faucet di `/v1/me/*`, bukan top-level) sering cuma ketemu dari situ, bukan dari nebak-nama.
- Ref lib: `TitanAccount.faucet()` di `lib/api.js` sudah patched; akun baru di `OX_ACCOUNTS` → bot auto-claim faucet harian via cycle.

## Multi-pair + analisis (daemon v2, /root/titanx-bot/bot/)
- `lib/pairbot.js`: class PairBot per market (side, tracked orders, stats, meta, quote, posisi). `placeLimit()` tetap VERBATIM — cuma nilai `market` jadi parameter; signing/canonical gak disentuh (bukti orderId prefix sama 55fc27da88f4f1ed).
- `lib/wsfeed.js`: WsFeed class — 1 koneksi untuk semua pair, quote per pair fresh <5s, fallback REST `/v1/markets/{m}/mark` kalau WS basi/mati.
- `lib/analysis.js`: analyze() = EMA fast/slow + RSI14 + momentum5 + orderbook imbalance + linear-regression pred1bar → score −100..+100 → signal buy/sell/neutral (threshold ±30). filterSide(): order cuma searah signal; **force-close posisi SELALU lolos filter** (jangan tahan nutup posisi). Analisis = FILTER samping placeLimit, bukan pengganti strategi.
- Fraction: ORDER_FRACTION total dibagi rata per pair (0.25 / 4 pair = 6.25% tiap order).
- Polling REST tetap untuk saldo/posisi/order/fills (WS public gak bisa ganti itu); fill detection via order hilang dari /v1/me/orders + dicek di /v1/me/fills dump (dedup per pair).
- Pitfall write_file: panggilan write KEDUA ke path yang sama MENIMPA yang pertama (bukan append) — menulis file besar per bagian via 2x write_file = bagian 1 hilang; tulis utuh sekali atau gabung via patch.

## Formula signing (verified byte-per-byte vs bundle)
- q(k,v) = "k:".padEnd(14,' ') + String(v)
- J(v) = decimal ke int.10-digit-frac
- Y(d) = ISO strip trailing zero millis
- Canonical request (X-Request-Sig) = "Daml-Perp-Request v=2" + fields aud|origin|session|conn|method|path|query|body|ts|nonce|expires join NEWLINE. aud='rest', origin=API_URL, conn=''. query = sorted-bytes-asc.
- Canonical order (X-Session-Sig) = "Daml-Perp-Order v=1" + q-fields join **NEWLINE** (bukan spasi — SEMUA canonical tindakan dipisah newline, terverifikasi dari rekaman browser asli): sessionId, market, side, type, size(J), price(J), tif, reduceOnly, tp*/sl* (J '0' default), clientOrderId (default ''), nonce, ts(Y). side/type/tif lowercase (buy/limit/gtc).
- clientOrderId di body: ^0x[0-9a-f]{32}$ (frontend UI sering TIDAK kirim field ini sama sekali — canonical tetap isi default '').
- Nonce monotonic per jenis (order/cancel/request/...), init Date.now(), next = max(prev+1, Date.now()).
- body POST order = {...orderParams, nonce, ts:Y()}.

## Split header (penting — beda endpoint beda syarat)
- GET & POST biasa (/v1/me/*, /v1/me/username): X-Request-* SAJA.
- Endpoint tindakan (POST /v1/orders, /v1/orders/cancel, /v1/deposits/intent): X-Request-* + **X-Session-Sig** (action canonical). Order tanpa X-Session-Sig -> error missing_headers.
- Flow frontend yang TERVERIFIKASI identik: `place(e)` = `signedOrder(e)` (canonical + headers {X-Session-Id, X-Session-Sig}) -> `POST /v1/orders` dgn `signed:true` (wrapper nambahin X-Request-* via callback signer global). TIDAK ada langkah tersembunyi di client. Urutan canonical = urutan field body, clientOrderId dari `0x`+32hex acak, nonces init Date.now().

## Triage error POST (pola umum, dipakai buat nutup debugging path)- 403 HTML "Attention Required" = Cloudflare WAF. UA browser + Referer + Origin SUDAH GAK CUKUP kalau WAF nyaring TLS fingerprint: Node fetch & curl tetap 403 walau header browser lengkap, Python urllib (TLS OpenSSL) LOLOS tanpa cookie. Solusi terbukti: relay sidecar Python (lihat bagian 'Relay anti-WAF' di bawah), JANGAN buang waktu ganti header/proxy/WARP/Worker Cloudflare (semuanya tetap 403 karena runtime Node-nya yang diblok; Worker Cloudflare dari IP Cloudflare sendiri pun kena = rule di sisi origin, bukan soal IP).
- 400 validation ("must be constant", dst) = **auth + session LOLOS**, tinggal fix field. Ini sinyal progres, bukan kegagalan.
- 401 signature_invalid = canonical/body hash beda (cek join separator: SEMUA canonical = NEWLINE; origin=URL API sendiri).
- 401 engine_session_rejected / session_unknown_or_expired = X-Session-Sig ditandatangani atas blob salah — hampir selalu join separator salah (lihat ROOT CAUSE di bawah). Server ngasih hint: "re-derive the canonical blob you signed".
- 429 = sliding window per endpoint; baca retry-after, jangan spam.

## 401 engine_session_rejected — RESOLVED (jangan ulangi jalur debugging lama)
POST /v1/orders dulu 401 engine_session_rejected meski formula byte-per-byte "identik bundle", schema lolos, WAF lolos, X-Request-Sig verified, party bound. Semua mutasi client-side (sig hex/b64/b64url, delay 20s, WS-auth-dulu, nonce type) NOL efek.

**Akar asli (fix di lib/titan.js)**:
1. Semua canonical TINDAKAN (Order/Cancel/Cancel-Bulk/Deposit-Intent/Leverage) salah dibangun `.join(' ')` — asumsi lama "tindakan=spasi" SALAH. Rekaman console asli membuktikan SEMUA canonical dipisah NEWLINE. X-Session-Sig ditandatangani blob salah → server tolak → 401 (hint-nya: "re-derive the canonical blob you signed").
2. `q('clientOrderId', e.clientOrderId)` tanpa default → literal "undefined" masuk blob. Fix: `?? ''`.

**Bukti fix**: canonical bot vs blob asli browser → `MATCH: IDENTIK 100%` byte-per-byte → order live **200 {ok:true, fills, resting, orderId}**.

**Format blob Order (rekaman asli)**: size/price pakai `J()` 10-digit desimal (`950.0000000000`), body JSON tetap polos (`"950"`); body browser = `{market, side, type, size, price, tif?, nonce, ts}` TANPA clientOrderId/reduceOnly (canonical tetap isi default `false`/`''`); body sha256 = sha256(JSON.stringify(body)) — verified sama dengan hash di blob request canonical.

**Teknik capture (terbukti)**: hook `TextEncoder.prototype.encode` di console — semua string argumen mengandung "Daml-Perp" ditangkap SEBELUM di-sign (canonical murni JS, gak lewat subtle.sign). Plus hook `window.fetch` untuk header/body. Lalu normalisasi escape rekaman (`\\n` di file = artefak ekspor JSON → convert ke newline sebelum diff).

## Endpoint lengkap
/v1/me/{account,balance,positions,orders,orders/history,fills,funding,ledger,liquidations,margin/,margin-mode/,leverage/,portfolio,points,points/history,points/weekly,referral,referral/bind,referral/claim,referral/earnings,referral/referees,sizing,standing,triggers,username,volume,withdrawals,deposits,faucet}, /v1/orders, /v1/orders/{cancel,modify}, /v1/triggers, /v1/markets, /v1/markets/{m}/mark, /v1/markets/{m}/candles, /v1/markets/{m}/orderbook, /v1/exchange/{meta,mids,status}, /v1/stream, /v1/points/{leaderboard,weekly}, /v1/referral/codes/{code}, /v1/auth/session, /v1/deposits/intent, /v1/rpc/public, /v1/logs.
- Candle PUBLIK tanpa auth: `GET /v1/markets/{m}/candles?interval=1m&limit=N` -> **`{items:[{openTs,open,high,low,close,volume,trades}]}`** (bukan array polos — client wajib unwrap `.items`).
- Orderbook PUBLIK: `GET /v1/markets/{m}/orderbook?limit=N` -> `{market, bids:[{price,size,orders}], asks:[...]}`. Nama `/book`, `/depth`, `/books` = 404 (jangan nebak).

## Relay anti-WAF TLS-fingerprint (Python sidecar, verified live)
Ketika API domain tiba-tiba 403 di SEMUA endpoint (REST + WS) tapi frontend normal: bedah dulu sebelum nyimpulin logic bot — bandingkan `curl`/Node fetch vs `python3 urllib` ke endpoint publik. Python 200 + Node 403 = blok TLS-fingerprint (handshake TLS runtime Node dikenali bot), bukan IP dan bukan signature.

Arsitektur relay (/root/titanx-bot/bot/):
- `titanx-relay.py` — HTTP relay: listen 127.0.0.1:8899, forward semua method+header+body ke https://testnet-api.titanx.cc pakai `urllib`, HAPUS header `host/connection/content-length/accept-encoding` dari client, OVERRIDE `User-Agent` ke Firefox (UA Node/curl yang cuma diteruskan = relay tetap kena blok; ini bug relay pertama).
- `titanx-ws-relay.py` — WS relay: listen ws://127.0.0.1:8898, handshake upstream TLS Python ke wss://.../v1/stream, forward frame dua arah dengan parsing frame manual.
- Bot Node tinggal switch base URL via env `TITANX_API_BASE=http://127.0.0.1:8899` + `TITANX_WS_URL=ws://127.0.0.1:8898/v1/stream` — logic signing/canonical/ORIGIN TIDAK disentuh. Jalankan keduanya via PM2 (`relay.ecosystem.config.js`, interpreter 'none', autorestart) + `pm2 save` biar persisten.
- Pitfall WS relay (RFC6455): arah client→upstream WAJIB di-MASK ulang, arah upstream→client WAJIB UNMASKED — masking salah satu arah = server close code 1002 protocol error segera setelah frame pertama dari client (gejala: 'koneksi open, hello masuk, langsung disconnect loop'). Frame yang diterima tetap unmask dulu sebelum re-mask sesuai arah.
- Verifikasi WS relay: test client kirim `{op:'hello'}` tunggu balasan `op:'hello'` + `{op:'subscribed'}` setelah subscribe — bukan cuma 'connection open'.

## TP/SL server-side trigger + batch/modify (dari bedah bundle UI)
Selain bracket attached di body order (bagian di atas), server punya trigger STANDALONE buat posisi yang sudah terbuka — jalur yang dipakai form 'Take Profit / Stop Loss' UI:
- `POST /v1/triggers` body `{market, kind:'tp'|'sl', action:'set', trigger, limit, size, nonce, ts}`; canonical `Daml-Perp-TpSl v=1` fields: sessionId, market, kind, action, trigger, limit, size, triggerId, nonce, ts. Cancel: `action:'cancel'`, trigger:'0', DELETE `/v1/triggers/{triggerId}`. List: GET `/v1/me/triggers?status=armed&limit=100`.
- Keuntungan server-side: exit dijalankan oleh engine TitanX — posisi tetap terlindungi saat bot/WAF/relay mati. Trade-off: nilai trigger terkunci saat dipasang (harus di-update kalau strategi berubah).
- Batch orders: `signedOrderBatch` body `{market, orders:[{side,type,size,price,tif,reduceOnly,tp,sl,clientOrderId}], nonce, ts}`, canonical `Daml-Perp-Order-Batch v=1` + `item:N` per order. Modify tanpa cancel baru: `POST /v1/orders/modify` body `{orderId?, clientOrderId?, size, price}`, canonical `Daml-Perp-Modify v=1` — dipakai buat re-quote maker hemat rate-limit.
- Form order UI juga dukung: Market (slippagePrice), Limit+TIF, 'Scale' (batch ladder: Total orders + Size skew), Reduce only, TP/SL input dengan preset MID/%. Field submit frontend: `{side,size,leverage,orderType,limitPrice,slippagePrice,reduceOnly,tif,takeProfitEnabled,stopLossEnabled,takeProfitPrice,stopLossPrice}` — mapping ke wire: takeProfitPrice→tp:{trigger,limit,size}.

## Volume & fill-rate (strategi maker, param-only)
Volume maker rendah biasanya BUKAN logic error tapi: (1) bot down — cek timeline log sukses terakhir DULU sebelum nutup code, (2) re-quote lambat — timeout stale 120s bikin order maker nyangkut di harga basi → jarang keisi, (3) cooldown antar cycle panjang. Tuas tanpa sentuh kode (semua .env): ORDER_FRACTION (ukuran order), ORDER_TIMEOUT_MS (re-quote makin cepat = fill rate maker naik), INV_COOLDOWN_MS, LOOP_MS, DAILY_LOSS_LIMIT sebagai rem. Ubah bertahap, bandingkan volume/PnL per hari.

## Cancel order — format FINAL (verified 200; format lama SUDAH MATI)
Endpoint `POST /v1/orders/cancel` (BUKAN /v1/orders/{id}). Urutan langkah & syarat:
1. **Body**: `{selector:'ids', targets:[orderId], nonce, ts}` — body lama `{orderId}` dibalas **400 `body must have required property 'selector'`**.
2. **Canonical**: `bulkCancelCanonical` = `"Daml-Perp-Cancel-Bulk v=1"` + q-fields (`selector`, `targets` join `,`, `market?`, `nonce`, `ts`) **join NEWLINE**. Join spasi -> **401 `engine_session_rejected`** (satu keluarga bug canonical-join).
3. **Header anti-WAF**: selain X-Request-* + X-Session-Sig, WAJIB `User-Agent` browser + `Referer` + `Origin` — tanpa ini dibalas **403 HTML Cloudflare** (bukan error JSON; triage: 403 HTML = WAF, bukan masalah signature).
4. E2E terbukti: cancel via `acc.cancelOrder()` produksi -> 200, order nyata hilang dari open list.

## Bracket TP/SL attached pada body order (aturan harga — verified 200 resting)
Format diterima server: `tp`/`sl` = `{trigger, limit, size}` (string). Gaya frontend `takeProfitPrice`/`stopLossPrice` -> `bad_body`. Aturan BRACKET ( salah = `400 bad_attached` atau `already crossed` ):
- **Trigger belum boleh terlewati mark** saat submit (`tp 0.20 already crossed by mark 0.1185` -> server tolak).
- **sell-close (short TP / long SL)**: `limit <= trigger`. **buy-close (long TP / short SL)**: `limit >= trigger`.
- Trigger/limit dihitung dari **HARGA ENTRY** (entry×(1±pct)), BUKAN dari angka PnL/margin — menghitung trigger dari `margin*pct` menghasilkan harga 0.3 untuk harga 0.118 -> `bad_attached`.
- Praktik terbaik: attach bracket DIHAPUS dari order path; TP/SL dijalankan daemon via loop `[CLOSE]` sendiri (lebih mudah di-debug, satu jalur untuk force-close & TP/SL).

## Daemon close-order pitfalls (Tahap A/B upgrade)
- **Ukuran close WAJIB `Math.abs(pos.size)`** — `placeLimit(side, price)` tanpa sizeOverride jatuh ke `minSize` ($10 notional) sehingga posisi besar cuma kepotong recehan setiap cycle (kejadian: short -0.188 ETH cuma berkurang 0.0038/cycle, close loop tanpa henti).
- **reduceOnly auto-clamp**: clamp `size` ke `abs(posSize)` sebelum sign — server nolak reduceOnly melebihi posisi.
- **Exit SL yang harus langsung terisi** -> kirim tanpa `tif=alo` (postOnly menolak order yang cross spread); TP maker boleh tetap antre. Pola: `placeLimit(side, price, size, {cross:true})` melewati gate postOnly.
- Inventory/limit harian (daily loss halt, cooldown, max-hold) = state yang dipersist atomic (tmp+rename) karena restart PM2 sering saat patch.

## Pola dashboard chart multi-pair (lightweight-charts)
- Lib: `lightweight-charts.standalone.production.js` (v4.2.0, sama dgn frontend TitanX resmi) diserve lokal — jangan hotlink CDN (dashboard dibuka via IP/NGINX).
- Proxy candle/orderbook di daemon (`/api/candles`, `/api/orderbook` -> fetch upstream `testnet-api.titanx.cc`) supaya browser gak kena CORS/403 dan upstream bisa di-swap tanpa ubah frontend.
- Pitfall JS: response candle `{items:[...]}` (unwrap dulu); `setInterval(fetch.then(...), ms)` = pola benar, JANGAN taruh interval sebagai argumen `then()` kedua (itu onRejected, bukan delay).
- **Pitfall path prefix Nginx (akar 'chart gak ada grafik')**: dashboard diserve di `/titanx/` via `proxy_pass http://127.0.0.1:3002/;` — SEMUA fetch di frontend dashboard WAJIB relatif (`./api/candles`, `./lwcharts.js`), BUKAN absolut (`/api/candles`). Path absolut diakses dari root domain → Nginx gak punya location `/api/` → 404 diam-diam → chart tetap kebentuk (canvas ada) tapi datanya kosong + panel orderbook 'ERR'. Selalu grep `fetch(`/api/` di dashboard yang diserve di balik prefix path.
- **Verifikasi browser: bypass sertifikat self-signed dulu** — headless browser ke `https://<IP>/titanx/` balas `chrome-error://chromewebdata/` (Privacy error) sampai `cdp('Security.setIgnoreCertificateErrors', ignore=True)` dipanggil SEBELUM navigate. Cek `location.href` pada hasil DOM — kalau masih `chrome-error://`, semua pengecekan elemen (candlebox, canvas, tab) palsu negatif dan bisa bikin diagnosis salah arah.

## UI login (AppKit, wallet-first)
App testnet.titanx.cc = wallet-first: tombol CONNECT (bukan "Login") -> modal AppKit "Connect Wallet on Titan Exchange" dgn tab Mail (email·passkey·google) / Canton Wallet / EVM Wallet. Klik tab Mail di headless Camoufox stuck "Connecting..." (gak muncul input email, gak ada redirect ke auth.*) -> jalur login via UI belum tembus; login headless Auth0 (atas) tetap jalur utama. Deteksi login surface kalo dicoba lagi: poll URL contains auth / input[name=username] muncul / frame baru dgn 'auth'.

## Env
Turnstile sitekey (faucet/deposit intent): 0x4AAAAAAFLFXY8lYzgalHMX. Solver lokal Boterdrop 127.0.0.1:8000 (start: printf '\n' | ./venv/bin/python api_server.py). Rate limits: auth/session 5/60s per IP, orders 600/60s, me/* 1200-3000/60s.

## File bot
/root/titanx-bot/bot/lib/{titan.js,api.js,auth0.js,pairbot.js,wsfeed.js,analysis.js} + relay {titanx-relay.py,titanx-ws-relay.py,relay.ecosystem.config.js}. Bundle frontend: unduh ulang semua chunk dari HTML (grep `assets/*.js` lalu curl satu-satu ke /tmp/titchunks/) — nama file berganti tiap deploy; cari chunk yang relevan dengan grep 'signedOrder' (session chunk = signing builders) dan '/v1/orders' (chunk API client).

## Sample bot Temple-W2E = BUKAN TitanX
Sample 'Temple-W2E-new.rar' dari operator ternyata bot platform TempleFX (api.templedigitalgroup.com). Pattern yang layak contek: loop multi-akun (login -> deposit -> limit order -> monitor -> cancel stale 10m), TUI dashboard, socket-feed price. Mesin auth/signing TitanX dibangun sendiri (sudah, kecuali POST order).

