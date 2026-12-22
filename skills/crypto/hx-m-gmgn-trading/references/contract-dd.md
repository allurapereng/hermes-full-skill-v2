# Skor due-diligence kontrak (0–100) + vonis

Baca-saja; API-key saja. Rantai: 9 (`sol bsc base eth arbitrum hyperevm robinhood arc stable`).

```
gmgn-cli token info     --chain <c> --address <t> --raw
gmgn-cli token security --chain <c> --address <t> --raw
gmgn-cli market kline   --chain <c> --address <t> --resolution 15m --raw
gmgn-cli market trenches --chain <c> --raw | <filter address>                  # Step 5B
gmgn-cli market trending --chain <c> --interval 24h --limit 100 --raw | <filter> # 5B
gmgn-cli portfolio stats --chain <c> --wallet <addr> --period 30d --raw        # Step 0
```
Trenches ±740 KB, trending ±228 KB — jangan dibaca mentah; cetak satu baris (`rug_ratio`, `age`),
dari baris pertama yang benar-benar memuatnya (`ABSENT` bukan nol).

## Step 0 ada catatan

`info.symbol` kosong = tak ada catatan → **jangan memberi skor** (`security.address` hanya gema).
Blok kosong juga bisa dompet: probe `portfolio stats`; `buy+sell>0` atau `pnl_stat.token_num>0` →
serahkan ke `references/wallet.md`. `portfolio info` bukan probe.

## Step 1 blok mana terisi

`stat` dinilai per token. Kosong → 8 metrik holder + `creator_created_count` = **9 cek ditahan**
dari denominator; sebut dengan kalimat biasa.

## Step 2 mode rantai

`sol`: `is_honeypot`/`is_open_source` **null by design**, jangan hard-stop/cap karenanya.
`renounced_mint` ≠ true → −25; `renounced_freeze_account` ≠ true → −20.
EVM (blok `security` terisi): `is_honeypot === true` → **stop, komposit 0** (kecuali Step 7);
`is_honeypot` hilang → cap 79; `is_open_source === false` → −15; hilang → cap 79;
`is_renounced === false` → −8.

## Step 3-5

**Tier satu field eksklusif: ambil baris terburuk, jangan dijumlah.**

Step 3 (kontrak): tax >10% −25 / >5% −10 · LP tak terkunci −12 (di `sol` hanya bila
`lock_summary.is_locked === false` **dan** `burn_status` ada dan ≠ `burn`; di 6 rantai EVM meme cukup
`is_locked === false` → −12 **dan cap 79**; `arbitrum`/`hyperevm` dilewati) · likuiditas <$10K
(termasuk 0 nyata) −15 / <$50K −6 · pool menyusut <50% dari `initial_liquidity` −10 ·
`stat.creator_created_count` ≥500 −18 / ≥200 −14 / ≥50 −10 / ≥10 −6 / ≥3 −3 ·
`image_dup_count > 0` −6 · candle <8 −12 / 8–23 −6. `buy_tax:"0"` = 0% nyata, `""` = tak terukur;
`initial_liquidity:0` = rasio tak bisa dihitung.

Step 4 (holder): `top_10_holder_rate` >50% −25 / >30% −14 / >20% −6 · `holder_count` <200 −12 /
<500 −5 · hanya bila `stat` terisi: `creator_hold_rate` >5% −20 / >2% −10 ·
`top_bundler_trader_percentage` >30% −20 / >15% −10 / >5% −4 · `top70_sniper_hold_rate` >15% −15 /
>5% −6 · `top_rat_trader_percentage` >5% −12 / >1% −5 · `top_entrapment_trader_percentage`
>50% −22 / >20% −16 / >5% −10 · `bot_degen_rate` >70% −12 / >50% −6 · `fresh_wallet_rate` >50% −8 ·
`private_vault_hold_rate` >5% −8. Ambil nilai bukan nol dari `security.top_10_holder_rate` vs
`stat`; 0% top-10 tidak eksis.

Step 5 (price, perlu ≥8 candle; `W` = 96 candle terakhir): drawdown `1 − C[-1]/max(H)` >70% −30 /
>50% −18 / >30% −8 · candle terburuk `(C-O)/O` <−50% −14 / <−30% −7 ·
`price.price/price.price_24h` <0.5 −10 · `vol_ratio = mean(V[-20:])/mean(V[-40:-20])` **<0.20 saja** −18.
Field kline string → `float()`; `time` ms. Denominator 0 → `n/a`, lewati.

## Step 5B

≥0.50 → **cap 59** · 0.30–0.50 → cap 79 · <0.30 → tanpa cap · tak ada di kedua listing → tanpa cap,
sebutkan (unavailable, bukan 0). Bluechip tak terlisting. `rug_ratio` **tidak** masuk
denominator coverage.

## Step 6 gabung

Bobot kontrak 0.45 / holder 0.35 / price 0.20. Clamp tiap seksi 0–100 sebelum dibobot, komposit
0–100 sesudah. Seksi yang seluruhnya tak terukur dibuang, bobot direnormalisasi (price hilang →
0.5625/0.4375); bobot tak dicetak. Ambil **cap terendah**. Honeypot tanpa downgrade Step 7 → 0.
Tanpa data → "cannot score".

Coverage = executed ÷ (executed + skipped), inventaris tetap: kontrak sol 9 / EVM 11, holder 10,
price 4 (**23 sol, 25 EVM**). ≥80% cukup · ≥50% indikatif · <50% bukti tidak cukup. Sembilan cek
`stat` ditahan dari kedua sisi bila blok kosong (jumlah tetap 23/25).

## Vonis

≥80 buyable / 可买 · ≥60 buyable with conditions / 有条件可买 · ≥40 not advised / 不宜买入 ·
<40 do not buy / 不可买. Band = bisa dibeli-dijual balik, bukan akan naik. Klausa profil dari seksi
<60: 2–3 seksi → 问题不止一侧 · holder → float dikendalikan · price → struktur harga rusak ·
kontrak → masalah di kontrak · tidak ada tapi kontrak <80 → sisi kontrak tipis · tidak ada →
tanpa penghalang.

Step 7 (honeypot palsu tokenized equity): hanya bila `privileges` **ada dan kosong** (null tak
memenuhi) + `sells_24h>500` + `sell_volume_24h>$100K` + rasio jual/beli 0.3–3.0 + tanpa tax →
downgrade ke unknown, cap 59.

## Output

1. Komposit + band + keyakinan + **umur** (`age 3.6h` / `age unknown`).
2. Tiga sub-skor + klausa rug 5B (coverage tak dicetak).
3. Tiap potongan sebagai prosa di seksinya + ringkasan per seksi.
4. Field tak tersedia tidak disebut; kecuali 9 cek `stat` yang ditahan.
5. Temuan tanpa-skor hanya bila ada (`dev.twitter_*`, `[filtered]`).
6. Cap + sebabnya; bila tak ada, klausa kenapa tiap cap tidak menyala.
7. Satu baris: bacaan berbasis aturan, bukan nasihat investasi.
