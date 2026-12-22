---
name: fade-scalp-v6
description: 'Menjalankan mesin futures FADE v6: arah, entry, ukuran.'
version: 6.3.0
author: Hermes Agent
license: private
tags: [futures, scalping, fade, ema60, trailing, binance, live]
triggers:
  - "jalankan / diagnosa mesin FADE v6"
  - "arah dan lokasi entry FADE"
  - "aturan trailing dan SL v6"
dependencies: [python3, binance-api]
metadata:
  hermes:
    tags: [futures, scalping, fade, ema60, trailing, binance, live]
    related_skills: [futures-exec-gate, futures-entry-precision, futures-trading-playbook, futures-real-market-learning]
    requires_toolsets: [terminal]
---

# Fade Scalp v6 - aturan mengikat (uang asli)

Menggantikan v5. Semua aturan lama (fade ATR, skor gabungan, pola EMA-only) **batal**.

## When to Use

- Menjalankan atau mendiagnosa mesin futures FADE v6 (uang asli): arah, lokasi entry, ukuran.
- Operator menanyakan kenapa arah/entry/SL berbeda dari aturan, atau minta bukti track record.
- Perlu memeriksa berkas mesin (`mesin_v6.py`, `v6_state.json`, `live_ledger.jsonl`) dan panel statistik.

Bukan untuk: pemilihan ukuran/gerbang eksekusi diskret (`futures-exec-gate`), presisi tick & SL/TP satu posisi (`futures-entry-precision`), rencana trade manual (`futures-trading-playbook`), atau pelajaran dari trade nyata (`futures-real-market-learning`).

> Dipindah ke `references/1-arah-dari-tf-besar-pemicu-dari-tf-kecil-hasil.md` - detail topik ini tidak lagi memakan konteks tiap muat.

## 2. Pola candle menentukan sisi (WAJIB - kesalahan termahal)

**LONG - hammer di bawah EMA60:**
- `close_pos >= 0,60` (close di dekat atas range candle)
- wick BAWAH >= 1,5x body (atau body ~ 0 / doji)
- harga <= EMA60 x 1,006 (di bawah atau menempel EMA60)
- EMA60 boleh **mendatar atau naik sedikit** (-0,02 ... +0,25); turun tajam hanya boleh bila pola hammer muncul
- Selama pola ini ada -> **SHORT DILARANG**

**SHORT - candle breakdown menembus EMA60:**
- candle bearish, body >= 40% range (bukan doji)
- close **di bawah** EMA60, `close_pos <= 0,40`
- EMA60 slope <= -0,05 (turun jelas). EMA mendatar/naik -> jangan short

Pola ditentukan dari **candle yang sedang berjalan** di 15M. Pemindaian harus cepat (<=60 koin, siklus <=20 dtk) - pola berubah sebelum sempat entry kalau sapuan 200+ koin memakan 2 menit.

> Dipindah ke `references/3-lokasi-harga-pembeda-rugi-vs-untung.md` - detail topik ini tidak lagi memakan konteks tiap muat.

> Dipindah ke `references/4-ukuran-dan-target-setelan-aktif.md` - detail topik ini tidak lagi memakan konteks tiap muat.

## 4b. Trailing (aturan operator, mengikat)
- **ROE >= +5%** -> SL dipindah ke **entry +- 1% margin** (0,05% harga pada 20x) -> posisi tidak bisa rugi lagi.
- **ROE >= +10%** -> tutup posisi semua (market), bukan menunggu TP.
- SL awal 16% margin berlaku sampai +5% tercapai.
- **TP otomatis harus di 10% margin saat trailing aktif.** Kalau TP dipasang lebih rapat (4% margin), posisi
  ditutup TP sebelum ROE menyentuh +5% dan trailing tidak pernah jalan - aturan trailing jadi mati kertas.
- Koin bertick kasar (mis. `tickSize 1e-05`) tidak bisa memasang SL 0,05%: SL membulat ke tick terdekat, jadi
  kunci profit bisa 0,1% (lebih longgar). Laporkan persentase sebenarnya, jangan klaim 0,05%.

### Kenapa pembulatan itu pasti (dokumentasi Binance, 2026-12-21)

