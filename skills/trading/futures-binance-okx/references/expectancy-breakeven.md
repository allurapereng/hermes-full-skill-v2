# SKILL: expectancy-breakeven
Tujuan: memastikan setiap trade punya expectancy > 0 SETELAH semua biaya.
Ini file terpenting di seluruh paket. Jalankan sebagai GATE, bukan saran.

## 1. DEFINISI BIAYA TOTAL DALAM SATUAN R
R = jarak entry ke stop loss (dalam satuan harga). Biaya dikonversi ke R:

$$f = \frac{(\text{fee}_{in} + \text{fee}_{out} + \text{slip}_{in} + \text{slip}_{out})}{d_{SL}} + \frac{\text{funding}_{total}}{d_{SL}}$$

dengan $d_{SL}$ = jarak SL sebagai fraksi harga, dan $\text{funding}_{total}$ = funding
selama estimasi hold. Semua dalam fraksi harga, bukan persen.

Contoh: $d_{SL} = 1\%$, fee taker 0,05% + 0,05%, slippage 0,02% + 0,05%,
funding 1 interval 0,01% → pembilang 0,18% → $f = 0,18R$.

## 2. DUA RUMUS GATE
Win rate break-even:
$$W_{BE} = \frac{1 + f}{1 + R_{TP}}$$

Profit factor minimum:
$$\text{PF}_{min} = 1 + f$$

Bila $\text{PF}_{backtest} \le \text{PF}_{min}$ → strategi tidak punya edge nyata → ukuran 50%.

## 3. TABEL $W_{BE}$ (pakai ini saat menyetel parameter)

| $f$ (R) | RR 1:2 | RR 1:2,5 | RR 1:3 | RR 1:5 |
|---|---|---|---|---|
| 0,00 | 33,3% | 28,6% | 25,0% | 16,7% |
| 0,10 | 36,7% | 31,4% | 27,5% | 18,3% |
| 0,25 | 41,7% | 35,7% | 31,3% | 20,8% |
| 0,50 | 50,0% | 42,9% | 37,5% | 25,0% |
| 1,00 | 66,7% | 57,1% | 50,0% | 33,3% |

**Pelajaran penting:** makin mepet SL, makin besar $f$, makin tinggi win rate yang
kamu butuhkan. Scalping SL 0,3% dengan taker = $f \approx 0,3{-}0,5$ → butuh
win rate 40–55%. Swing SL 1,5% dengan maker = $f \approx 0,07$ → butuh win rate
hanya ~35%.

## 4. GATE EKSEKUSI (DIJALANKAN SEBELUM SETIAP ORDER)
1. Hitung $d_{SL}$ dari harga nyata, bukan asumsi.
2. Tarik fee nyata akun (Binance `commissionRate`, OKX `trade-fee`).
3. Estimasi slippage dari kedalaman order book (bila order > 20% best size → naikkan).
4. Hitung $f$. Bila $f > 0,35$ → paksa entry maker atau lebarkan SL.
5. Hitung $W_{BE}$. Ambil win rate historis strategi pada regime saat ini ($W_{real}$).
6. Margin keamanan: wajib $W_{real} \ge W_{BE} + 8$ poin persen. Bila tidak → SKIP.
7. Hitung expectancy harian:
   $$E_{harian} = n \times \left[ W_{real}(R_{TP} - f) - (1-W_{real})(1+f) \right]$$
   Bila $E_{harian} < 0$ → turunkan frekuensi atau besarkan RR.

## 5. LAPORAN WAJIB (MINGGUAN)
- expectancy per strategi, per simbol, per jam, per regime
- $f$ rata-rata nyata vs asumsi (drift = alarm)
- total biaya sebagai % equity; target < 15% dari gross profit
- PF nyata vs PF minimum
- keputusan otomatis: strategi dengan $E < 0$ selama 2 minggu → size 0

## 6. PARAMETER USULAN AGAR $f$ SELALU RENDAH
- $d_{SL}$ minimum 1,0–1,5% untuk swing 4H; 0,5–0,8% untuk intraday 15m
- RR target 1:2 hingga 1:3
- entry maker, TP maker, SL market
- hindari hold melewati 1 jendela funding kecuali funding menguntungkan
- hindari simbol dengan spread > 0,05%
- trade 1–4 kali per hari saja; frekuensi tinggi = biaya tinggi

## 7. RUMUS SIZE (agar risiko selalu tetap)
$$\text{qty} = \frac{\text{equity} \times r_{risk}}{d_{SL} \times P_{entry}}$$
dengan $r_{risk} = 0{,}5\%{-}1\%$ untuk fase awal.
Batasan tambahan: margin terpakai ≤ 20% equity, $P_{liq}$ minimal 0,8 × ATR(1D) dari entry.

## 8. "TIDAK RUGI" DALAM PRAKTIK
Tiga hal yang membuat modal tidak tergerus:
1. Semua trade lulus gate → nol kerugian akibat fee/slippage tak terhitung.
2. SL selalu di bursa, selalu mark-price → nol kerugian akibat bot mati.
3. Risiko tetap 0,5–1% + circuit breaker harian → drawdown terbatas, bukan liar.

Target jujur yang boleh ditulis di SOUL: **net positif di 80% bulan, max DD < 12%.**
