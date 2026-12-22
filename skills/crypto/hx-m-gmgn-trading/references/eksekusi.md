# Eksekusi — quote, swap, order, gas, terbit token

Rute tulis = tanda tangan `GMGN_PRIVATE_KEY`; `--yes` butuh `GMGN_ALLOW_AUTOMATED_TRADES=1`.

## Gerbang pra-swap (wajib)

`gmgn-cli token security --chain <c> --address <output_token>`: `is_honeypot:"yes"` → **batalkan**
("HONEYPOT — swap dibatalkan"). `rug_ratio > 0.3` → peringatan merah + konfirmasi ulang eksplisit.
Override sah hanya bila user bilang sudah memeriksa; catat bahwa gerbang dilewati. DD penuh →
`references/contract-dd.md`.

## Quote

```bash
gmgn-cli order quote --chain sol --from <w> --input-token So11111111111111111111111111111111111111112 \
  --output-token <t> --amount 10000000 --slippage 30            # tanpa private key
gmgn-cli swap --chain sol --from <w> --input-token So111…1112 --output-token <t> \
  --amount 10000000 --slippage 30 --anti-mev
gmgn-cli swap --chain sol --from <w> --input-token <t> --output-token So111…1112 --percent 50
gmgn-cli multi-swap --chain bsc --accounts <w1>,<w2> --input-token <a> --output-token <b> \
  --input-amount-bps '{"<w1>":5000,"<w2>":5000}'
```
`--amount` (unit terkecil) **eksklusif** dengan `--percent` (persen token input, hanya bila input
bukan mata uang). `--slippage` 0–100 eksklusif dengan `--auto-slippage`. `--anti-mev` default nyala
di sol/bsc/eth, **tak didukung base**. `--priority-fee`/`--tip-fee` wajib di SOL bila memakai
`--condition-orders`; `--gas-price` wajib di BSC untuk itu. Maks 10 sub-order; `arc`/`stable` tanpa
`--condition-orders`.

```bash
gmgn-cli swap --chain sol --from <w> --input-token So111…1112 --output-token <t> --amount 10000000 \
  --slippage 30 --anti-mev --priority-fee 0.0001 --tip-fee 0.0001 \
  --condition-orders '[{"order_type":"profit_stop","side":"sell","price_scale":"100","sell_ratio":"100"},
                       {"order_type":"loss_stop","side":"sell","price_scale":"60","sell_ratio":"100"}]'
```
`order_type`: `profit_stop`/`loss_stop`/`profit_stop_trace`/`loss_stop_trace`; `price_scale` = % naik
(profit) atau % turun (loss); `sell_ratio` = % posisi; `drawdown_rate` wajib untuk `_trace`.
Strategi best-effort: swap tetap sukses walau pembuatan strategi gagal.

## Order

```bash
gmgn-cli order get --chain sol --order-id <id>
gmgn-cli order strategy list   --chain sol --group-tag STMix           # TP/SL/trailing
gmgn-cli order strategy list   --chain sol --group-tag LimitOrder --type history --limit 20
gmgn-cli order strategy create --chain sol --from <w> --base-token <t> --quote-token So111…1112 \
  --order-type limit_order --sub-order-type buy_low --check-price <harga> --amount-in 10000000 \
  --priority-fee 0.0001 --tip-fee 0.0001
gmgn-cli order strategy cancel --chain sol --from <w> --order-id <id> [--order-type limit_order|smart_trade]
```
`arc`/`stable` hanya `limit_order`; `--sell-param` wajib untuk `smart_trade`.

## Gas

`gmgn-cli gas-price --chain <c> --raw` → pakai langsung `low`/`average`/`high` (jangan menyusun dari
`suggest_base_fee`); prioritas hanya `*_prio_fee_mixed`; USD via `native_token_usd_price`; ETA via
`*_estimate_time`; anti-MEV SOL via `auto_mev`. EVM = harga satuan (pemakaian: v2 150K / v3 180K /
v4 200K / tak dikenal 200K, sebut "estimasi"); SOL/Tron = jumlah coin (tak dikali). Tier berbeda
>50× (normal 2–10×) = data rusak → "rujukan saja, isi manual".

## Ukuran

Urutan: `market search -q <CA|nama>` → `token info` + `token security` → `gas-price` → konfirmasi.
Tiga gerbang keras: volume, kedalaman, keamanan — **data hilang = tidak lulus**. Arah/volatilitas
bukan gerbang mati kecuali drawdown 5m ≥10% (hard stop tunggal); selain itu "degradasi eksekusi"
(limit @harga turunan / tunggu kondisi / perkecil) dan wajib ditulis. Slippage =
`2% + tax beli+jual + impact×1.5 + |5m|×0.5`, cap 15%. Degradasi → konfirmasi dua tahap (order, lalu
cara eksekusi). Kartu: jumlah persis dari user, slippage, anti-MEV, estimasi terima + impact, gas
tiga tier (biaya & prioritas terpisah, default P2).

## Cooking

```bash
gmgn-cli cooking stats --raw
gmgn-cli cooking create --chain sol --dex pump --from <w> --name "Doge Killer" --symbol DOGEK \
  --buy-amt 0.01 --image-url https://…/logo.png --slippage 30 --anti-mev --description "…" --raw
```
`--buy-amt` unit native (bukan terkecil). `--image` base64 eksklusif dengan
`--image-url`; salah satu wajib. `--dex`: sol `pump|bonk|bags`, bsc `fourmeme|flap`, base
`klik|clanker`, robinhood `trench|pons` — jangan menebak. `--raised-token` hanya pump (USDC), bonk
(USD1), fourmeme (USDT/USD1); bila memakai quote token, konversi `--buy-amt` ke native dulu.
`--anti-mev` hanya SOL.

Asinkron: `pending` → poll `order get` tiap 2 detik, maks 30 detik; mint di `report.output_token`
(hanya `state=30` + `status=successful`), bukan di respons `create`.
`confirmed` → tampilkan alamat + explorer; `failed`/`expired` → laporkan `error_status`, jangan ulang.
Field kurang: tanya satu per pesan.
