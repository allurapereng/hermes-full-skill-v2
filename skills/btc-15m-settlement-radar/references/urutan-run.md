## Urutan Run

1. **Jam.** Ambil waktu UTC. Tentukan window `HH:00 → HH+1:00` dan sisa menit.
2. **Cek ganti window.** Kalau window beda dari `state.json.window` → reset: nolkan trail, kosongkan entri log, ambil strike dari cetakan indeks pada atau sesaat setelah `HH:00:00`, tulis ke state. Jangan membawa strike lintas window.
3. **Slot.** Snap ke T+15 / T+30 / T+45 / T+55 terdekat. Beri label run.
4. **Tarik data.** Spot komposit; candle 1m 60 menit terakhir (butuh >=40 bar untuk sigma yang layak); candle 15m untuk momentum; funding perp, open interest, rasio long/short, klaster likuidasi bila ada.
5. **Cek katalis.** Web search HANYA kalau ada cetakan makro, FOMC, headline ETF, buka/tutup CME, atau kaskade likuidasi yang masuk akal mendarat di dalam window. Kalau tidak: tulis "search dilewati — tape sepi".
6. **Hitung** (bagian Math).
7. **Gate** (aturan NO-EDGE).
8. **Terbitkan** blok keluaran dalam urutan persisnya.
9. **Simpan** state, tambahkan ke log sesi.

