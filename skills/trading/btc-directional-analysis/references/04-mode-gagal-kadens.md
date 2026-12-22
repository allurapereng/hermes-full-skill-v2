# 04 — Mode gagal, kadens, dan alarm panggil ulang

## Mode gagal
| Kondisi | Penanganan wajib |
|---|---|
| Komposit di zona netral (**−9..+9** peta resmi; SOUL menyebut −15..+15) | Keluarkan **NETRAL**. Zona efektif dipakai yang lebih ketat: **−15..+15**. Sebutkan trigger pemecah range. |
| Struktur chop / range < ATR | Mode **range**, bukan mode tren. Fade tepi, SL di luar range. |
| Event besar < 48 jam (FOMC/CPI/ETF decision) | **Size −50%**, sebut tanggal & jam UTC. |
| Derivatif ekstrem tanpa konfirmasi harga | Tandai **"squeeze risk"**, bukan arah. Jangan entry hanya karena funding. |
| Korelasi BTC–makro pecah mendadak | Mode **standalone**, keyakinan **−15 poin**. |
| Data > 24 jam | Keyakinan **−10 poin**, tulis sumber & waktu. |
| Lapis data tidak tersedia | Skor **0** + catatan "data tidak tersedia" (jangan diisi tebakan). |

## Kadens
| Aktivitas | Frekuensi |
|---|---|
| Refresh skor 6 lapis | harian |
| Refresh struktur (BOS/CHoCH, level) | 4 jam |
| Review bias + audit kontra-argumen | mingguan |
| Review kerangka besar (TF mingguan) | bulanan |

## Alarm panggil ulang (re-entry)
Panggil ulang analisa **segera** bila salah satu terjadi:
1. **Close 4H menembus invalidasi** (ke atas untuk bias bearish, ke bawah untuk bias bullish).
2. **Funding berubah > ±0,03%** dari level saat analisa dibuat.
3. **OI berubah > 5% dalam 4 jam**.
4. Berita/regulasi mendadak yang mengubah lapis makro.

## Cara memantau (VPS)
- Panel data: `panel/data_btc.py` menulis `panel/last_btc.json` (harga, EMA, RSI, MACD, ATR, struktur, funding, OI, makro).
- PM2 `btc-panel` menjalankan refresh tiap 4 jam; JSON terakhir bisa dibandingkan untuk mendeteksi alarm.
- Perbandingan alarm: simpan snapshot sebelumnya, hitung delta funding & OI.
