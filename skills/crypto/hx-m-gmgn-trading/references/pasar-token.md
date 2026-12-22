# Pasar & token — perintah baca

## market

Sub: `kline`, `trending`, `trenches`, `signal`, `hot-searches`, `search`.
Rantai: kline/trending/trenches 7 (`sol bsc base eth robinhood arc stable`); signal 5; hot-searches
7 + hyperevm; search `--chain` opsional (omit = semua rantai).

```bash
gmgn-cli market kline --chain sol --address <mint> --resolution 1m \
  --from $(date -d '1 hour ago' +%s) --to $(date +%s) --raw
gmgn-cli market trending --chain bsc --interval 1h --order-by volume \
  --filter has_social not_wash_trading --limit 50
gmgn-cli market trenches --chain robinhood --type new_creation
gmgn-cli market trenches --chain sol --type near_completion
gmgn-cli market signal --chain sol --type price_spike          # maks 50 per grup
gmgn-cli market search --query pepe --chain eth --order-by weight
gmgn-cli market search --query <CA>                            # tanpa --chain: rantai yang dicari
gmgn-cli market search --query trump --chain sol --launchpad-platform pump --is-launched true --raw
```
Flag: `--resolution 30s 1m 5m 15m 1h 4h 1d` · `--interval 1m 5m 1h 6h 24h` · `--order-by` (volume,
swaps, marketcap, holder_count, price, change1h…) · `--limit` ≤100 · `--min-/--max-` (volume,
liquidity, marketcap, swaps, holder-count, renowned-count, smart-degen-count) · `--platform`.

Trenches: `new_creation` → `near_completion` → `completed`; `near_completion` selalu kembali di
`data.pump` apa pun `--type`. Respons: `data.rank[]`; `search` memberi `data.coins[]` + `data.wallets[]`
(`mcp` = market cap). Olah dulu. `hot_level` tak ternormalisasi.

**Filter kualitas** (tanpa panggilan tambahan): buang bila `rug_ratio > 0.3` / `is_wash_trading` /
`is_honeypot = 1`; curigai `smart_degen_count = 0`, `top_10_holder_rate > 0.2`, `liquidity < $10k`;
kombinasi kuat = `smart_degen_count ≥ 3` + `rug_ratio < 0.2` + `creator_close` + `liquidity > $50k`.

## token

```bash
gmgn-cli token info     --chain sol --address <mint> --raw
gmgn-cli token security --chain sol --address <mint> --raw
gmgn-cli token pool     --chain sol --address <mint> --raw
gmgn-cli token holders  --chain sol --address <mint> --limit 50 --order-by amount_percentage --raw
gmgn-cli token traders  --chain sol --address <mint> --limit 50 --tag smart_degen --raw
```
`--tag`: `smart_degen renowned fresh_wallet dev sniper rat_trader bundler transfer_in dex_bot
bluechip_owner`; hasil sedikit → coba tag lain. `--order-by`: `amount_percentage profit
unrealized_profit buy_volume_cur sell_volume_cur`.

Market cap tak dikirim: `price.price × circulating_supply`. Volume per jendela di `price`
(`volume_1m…24h`, `buys_*`, `sells_*`, `swaps_*`). `amount_percentage` rasio (0.05 = 5%).

**Kartu skor cepat** (setelah `security` + `info`, wajib bila user minta "aman tidak"):

| Field | ✅ | ⚠️ | 🚫 |
|---|---|---|---|
| `is_honeypot` | `no` | — | `yes` → **stop** |
| `open_source` / `owner_renounced` | `yes` | `unknown` | `no` |
| `renounced_mint` / `renounced_freeze_account` | `true` | — | `false` |
| `rug_ratio` | `<0.10` | `0.10–0.30` | `>0.30` |
| `top_10_holder_rate` | `<0.20` | `0.20–0.50` | `>0.50` |
| `creator_token_status` | `creator_close` | — | `creator_hold` |
| `buy_tax` / `sell_tax` | `0` | `0.01–0.05` | `>0.10` |
| `sniper_count` | `<5` | `5–20` | `>20` |
| `wallet_tags_stat.smart_wallets` | `≥3` | `1–2` | `0` (bearish, bukan hard stop) |

🚫 selain honeypot → peringatan kuat; 3+ ⚠️ tanpa 🚫 → riset lanjut, tanya user; mayoritas ✅ dengan
`smart_wallets ≥ 3` → lanjut holder/trader. `smart_wallets = 0` sendiri bukan hard stop. Skor penuh →
`references/contract-dd.md`.

Alur riset penuh: `info` → `security` → `pool` → cek panas → `holders`/`traders` → vonis; laporan
dalam menambah fundamental, keamanan, likuiditas, conviction, price action.
