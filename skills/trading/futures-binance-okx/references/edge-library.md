# SKILL: edge-library
Katalog lengkap edge futures yang layak diotomasi. Tandai mana yang aktif.

## A. EDGE STRUKTURAL (biaya rendah, win rate sedang, RR tinggi)
1. **Breakout retest HTF** — level ditembus + retest + konfirmasi candle.
2. **Pullback ke EMA 20/50 di tren 1D** — entry discount dalam tren.
3. **Liquidity sweep + CHoCH (SMC)** — sapu swing lalu balik; SL di balik sweep.
4. **FVG/OB mitigation** di TF tinggi — entry di imbalance, target likuiditas seberang.
5. **Range fade + BOS konfirmasi** — tepi range sebagai entry, batas range sebagai invalidasi.
6. **Weekly open / monthly open reclaim** — level psikologis institusional.
7. **Trendline break + retest** — konfluensi Fibo 0,618.
8. **Failed breakout (spring/upthrust Wyckoff)** — jebakan lalu balik.

## B. EDGE DERIVATIF (khas futures, tidak ada di spot)
9. **Funding extreme mean reversion** — funding > persentil 95 selama > 6 jam → fade.
10. **Funding negatif + harga sideways** → short squeeze; long dengan SL ketat.
11. **OI–harga divergence** — harga naik, OI turun = short covering, bukan tren baru.
12. **Liquidation cascade hunt** — peta likuidasi sebagai magnet; masuk setelah cascade mereda.
13. **Basis trade (cash & carry)** — long spot / short perp, panen funding, delta netral.
14. **Calendar spread** — beda kontrak berjangka, mainkan term structure.
15. **Cross-exchange funding arb (Binance vs OKX)** — long di bursa funding rendah,
    short di bursa funding tinggi; margin kecil, risiko eksekusi besar.
16. **Perp–spot premium arb** — fade premium ekstrem intraday.
17. **Long/short account ratio contrarian** — ritel terlalu ramai satu sisi → melawan.
18. **Taker buy/sell ratio exhaustion** — agresi beli memuncak tapi harga stagnan = distribusi.
19. **Opsi: max pain & gamma exposure** — magnet expiry; 25-delta skew untuk bias.
20. **DVOL regime** — volatilitas implisit ekstrem → premium jual opsi / ekspansi.
21. **OI reset setelah pembersihan** — OI jatuh tajam + harga stabil = bahan bakar baru.

## C. EDGE MIKROSTRUKTUR (butuh latensi rendah)
22. **Order book imbalance** — dinding bid/ask + delta beli bersih.
23. **Absorption** — dinding besar bertahan walau dihujani market order.
24. **Spoof detection** — wall muncul/hilang cepat; konfirmasi dengan CVD.
25. **CVD divergence** — harga新高 tapi CVD tidak konfirmasi.
26. **VWAP anchor reversion** — intraday, target kembali ke VWAP sesi.
27. **Volume profile naked POC** — magnet likuiditas ke harga bertransaksi besar.
28. **Session expansion** — range Asia kecil → ekspansi London/NY.
29. **Weekend liquidity trap** — likuiditas tipis + wick menyapu; fade ekstrem.
30. **Stop-run di angka bulat** — hunt di level psikologis.

## D. EDGE MAKRO & FLOW
31. **ETF flow reaction** — aliran masuk/keluar harian sebagai bias arah.
32. **CPI/FOMC/NFP reaktif** — trading reaksi, bukan prediksi; tunggu 5–15 menit.
33. **DXY/yield korelasi terbalik** — makro menguat → bias short BTC.
34. **Stablecoin supply expansion** — likuiditas masuk → bias long.
35. **Exchange netflow** — inflow besar = potensi jual; outflow = akumulasi.
36. **Sektor rotasi altcoin vs BTC** — long alt terkuat saat BTC bullish.
37. **Halving cycle position** — 12–18 bulan setelah halving = zona puncak.
38. **Musiman** — kalender bulanan historis sebagai bobot kecil, bukan alasan tunggal.

## E. EDGE VOLATILITAS & REJIM
39. **Volatility squeeze breakout** — BB/ATR kompresi → ekspansi.
40. **ATR-percentile regime switch** — trade hanya saat volatilitas pada kuartil menengah.
41. **Trend day continuation** — gap/opening drive hari itu → ikut, jangan fade pagi.
42. **Mean reversion day** — range awal jelas → fade tepi.
43. **Post-news volatility crush** — setelah lonjakan, jual premium via struktur.

## F. EDGE PORTFOLIO
44. **Risk parity antar strategi** — alokasi risiko sama, bukan modal sama.
45. **Regime switching** — strategi tren saat tren, strategi range saat range.
46. **Alpha kombinasi** — gabungkan 2–3 edge tidak berkorelasi.
47. **Beta hedge** — posisi alt dihedge sebagian short BTC.
48. **Delta-neutral overall** — campuran long/short bebas arah.
49. **Volatility targeting** — size dikurangi saat ATR naik agar risiko konstan.
50. **Kelly fraksional** — tumbuhkan size mengikuti statistik, setengah Kelly.

## PEMILIHAN UNTUK BOT PEMULA (mulai 3 saja)
Edge 1, 4, dan 9 — semuanya biaya rendah, aturan mekanis, tidak butuh latensi.
Tambah edge 12 dan 19 setelah 200 trade terdokumentasi.
