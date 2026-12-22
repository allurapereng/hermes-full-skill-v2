## 3. Konstruksi timeframe (bagian paling rawan bug)

- **4H: cek native dulu.** OKX menyediakan `bar=4H` native (terukur: 300 bar, 25 Okt → 14 Des 2026). Baru kalau sumber tidak punya 4H (mis. CoinGecko free) lakukan sintesis.
- **Sintesis 4H** = gabung 4 candle 1h berurutan: open = open pertama, high = max, low = min, close = close terakhir, volume = jumlah. Butuh >=180 candle 4H → ambil ~720 candle 1h.
- **Daily** langsung · **Weekly** `bar=1W` atau agregasi 7 daily · **Monthly** agregasi bulan kalender dari daily.
- Selaraskan semua seri ke `end` timestamp yang sama, konversi ke UTC, cap laporan dengan waktu snapshot + umur data.
- **Bukti bahwa ini bukan teori:** RSI(4H) BTC dari 4H **native** = 41,48; dari 4H **hasil sintesis** yang dilaporkan sesi lain = 38,19 (selisih 3,3 poin — dan itu persis di sekitar ambang gate 40). Kalau ragu: pakai native, lalu sebut sumbernya.

