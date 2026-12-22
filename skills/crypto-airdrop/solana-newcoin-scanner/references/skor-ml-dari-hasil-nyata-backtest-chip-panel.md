# Skor ML dari hasil nyata (backtest → chip panel)

## Skor ML dari hasil nyata (backtest → chip panel)
- **Backtest membuktikan skor manual tidak berkorelasi**: 179 koin berlabel (label dari
  puncak `hidup` ÷ mcap awal; naik 2x = menang), skor lama AUC **0,419** (di bawah acak).
  Sinyal yang benar-benar terbaca: LP ratio & LP lock TINGGI (+0,169/+0,152), holder
  (+0,036), punya X (+0,095); **punya WEBSITE justru negatif (-0,287)** — koin dengan
  situs lebih sering rug/datar.
- Pipa: `tools/backtest_skor.py` (label + AUC + pisahan fitur, tanpa numpy),
  `tools/latih_ml.py` (latih + tulis `data/bobot_ml.json` 600), `app/ml_skor.py`
  (prob. dari baris DB, fail-soft, cache mtime), panel menaruh "ml" di `saring`
  + agregat, chip 🧠 ML di `index.html`, `_ml_latih_ulang()` tiap 4 jam di
  `_penyegar` (subproses, cwd=BASE, bukan import langsung).
- **Latih ulang WAJIB subproses dengan cwd=`/root/solscan`** — `backtest_skor.DB`
  relatif; salah cwd membacakan hening tanpa galat. Dengan hanya ~11 pemenang,
  AUC cv (0,737) jauh di atas acak tapi lipatannya goyah (0,29-0,97) — tampilkan
  sebagai "eksperimental", jangan dipakai sebagai veto tembakan.
Notif dikirim ke GRUP (bukan DM): `CHAT_ID=-1004333666310` ("BOT PEKOK").
`ADMIN_ID` tetap id user untuk perintah panel. Link FOMO formatnya
`https://fomo.family/solana/token/<mint>` (ada `/solana` sebelum `/token/`).
Cari chat id grup dari akun user: `iter_dialogs()` Telethon, lalu tes kirim
sebelum mengganti `.env`.

