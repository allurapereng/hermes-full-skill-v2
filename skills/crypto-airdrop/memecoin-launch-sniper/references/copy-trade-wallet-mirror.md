# Copy-trade: pantau wallet target per detik → ikut beli

Dibangun di `hoodsniper` sebagai modul baru `sniper/copy/` + proses PM2 sendiri (`copy-trade`).
Panelnya nyempil di bot panel yang SUDAH ada (menu `🎯 COPY-TRADE`, DM admin) — bukan bot baru,
biar nol kredensial tambahan dan notif copy-trade tidak nyampur grup scanner.

## Komponen

| file | isi |
|---|---|
| `sniper/copy/konfig.py` | `config/copy.json` (setelan + daftar wallet) baca/tulis + reload otomatis lewat mtime |
| `sniper/copy/telinga.py` | WS `logsSubscribe {mentions:[wallet]}` + fallback polling `getSignaturesForAddress` |
| `sniper/copy/deteksi.py` | bedah tx: "dia BELI?" |
| `sniper/copy/eksekusi.py` | beli/jual lewat `chains/solana_trader.py` (Jupiter) + harga DexScreener |
| `sniper/copy/motor.py` | daemon: sinyal → saring → beli → posisi → TP/SL → state |
| `sniper/copy/menu.py` | panel Telegram (status, daftar wallet, nominal, mode, pause/panic) |

## Aturan "BELI" (jangan pakai accountKeys!)

```
BELI = (a) delta token MILIK WALLET > 0, dan (b) SOL wallet KELUAR > 0
```
- delta token: `meta.pre/postTokenBalances` yang `owner == wallet` (pump.fun bayar pakai ATA
  sering bukan akun utama).
- SOL keluar: `pre/postBalances[wallet]` **plus** delta ATA WSOL milik wallet.
- Jangan simpulkan dari `accountKeys`/fee-payer: di bundle/router, penandatangan sering cuma
  co-signer yang delta-nya nol (pembayar = pemilik ATA WSOL yang SOL-nya berkurang).
- `getTransaction` WAJIB `maxSupportedTransactionVersion: 1` (tx mainnet versi 1; versi 0 → RPC
  balas error dan gejalanya seperti throttle).

## Jebakan yang sudah terbayar

1. **Panaskan dulu** (`Telinga.panaskan()`): tandai sig yang SUDAH ADA tanpa diproses. Tanpa ini,
   polling pertama mengangkat tx lama → latency palsu ratusan detik dan beli koin yang sudah lewat.
2. **Gate kesegaran** (tolak sinyal > 90 s) + **mode uji wajib lewatin** gate saldo (uji = nol dana).
3. **Mode uji tetap hitung PnL virtual** (harga masuk = `usd / token_ui` dari quote, bukan dari
   DexScreener yang sering belum ada pool untuk token baru) — biar ketahuan untung/rugi sebelum LIVE.
4. `trade_ticks`: quote Jupiter untuk token baru perlu retry host (sudah ada di `solana_trader`).
5. **Panel:** untuk nambah menu baru cukup 4 tambalan — import `from .copy import menu as cpm`,
   satu baris tombol di `menu()`, satu cabang `if d.startswith("cp")` di `_tangani_cb`, dan satu hook
   di awal `_tangani_teks` (biar alamat wallet yang ditempel TIDAK dianggap CA buat beli manual).
   Penanda "lagi nunggu alamat" disimpan di file + kedaluwarsa 300 s.
6. Kendali lintas proses lewat file: `data/copy-perintah.json` (pause/resume/panic) — motor
   kerjakan ≤3 s; perubahan setelan `config/copy.json` langsung kepakai tanpa restart.

## Deploy

`pm2 start ecosystem.config.js --only copy-trade` lalu `pm2 save`.
Urutan aman: jalur beli sudah ada (Jupiter) → tambah modul → uji `tools/uji_telinga.py` (deteksi)
→ uji `tools/uji_copy_beli.py` (jalur beli + posisi, dry) → baru PM2 + mode uji.
