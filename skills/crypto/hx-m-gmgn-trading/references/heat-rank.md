# Daftar token panas — shortlist yang bisa dieksekusi

Satu hal: feed mentah → daftar pendek. Tanpa eksekusi, tanpa mendalami satu nama.

## Sapuan

7 rantai × 3 jendela (1h, 6h, 24h) = 21 panggilan berjeda; jendela 24h dulu, lewati 1h/6h bila 24h
kosong. Parameter server: `--max-created 7d`, filter likuiditas/market cap, `--order-by volume`.
Simpan per rantai/jendela sebagai JSON. Rantai/`--chain` tak disebut → pakai ketujuh.

## Normalisasi

Setiap field numerik dibaca sekali: string angka → float. Field skala (liquidity, market_cap,
volume, history_highest_market_cap, price_change_percent) yang tak terbaca → 0 (gagal gerbang);
field risiko (bot_degen_rate, bundler_rate, rug_ratio, dev_team_hold_rate, top_10_holder_rate,
top70_sniper_hold_rate, entrapment_ratio, insider_rate, rat_trader_amount_rate) yang tak terbaca →
None + tandai baris (jangan 0 — "tak bisa nilai" bukan "bersih").

Referensi baris = jendela 24h. Umur tanpa timestamp = tidak diketahui: taruh di luar plafon.

## Gerbang

Umur ≤7 hari (setara `--max-created`) · likuiditas ≥$100K · pool/mcap ≥1.5% ·
volume nyata (volume × (1 − bot share)) ≥$800K/24h untuk dewasa, laju 1 jam ≥$20.8K · turnover ≥5% ·
hadir di daftar 24h **dan** 1h · rug_ratio ≤0.15 · dev masih pegang ≤5% · holder ≥500 ·
top10 ≤30% · bundler ≤ plafon per rantai (`max(60%, p90 leave-one-out)`) · bot ≤85% ·
bukan wash trading · bukan honeypot · drawdown >80% hanya membunuh bila volume juga mengering
(1h nyata < setengah laju harian), dan >90% dari puncak selalu keluar.

Peluncuran baru (<2 hari): pool ≥$200K · top10 ≤25% · `ath_pos ≥0.45` · holder ≥800 · smart ≥20
atau KOL ≥10.

Bila gerbang manipulasi mati (bot/bundler tak terukur, rug tak termodelkan, `creator_hold` tanpa
angka dev), baris **tak terverifikasi** dan harus lewat substitusi: tape tak satu sisi (`|beli−jual|/(beli+jual) ≤0.35`), pool ≥$250K,
top10 ≤25%, hadir di 6h, ada smart money/KOL. `entrapment_ratio` hanya dipakai bila ≤1.0.

## Skor

vacc 0.14 · size 0.22 · pos 0.08 · grow 0.15 · smart 0.13 · qual 0.14 · heat 0.08 · fresh 0.06.
`vacc` = akselerasi volume ternormalisasi (`max(1h×24, 6h×4)/24h`, diredam massa) · `size` log volume
nyata · `pos` = `ath_pos/0.8` (None → 0.5) · `grow` = 0.6 persentil holder/hari + 0.4 KOL/hari
(dalam rantai, minimal 5 kandidat) · `smart` = 0.6 smart + 0.4 KOL · `qual` = 0.55 konsentrasi +
0.45 persentil likuiditas · `heat` = 0.6 turnover + 0.4 visiting (dalam rantai) · `fresh` linear
2h→1.0, 7h→0.

Pilih: ambang 60, **atau 68 untuk baris tak terverifikasi**, lalu potong 10 teratas — ambang dulu,
cap kedua; daftar pendek boleh 3 nama, boleh 0. Tanpa kuota per rantai, tanpa menambal.

## Keluaran

1. jumlah + aritmetika pool · 2. tabel ≤10 baris · 3. alamat `<rank> <chain> <symbol> <addr>` per
baris · 4. near-miss + ambang yang dibutuhkan · 5. cakupan + rantai kosong · 6. perubahan sejak
daftar lalu. Dolar ASCII, persen satu desimal, umur `Nh`/`N.Nd`, tanpa emoji. Simbol sudah
dibersihkan skrip — salin apa adanya.

Alasan penolakan dihitung per gerbang; nama yang hilang disebut gerbang yang dikenainya.
"Lolos semua gerbang yang bisa berjalan" — jangan sebut baris mana pun bersih.
