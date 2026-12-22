# Dompet — holdings, jejak, skor, dossier

## portfolio

`info` (dompet + saldo milik API key, abaikan `--address`) · `holdings` (holding + PnL; **auth
kritis**, private key; `--limit` ≤50, `--order-by usd_value/…/total_profit`, `--hide-abnormal/
airdrop/closed`) · `activity` (`--token`, `--type buy/sell/transferIn/transferOut/add/remove`, `--cursor`
dari `next`) · `stats` (batch `--wallet`, `--period 7d/30d`) · `profits` (1–100 dompet, `--period
1d/7d/30d/all`) · `token-balance` · `created-tokens` (`--order-by market_cap/token_ath_mc`,
`--migrate-state migrated/non_migrated`).

```bash
gmgn-cli portfolio holdings --chain sol --wallet <w> --limit 50 --order-by usd_value --hide-abnormal true --raw
gmgn-cli portfolio profits  --chain sol --wallet <w1> --wallet <w2> --period 30d --raw
gmgn-cli portfolio activity --chain sol --wallet <w> --type buy --limit 100 --raw
```
Hanya `holdings` butuh private key.

## track

`follow-tokens` · `follow-token-groups` · `follow-wallet` (private key; membocorkan daftar follow) ·
`kol` · `smartmoney`. Filter `--wallet`, `--limit` 1–200, `--side` (klien-side pada kol/smartmoney),
`--min-amount-usd`/`--max-amount-usd`. `is_open_or_close`: `follow-wallet` 1 = buka/tutup penuh;
`kol`/`smartmoney` 0 = buka/tambah, 1 = tutup/kurangi. Kekuatan sinyal: lemah 1 KOL · sedang 2–3
searah · kuat ≥3 searah dalam 30 menit · sangat kuat bila cluster + posisi penuh + KOL ikut.

## Skor

Track-record: stop-loss 34% · porsi profit 28% · ROI modal 16% · win rate 10% · sampel 12%.
Copy-tradeability: entry mcap 22% · profit/trade 22% · hold vs latensi 20% · kelayakan eksekusi 18% ·
jenis edge 18%. Dev-reputation: `0.25 + 0.55×survival` − 0.30×tumpukan bonding-curve (>50, cap 1000)
+ 0.15×ATH kuat (digate survival) − 0.35×peluncuran gagal security. Dompet yang tergolong Dev:
track & copy ditampilkan `×0.45`.

Vonis: Dev & rep<40 → 🔴 · Dev & rep≥40 → 🟡 cek survival/security · Track ≥65 & Copy <35 → ⚠️ tiru
disiplinnya · Track ≥60 & Copy ≥55 → 🟢 copy kecil untuk verifikasi · Track <40 → 🔴 · lainnya → 🟡.
<10 trade = keyakinan rendah, katakan.

Rate limit: `stats` 3, `activity` 3, `created-tokens` 2, `security` 1 (satu run bisa 1+4+1+3).
429 → berhenti, sebut jam reset, lanjutkan sisa; batch dompet dijarakkan.

## Dossier

Pastikan dompet, bukan token: `token info` dompet = blok kosong bernilai nol — jangan sebut "dompet
pasif".

| Gerbang | Gagal bila |
|---|---|
| G1 Autentisitas | tag wash **dan** terkonfirmasi atribusi profit; peluncur (`created_token_count` > setengah `token_num`); `token_num < 5`; satu token membawa seluruh hasil |
| G2 Kekinian | ROI 7d ≤−10% saat all-time >+10%; 7d dan 30d negatif; tak pernah bekerja |
| G3 Keterjangkauan | median jendela copy <3× latensi · entry mcap <$30K · sandwich/MEV bot · ≥10K follower dengan cap <$1M · gas ≥25% profit · beli <$50 · >100 trade/hari |
| G4 Ketahanan | ≥2 posisi honeypot · ≥35% token turun >50% · ≥3 posisi turun 90%+ tanpa jual |

Vonis (G1/G2 veto): tanpa trade 7h → ⚪ NO READ · wash/peluncur/satu koin → 🔴 · `token_num<5` → ⚪ ·
G2 → 🔴 · G3+G4 → 🟡 WATCH, DO NOT COPY · G3 → 🟡 tak dapat fill · G4 → 🟡 COPY THE BUYS, NOT THE
EXITS · G1 ⚪ → 🟡 HOLD OFF · semua ✅ → 🟢 COPYABLE AT SMALL SIZE. ⚪ tak pernah jadi ✅; judul
sebut sebabnya. Kata kerja + sebab harian, satu
imperatif, warna = klaim. Tiap kesimpulan terikat jendelanya.

`pnl_1d/7d/30d` = **rasio** (−0.0314 = −3,14%), dolar di `realized_profit_*`. `winrate: null` → `—`.
`0` sering "tak terindeks" → `—` + hitung cakupan.
