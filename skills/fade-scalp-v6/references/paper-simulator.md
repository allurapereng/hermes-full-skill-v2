# Paper trading (uang mainan) untuk memvalidasi sinyal sebelum uang asli

Dipakai saat operator minta "uji dulu pakai uang mainan $200" / "open max N posisi" / "tampilkan winrate & pnl".
Tujuannya mengukur strategi, bukan menambah fitur. Mesin paper wajib memakai **aturan keluar yang sama** dengan
mesin uang asli, kalau tidak hasil ujinya tidak mengukur apa pun.

## Skema state minimal

```json
{"modal": 200, "saldo": 50, "posisi": [ {...} ], "histori": [ {...} ],
 "koin_terakhir": {"BTC": 1795000000}, "puncak": 200, "dd": 0.0}
```

Posisi wajib menyimpan: `koin, arah, entry, qty, lev, margin, notional, sl, sl_awal, tp1, tp2,
qty_sisa, tp1_done, keyakinan`.

## Equity — rumus yang tidak boleh salah

`equity = saldo + Σ(margin posisi terbuka) + uPnL`

Saat membuka posisi, `saldo -= margin` (margin terkunci). Kalau equity dihitung `saldo + uPnL` saja, lima posisi
$30 pada modal $200 langsung tampil sebagai **equity $50 / drawdown 75%** padahal akun sehat. Ini bukan kosmetik:
operator akan menghentikan uji karena mengira strateginya bangkrut dalam 1 menit.

## Keluar bertahap (harus sama dengan aturan bot)

- **TP1** = 1,1×ATR → tutup **50%** `qty`, lalu `sl = entry` (BE). Jangan mengembalikan margin di tahap ini.
- **TP2** = 2,2×ATR → tutup sisa (`qty_sisa`), posisi selesai.
- **BE / SL** → tutup sisa; SL efektif adalah `entry` bila `tp1_done`, selain itu `sl_awal`.
- **Margin dikembalikan PENUH hanya saat posisi benar-benar selesai.** Bug yang mudah terjadi: mengembalikan
  `margin × 0,5` ketika TP2 kena karena melihat `tp1_done` — saldo menyusut setengah tiap posisi yang menang,
  dan winrate terlihat bagus sementara equity turun.

## Fee wajib dirinci, bukan satu potongan gelondongan

- Binance USDⓈ-M taker **0,05% per sisi**: `fee_masuk = entry × qty × 0,0005`, `fee_keluar = exit × qty × 0,0005`.
- Simpan per trade: `gross`, `fee_masuk`, `fee_keluar`, `fee` (total), `pnl` (net). Tampilkan tiga kolom
  (`PnL kotor | Fee | PnL net`) + kartu `Fee total` dan `PnL kotor` di ringkasan.
- Untuk TP1 hanya 1,1×ATR, fee 0,10% notional ≈ **0,06× SL**. Artinya titik impas bergeser: sebutkan ini saat
  melaporkan winrate, karena WR 59,8% dengan fee tidak sama dengan 59,8% tanpa fee.

## Tag sebab keluar — jangan campur aturan yang berbeda

Setiap baris histori wajib punya `sebab`: `TP1`, `TP2`, `SL`, `BE`, `TUTUP-BIAS`, `TP $X` (bila operator memasang
target nominal sementara). Tanpa tag ini, trade dari aturan lama ikut terhitung di winrate aturan baru dan
kesimpulannya salah. Saat operator mengganti aturan keluar, sebutkan trade mana yang masih memakai aturan lama.

## Aturan bias tunggal (operator)

- Bias diambil dari BTC; daftar sinyal **hanya** berisi koin searah bias, dan engine menolak entry yang arahnya ≠ bias
  walau slot kosong.
- Posisi lama yang berlawanan bias ditutup dengan tag `TUTUP-BIAS` dan disebut sebagai biaya pembersihan,
  bukan sebagai hasil strategi.

## Tampilan panel

- Ringkasan: modal, equity, uPnL, margin terpakai, trades, menang/kalah, winrate, PnL kotor, Fee, PnL net, PF,
  max drawdown, return %, avg win/loss.
- Tabel posisi: koin, arah, lev, margin, entry, **harga live**, SL, TP1, uPnL, ROE.
- Harga live: satu endpoint `/<panel>/px-live?k=BTC,RSR,...` yang memanggil ticker semua simbol sekaligus dengan
  cache 1 detik di memori handler; frontend poll 1 detik dan **mem-patch sel** (`id="px-<koin>"`) — jangan render
  ulang tabel (kedip + kehilangan posisi scroll). Keputusan exit tetap milik siklus mesin (20 dtk).

## Verifikasi sebelum melapor

1. Hitung tangan satu trade: `(exit−entry)×qty − fee_masuk − fee_keluar` harus sama dengan `pnl` di payload.
2. `equity` harus ≈ modal saat tidak ada posisi; saat ada 5 posisi, `saldo + margin + uPnL` harus ≈ modal ± uPnL.
3. Sampling DOM 4–5 kali berjarak ~1,2 dtk: kolom harga/uPnL/equity harus berubah, `errs: 0`.
4. Sebut jumlah trade yang sudah tertutup. `winrate 0%` dengan `trades 0` adalah "belum ada bukti",
   bukan "strategi gagal" — bedakan keduanya saat melapor.
