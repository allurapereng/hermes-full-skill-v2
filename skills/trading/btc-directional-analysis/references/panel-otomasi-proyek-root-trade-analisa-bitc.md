# Panel & otomasi (proyek `/root/TRADE/analisa bitcoin/`)

## Panel & otomasi (proyek `/root/TRADE/analisa bitcoin/`)
```
panel/data_btc.py          OKX + Yahoo → panel/last_btc.json (+ indikator, struktur, Fibo)
panel/build_web.py         skor 6 lapis + seri 120D → /root/TRADE/web/trade_data.json
panel/multi_tf.py          1H/4H/1D mandiri + konfluensi → /root/TRADE/web/trade_tf.json
panel/live_engine.py       PM2 trade-live: WS OKX real-time + siklus analisa 20 dtk
panel/laporan_otomatis.py  9 baris ringkasan; CETAK ke stdout (cron yang mengirim), `--kirim` hanya untuk uji manual
panel/jalan.sh             loop lama (interval jam) — sudah digantikan trade-live untuk panel
web/trade.html             halaman putih elegan; rute /trade, /trade/data, /trade/tf, /trade/live, /trade/bot,
                           /trade/futures (screener — milik skill futures-binance-okx), /trade/uji (uji paper)
```
- **PM2 dengan path berspasi gagal senyap** (argv dipecah di spasi). Pola benar:
  `ln -sfn "/root/TRADE/analisa bitcoin" /root/btcpanel` lalu `pm2 start /root/btcpanel/panel/jalan.sh --name btc-panel`.
- **Dua tingkat kesegaran, jangan satu:** harga lewat WebSocket (tulis `trade_live.json` maks 1×/detik, browser poll
  1,5 dtk), sedangkan komposit 6 lapis + multi-TF dihitung ulang **20 detik**. Menghitung ulang analisa tiap 1,5 dtk
  hanya membakar rate limit tanpa menambah informasi (candle 1H belum berubah).
- **Suntik `live_price` + `live_ts` ke JSON analisa** setiap siklus, dan halaman memakai `d.live_price || d.price`.
  Tanpa itu, angka skor dan harga yang ditampilkan bisa berbeda waktu 20 detik.
- Bukti sehat = baris log baru ber-timestamp (`siklus 0,Ns · harga ... · sumber ws`), bukan status `online`.
- Alarm re-entry (funding Δ > ±0,03% · OI Δ > 5% · harga > 5% per interval) ditulis `jalan.sh`, dan daftar pemicunya
  harus SAMA dengan bagian re-entry di sini — jangan biarkan dua daftar menyimpang.
- Kirim-sendiri plus stdout sekaligus = pesan dobel di Telegram operator. Pilih satu jalur.
- `references/` di skill ini adalah symlink ke folder proyek, sehingga `skill_manage write_file` ditolak (path escape);
  ubah berkasnya langsung di folder proyek.

