# Chip holder + rating

Alat: `analyze.py` di `~/.claude/skills/gmgn-holder-analysis/`; bila tak ada, susun dari `token info`
+ `token holders --limit 100` — jangan mengarang angka di luar field itu.

```bash
python3 ~/.claude/skills/gmgn-holder-analysis/analyze.py <token_address> <chain|auto> <zh|en>
```
`chain`: `sol` untuk base58; `0x…` → `auto` kecuali user menyebut `bsc`/`eth`/`base`.
Bahasa ikut user (default `zh`).

**Output**: tempel seluruh stdout apa adanya, tanpa pengantar/ringkasan.

Semua ambang = **porsi float yang bisa diperdagangkan**, bukan total supply (di LP 56%, dompet
terbaca 2,4× lebih besar di sini daripada di UI GMGN).

| Rating | Emoji | Syarat |
|---|---|---|
| 无法评估 / Cannot Assess | ⚪ | float <2% supply, **atau** holder nol dari upstream |
| 不建议买 / Not Recommended | 🔴 | rat trader >5% / dompet terbesar >10% / dev sock puppet |
| 谨慎参与 / Caution | ⚠️ | ≥2 dari: dev masih pegang >1% / airdrop >20% / risk wallet >35% / linked >15% |
| 可轻仓 / Light Position | 🟡 | tepat 1 dari daftar di atas |
| 正常参与 / Normal | ✅ | tidak ada |

Ambang per metrik (🔴 / 🟡 / 🟢): top10 >60/>40/≤40% · top20 >75/>55/≤55% · chip airdrop
>25/>10/≤10% · risk wallet >35/>15/≤15% · linked funding >25/>10/≤10% · dompet saldo nol
—/>10/≤10%. Diamond hands dibalik (✅ >60 / 🟡 >35 / ⚠️ ≤35) dan hanya sah bila
`buy_tx_count_cur > 0` — penerima airdrop tanpa beli dilaporkan terpisah sebagai "空降未动".
Linked funding otomatis minimal 🟡 bila ada grup yang didanai dalam 60 detik.

Kualitas chip (footer, tiga ember eksklusif atas `normal_pct`): beli tanpa tag / airdrop nol-biaya /
bertag risiko. Flag: 🔴 tag >30% · 🟢 bersih ≥50% · 🟡 bersih ≥30% · 🟡 bila airdrop ≥80% sisa
non-bersih · 🔴 lainnya; netral ⚪ saat rating ⚪.

Catatan angka: `balance >= 1` menghindari debu saat menandai dev; `native_balance` SOL lamport
(÷1e9), EVM wei (÷1e18), `arc`/`stable`/`robinhood` → "tidak dinilai"; `total_supply` = median
`balance/amount_percentage`; `cur_price` = median `usd_value/balance`; ATH >5% di bawah MC diberi
peringatan basi. Subtotal kategori bisa melebihi total setelah dedup — sebut dompet bertag ganda.
