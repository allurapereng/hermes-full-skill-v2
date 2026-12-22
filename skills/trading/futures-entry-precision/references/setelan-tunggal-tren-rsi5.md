# Setelan TUNGGAL terpilih — 2026-12-10 (perintah operator: 'satu setingan, tidak perlu eval')

## Varian aktif: `tren4_rsi5_atr4h_rr2`

| Parameter | Nilai |
|---|---|
| Tren | harga vs EMA50 & EMA200 pada 5M **dan** 4H (keduanya searah) |
| RSI | 5M, ambang 35 (LONG bila <=35, SHORT bila >=65), mode 'sentuh' |
| Lokasi | jarak ke EMA50 15M <= 1,2 x ATR15 (DEKAT=1,2) |
| TP | **2,0 x ATR(4H)** |
| SL | **1,0 x ATR(4H)** |
| Time-stop | 480 menit (96 bar 5M) |
| Ukuran | margin $30 · lev min(20, lever_max koin), dipakai <=10 · maks 3 posisi |
| ATR keras | tolak ATR15 < 0,30% atau > 1,40% |
| Cooldown | 30 menit per koin |

## Bukti backtest (153 koin, 60 hari, fee 0,05%/sisi)

```
n=1.233  WR 51,3%  EV +$1,28/trade  PF 1,15  net +$1.575  t=1,79
WR impas 47,8% (di bawah WR => ada margin nyata)
jackknife5 (buang 5 koin terbaik) EV +$0,50  => tetap positif (ini yang mengalahkan
   varian EV lebih tinggi tapi jackknife negatif, mis. dekat12_rsi15_lev10_atr15:
   EV +$1,18 tapi jackknife -$1,96).
```

## Kenapa varian ini, bukan yang EV-nya lebih besar

70 varian diuji sekali jalan (`python3 trend_rsi.py bt`). Aturan pemilihan yang dipakai:
1. **jackknife5 harus tetap positif** (bukti bukan dari 3-5 koin keberuntungan);
2. PF > 1,1 dan WR > WR impas;
3. n >= 100 (bukan 20-100 trade yang bisa kebetulan);
4. t-stat sebagai pengingat: t=1,79 berarti **signifikansi belum kuat** — jangan dinaikkan
   lotnya melebihi modal uji sampai t >= 2 muncul di data lapangan.

## Cara menerapkan ulang (reproducible)

```bash
cd /root/TRADE/uji
trend_rsi.py fetch --days 60      # 153 koin, ~96 s
trend_rsi.py bt                   # tabel semua varian -> trsi_bt.json
grep -nE "^VARIAN|^TP_ATR|^SL_ATR|^HOLD_MENIT|^LEV_KAP|^DEKAT" buka_tren.py   # harus cocok tabel di atas
python3 reset_modal.py            # arsip state lama + state baru $200
pm2 restart buka-tren paper-sinyal
```

## Pitfall (GEJALA -> OBAT)
- GEJALA: `trend_rsi.py bt` balas 'TIDAK ADA CACHE' -> OBAT: jalankan `fetch --days 60` dulu
  (cache trsi-cache/ ikut terhapus saat pembersihan disk).
- GEJALA: bot 0 posisi berjam-jam padahal backtest bilang 20 sinyal/hari -> PERIKSA TIGA HAL INI DULU
  (ketiganya nyata terjadi 2026-12-10/11 dan berlapis):
  1. **Bentuk state**: `paper_state.json` WAJIB `"posisi": []` (list). Kalau `{}` (dict), `s["posisi"].append()`
     melempar `AttributeError: 'dict' object has no attribute 'append'` dan SETIAP kandidat gagal dibuka;
     gejalanya cuma terlihat di `sesi-tren.log`, panel tetap tampil kosong tanpa error.
  2. **Jendela deteksi**: `latest()` hanya menguji bar terakhir sementara backtest menguji SEMUA bar ->
     setup 5-10 menit lalu terlewat. Obat: cek 3 bar terakhir (`for _k in (1, 2)`), label `[bar-N]`.
     Terbukti: 0 -> 10 kandidat dalam satu putaran.
  3. **RSI yang dilaporkan**: baca `param['rsi']`; `[5,35,'sentuh']` berarti angka penentu RSI **5M**,
     bukan RSI15 yang tampil di log lama.
- GEJALA: header log buka-tren menulis 'RSI15/ATR1H' padahal VARIAN=rr2 -> itu teks hardcoded;
  yang menentukan tetap `tr.latest(VARIAN)`. OBAT: perbarui teks agar laporan jujur.
- GEJALA: 0 kandidat berhari-hari -> periksa `SEBAB GUGUR` di sesi-tren.log: warmup (data 4H kurang),
  tren campur, RSI tidak ekstrem. Selama sebabnya itu, mesin DIAM = perilaku benar (bukan galat).