`PRICE_FILTER` di `GET /fapi/v1/exchangeInfo` mensyaratkan `(price - minPrice) % tickSize == 0`
(sama untuk `stopPrice`). Jadi SL 0,05% dari entry yang jatuh di antara dua tick **tidak mungkin**
dipasang apa adanya - `newOrder` akan menolak (error -1111 `Precision is over the maximum` atau
-4014 `Price not increased by tick size`). Hitung tick terdekat dari `tickSize` per simbol **sebelum**
mengirim, lalu laporkan persen riil. `LOT_SIZE.stepSize` berlaku sama untuk `quantity`.
Batas laju akun USD(S)-M: **2400 weight/menit** dan **1200 order/menit** - pemindaian <=60 koin per
siklus aman, tetapi retry loop tanpa jeda bisa menghabiskan weight dan memblokir entry.

## 6. Rem kerugian - DIHAPUS atas perintah operator
Mesin jalan terus tanpa jeda otomatis. Yang tetap: jeda 30 menit per simbol setelah entry.

## 7. Berkas mesin
- `mesin_v6.py` (PM2 `mesin-v6`), saklar berhenti `V6-STOP` (ada = berhenti).
- `v6_state.json` (modal, koin, penghitung), `v6_pelajaran.json` (pelajaran terverifikasi), `live_ledger.jsonl` (setiap entry + SL/TP asli).
- Panel statistik: `live-fast` (posisi + SL/TP), `live-stats` (statistik/histori). Mesin statistik lama yang memanggil Tor per baris bisa menggantung >2 menit - pakai file posisi, jangan request per baris.

## 9. Ketika operator mempertanyakan konsistensi ("kamu plinplan")
Jangan membela diri dan jangan sekadar mengulang kesimpulan. Urutannya:
1. **Ukur akurasinya di depan dia**: jalankan backtest sinyal yang sama pada data historis (resep di
   `references/validasi-sinyal.md`), laporkan `n sinyal - TP - SL - winrate` dan bandingkan dengan WR impas.
2. **Sebutkan perubahan input mana yang mengubah arah**, dengan angka sebelum->sesudah. Arah yang berubah karena
   data berubah bukan plinplan; arah yang berubah tanpa pengukuran baru itulah plinplan.
3. **Perbaiki aturannya di kode saat itu juga**, bukan menjanjikan perbaikan.
4. **Tampilkan track record di panel** (WR historis 15M & 1H + garis impas) supaya angka di layar selalu bisa dinilai.
5. Tutup dengan batas kejujuran: akurasi 64% berarti 65 menang / 35 kalah per 100 trade - filter arah, bukan jaminan.

**Aturan anti-flip-flop:** satu candle 15M tidak boleh membalik arah; minimal harus mengubah komposit 1H/4H atau
membalik konfluensi >=2 TF dari 4. Kalau tidak, jawabannya "arah belum berubah, ini hanya noise".

## Rujukan lanjutan

- `references/10-menyusun-daftar-kandidat-saat-operator-mi.md`
- `references/11-pemantauan-posisi-live-notifikasi-anti-sp.md`
- `references/14-paper-trading-untuk-membuktikan-sinyal-ua.md`
- `references/13-bias-tunggal-jangan-pernah-mencampur-arah.md`
- `references/5-eksekusi-setiap-posisi-wajib-punya-sl-tp-d.md`
- `references/8-pola-kesalahan-yang-sudah-terbukti-mahal.md`
- `references/12-kalibrasi-keyakinan-dan-batas-leverage-at.md`

## Verifikasi

- Bandingkan `live_ledger.jsonl` terakhir dengan aturan: tiap entry punya SL + TP, SL awal 16% margin, TP 10% margin.
- Untuk tiap posisi yang ROE-nya pernah >= +5%, cek SL sudah di entry +- 1% margin (setelah pembulatan tick).
- Satu koin tick kasar: laporkan persen SL riil dari tickSize, bukan angka 0,05% di kertas.
- Uji `V6-STOP` ada -> mesin berhenti; dihapus -> jalan lagi. Dua pengamatan, bukan asumsi.

## Sumber diperiksa

- `https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/common-definition` - `PRICE_FILTER` (`(price-minPrice) % tickSize == 0`, juga `stopPrice`), `LOT_SIZE.stepSize`, batas 2400 weight/menit & 1200 order/menit (dibuka 2026-12-21).
- `https://developers.binance.com/docs/derivatives/usds-margined-futures/trade/rest-api/Position-Information-V2` - endpoint posisi USD(S)-M untuk rekonsiliasi (hasil pencarian 2026-12-21; tidak dibuka).
- `https://academy.binance.com/en/articles/what-are-stop-loss-and-take-profit-levels-and-how-to-calculate-them` - semantik SL/TP (hasil pencarian 2026-12-21; tidak dibuka).
