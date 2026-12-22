# TitanX server-side TP/SL triggers (/v1/triggers)

Reverse-engineered + verified live 2026-10-03 dari bundle frontend testnet.titanx.cc.
Gunanya: TP/SL dijalankan OLEH SERVER TitanX — posisi ditutup saat harga kena walau bot
mati / keblokir WAF (insiden bot mati 8 jam 2026-10-03). Bot tetap close manual sbg fallback.

## Endpoint
| Method | Path | Fungsi |
|---|---|---|
| POST | /v1/triggers | arm trigger (action='set') |
| DELETE | /v1/triggers/{id} | cancel trigger (action='cancel') — body WAJIB punya `market` + `kind` |
| GET | /v1/me/triggers | list trigger aktif (query `?status=armed&limit=100`) |

## Canonical X-Session-Sig (VERBATIM dari bundle, function `Lt`)
```
Daml-Perp-TpSl v=1
<q sessionId>
<q market>
<q kind>
<q action>
<q trigger>
<q limit>
<q size>
<q triggerId>
<q nonce>
<q ts>
```
q(k,v) = `${k}:`.padEnd(14,' ') + String(v). J(decimal) = pad 10 fraksi, strip leading zero,
panjang 1-4 char (mis. '0.12411', '127320', '0'). Y(ts) = waktu. JOIN NEWLINE.

## Pitfall KRITIS (semua ketemu live)
1. **trigger_price_off_grid** — harga trigger WAJIB **≤5 significant figures** (≤1 desimal,
   integer ok). `+n.toPrecision(5)` sebelum kirim. Contoh: BTC TP 127324.5 ditolak; 127320 lolos.
   SL CC dari entry 0.1238 -> 0.12361 (3 sig-fig) LOLOS.
2. **Cancel butuh `market` + `kind` di body** (400 "body must have required property 'market'").
   canonical cancel: market/kind DIISI, trigger/limit/size = '0'.
3. **acc.req gabung path+query TANPA '?'** — kirim query sebagai `'?status=armed&limit=100'`.
4. `limit` = harga eksekusi setelah trigger; pakai harga trigger (market-ish) biar pasti kekonversi.
5. `size` = ukuran posisi PENUH (String(Math.abs(pos.size))).
6. arm TP dan SL = 2 request terpisah (kind:'tp' dan kind:'sl'), 2 triggerId beda.

## Pola integrasi daemon (additive, jangan ubah logic lama)
- Flag env `INV_TPSL_SERVER=true` (default on).
- State per pair: inv.tpSlArmed (bool), inv.tpSlIds {tp,sl}, inv.tpSlPx {tp,sl}.
- Arm SEKALI per posisi (guard `!inv.tpSlArmed`) -> hemat rate limit; jangan arm tiap cycle.
- Sebelum close manual: cancel trigger dulu (biar tidak double-close).
- Kalau posisi hilang (size 0) tapi tpSlArmed true -> cancel sisa + reset state (kemungkinan
  trigger server yang nutup posisi).
- Kegagalan arm = log throttled 5 menit + fallback close manual TETAP jalan; bot tidak crash.

## Status verifikasi live (2026-10-03)
- arm TP jauh -> 200 triggerId, listTriggers items 1->2, cancel -> 200. FULL CYCLE OK.
- Daemon restart: 6 trigger armed (3 posisi x tp+sl), terverifikasi dari GET /v1/me/triggers.
- Setelah entry baru: CC-USDCX TP 0.12411 / SL 0.12361 armed; SL kepakai server saat mark turun
  ke 0.123716 -> posisi LANGSUNG tertutup + sell fill 0.12395 (jurnal `[CLOSE] STOP-LOSS`).

## Lever volume (Level 1, murni angka .env — nol ubah kode)
ORDER_FRACTION 0.5 (order ~$1.2K, 4 pair = ~$4.8K terpasang), INV_COOLDOWN_MS 90000,
ORDER_TIMEOUT_MS 45000, LOOP_MS 15000, DAILY_LOSS_LIMIT 75. Sebelumnya 0.25/300000/120000/30000/50.
Volume 24h live saat setup: 128.645 USDCX.
