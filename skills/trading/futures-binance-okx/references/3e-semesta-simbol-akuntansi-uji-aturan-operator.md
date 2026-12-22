# 3e. SEMESTA SIMBOL & AKUNTANSI UJI (aturan operator)
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## 3e. SEMESTA SIMBOL & AKUNTANSI UJI (aturan operator)

Operator membatasi koin yang boleh ditradingkan dan memakai BTC hanya sebagai penentu arah. Terapkan sebagai
filter mesin, bukan kalimat di prompt:
- **Larang 10 besar + stablecoin + token saham** (`MSTR`, `SOXS`, `COIN`, `HOOD`). Daftar 10 besar diambil dinamis
  (`/api/v3/coins/markets?order=market_cap_desc&per_page=10`) lalu digabung daftar tetap — peringkat bergeser, daftar
  statis saja akan bocor; stablecoin dan token saham bukan "koin" dan harus dikecualikan terpisah.
- **Arah entry = bias BTC**: `comp = 0,6 × komposit 4H + 0,4 × komposit 1D`, `|comp| < 10` berarti TANPA entry.
  Sisi ditentukan BTC; skor koin hanya memilih kandidat terbaik di sisi itu. Jangan biarkan skor koin menentukan arah
  sendiri — itu dua sumber kebenaran untuk satu keputusan.
- **Keanggotaan bursa eksekusi**: koin wajib ada di daftar perpetual USDT bursa yang dipakai. Tarik `exchangeInfo`
  **sekali**, simpan `{symbol: {tickSize, stepSize, minQty, minNotional}}` ke `state/exchange_filters.json`, dan baca cache
  itu lebih dulu. Jangan panggil `exchangeInfo` per order: payload-nya ±1 MB dan lewat jalur lambat (Tor/proxy) sering
  terpotong sehingga `json.loads` melempar `JSONDecodeError: Expecting ',' delimiter` dan **entry gagal padahal sinyal,
  saldo, dan kunci sudah benar**. Bila parse gagal, pakai cache; refresh hanya ketika simbol yang diminta belum ada.
- **Pemetaan simbol lintas bursa wajib multi-prefix**: OKX `PEPE-USDT-SWAP` = Binance `1000PEPEUSDT`. Cocokkan
  `base+"USDT"`, `"1000"+base+"USDT"`, `"1000000"+base+"USDT"`. Satu bentuk saja membuat koin lolos filter padahal
  tidak bisa dieksekusi di bursa tujuan.

Akuntansi yang wajib tampil (tanpa ini operator melihat PnL yang tidak cocok dengan posisi terbuka):
```
eq (realisasi) · uPnL terbuka · equity_total = eq + uPnL
pnl_total_all = equity_total − modal · margin_open · notional_open
```
- Tabel posisi wajib memuat **Lev · Margin · Notional · uPnL · ROE (uPnL/margin)**; tabel histori memuat **Lev + Margin**.
  "Margin berapa" harus terjawab dari tabel, bukan dari ingatan.
- Field baru pada posisi lama bisa kosong → backfill saat siklus (`pos["lev"] = pos.get("lev") or CFG["leverage"]`),
  jangan biarkan `None×` tampil di panel.
- Posisi yang melanggar aturan baru ditutup dengan sebab **berbeda** (`DILARANG (di luar aturan)`) supaya kerugian
  kepatuhan tidak tercampur statistik strategi.
- **Reset uji**: `pm2 stop` → salin `state.json` + `histori.jsonl` ke `arsip/<nama>-<ts>` → tulis state segar
  (eq = modal, `trades=[]`, `open=[]`, `reset_at`) → kosongkan JSONL → `pm2 start`. Jangan hapus arsip: itu satu-satunya
  bukti PnL lama yang bisa ditinjau.

Resep operasional lengkap (filter simbol, bentuk metrik, skrip reset, urutan uji order): `references/paper-uji-ops.md`.

