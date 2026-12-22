---
name: futures-trading-playbook
description: "Rencana trade futures: entry, SL, TP, expectancy."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [trading, futures, playbook, expectancy, risk, jurnal]
triggers: ["rencana trade futures", "analisa chart futures", "hitung expectancy", "watchlist harian"]
dependencies: [python3, okx-api, state-json]
metadata:
  hermes:
    category: trading
    requires_toolsets: [terminal]
---

# Futures Trading Playbook

## When to Use
- Operator minta analisa chart / rencana trade futures (koin + time frame).
- Butuh hitungan: expectancy, size, liq price, RR, break-even win rate.
- Menyusun watchlist harian, backtest, jurnal, evaluasi sistem.

Sumber lengkap (playbook, referensi, template, jurnal): **`/root/TRADE/panel trading futures/`**
- `SOUL.md` — identitas, hukum mati, bentuk jawaban, status EKSEKUSI/TUNGGU/TOLAK
- `SKILL.md` — playbook penuh (mekanika, chart, entry, risiko, psikologi, checklist)
- `references/01-mekanika-dan-rumus.md` … `references/07-kurikulum-90hari.md` — rumus, price action, indikator/SMC, pemilihan koin, entry, risiko/jurnal, kurikulum
- `references/09-filter-arah-dan-mesin-paper.md` — filter arah dan mesin paper
- `templates/rencana-trade.md`, `templates/jurnal-trade.csv`

Bukan untuk: memilih arah BTC harian dengan mesin 6 lapis (`btc-directional-analysis`), menilai
probabilitas kontrak settlement 15 menit (`btc-15m-settlement-radar`), menghitung gerbang
ukuran/SL/TP otomatis (`futures-exec-gate`), atau mendiagnosa bot FADE (`fade-scalp-v5`).

## Istilah yang disamakan dengan mesin operator

- `fade-scalp-v5` — mesin FADE yang benar-benar ada: `/root/TRADE/uji/auto_uji.py`, panel `/trade`,
  aturan lengkap `/root/TRADE/uji/SKILL-TRADE-v5.md`. **Tidak ada `fade-scalp-v6`**; kalau dokumen lain
  menyebut v6, itu nama keliru. Playbook ini merencanakan trade manual; FADE mengeksekusi aturan bot.
- `futures-exec-gate` — tiga angka sebelum order (risk$, SL vs ATR, fee) + tabel evaluasi 30–50 trade.
- `futures-entry-precision` — `tickSz`/`lotSz`/`lever` per instrumen; kerugian akibat satu tick.
- `futures-real-market-learning` — memilah pelajaran per koin dari trade nyata.
- `btc-directional-analysis` — horizon harian/multi-TF; `btc-15m-settlement-radar` — horizon menit
  (binary, dirujuk ke Deribit + kalibrasi Brier). Jangan mencampur ketiganya dalam satu vonis.

## Rumus wajib
```
E       = W×R_win − L×R_loss                     (per trade, dalam R)
fee_R   = (2 × fee_taker) / SL%_harga             fee taker 0,05% & SL 1,25% → 0,08R
W_BE    = (1 + fee_R) / (1 + RR)                  RR 0,5 → 72% · RR 0,8 → 60%
E_net   = W×RR − L×1 − fee_R                      positif hanya bila W > W_BE
Size    = (Modal × %Risiko) / |P_entry − P_SL|
P_liq(long) ≈ P_entry × (1 − 1/lev + MMR)
TargetR = |P_target − P_entry| / |P_entry − P_SL|
```
`W_BE` tanpa `fee_R` (bentuk lama `1/(1+RR)`) menipu: pada RR 0,5 ia memberi 67% padahal kenyataannya 72%,
dan selisih 5 poin itu cukup membuat sistem yang tampak untung berakhir rugi.

## Diagnosa hasil → perbaikan yang mengubah angka

Saat bot/strategi rugi, jangan menambah indikator sebelum membedah trade yang sudah terjadi:

1. **Kelompokkan per SEBAB keluar** (TP / trail / time-stop profit / time-stop paksa / SL): jumlah, WR, total PnL,
   rata-rata PnL. Biasanya 1–2 kelompok menyumbang hampir semua kerugian; sisanya sudah bekerja dan tidak boleh diutak-atik.
2. **Kelompokkan per DURASI tahan** (0–3 / 3–6 / 6–10 / 10–15 / 15–25 menit). Titik ketika WR jatuh = titik peluruhan
   edge; taruh time-stop **di bawah** titik itu. Contoh nyata: <10 menit WR 84–100%, 15–25 menit WR 50%.
3. **Kelompokkan per fitur entry** yang direkam saat masuk (RSI TF kecil, dorongan ATR, skor, jam UTC, arah,
   searah/lawan bias). Aturan: bucket n≥3 dan WR ≤33% → hindari; n≥8 dan PnL negatif → blokir jam/arah itu.
   Jangan memblokir dari 1–2 sampel — itu overfit, bukan ilmu.
4. **Bandingkan rata-rata menang vs rata-rata kalah.** Kalau avg win < avg loss, masalahnya di **exit**, bukan entry:
   trail terlalu rapat (arm/gap kecil memotong pemenang di +0,1R) atau TP terlalu dekat setelah fee. Lebarkan trail
   sampai minimal separuh jarak TP dan biarkan pemenang berjalan ke target.
5. **Time-stop profit hanya untuk posisi lemah.** Tutup yang hijau tipis (`r_now < 0,25R`) di batas waktu; yang sudah
   >0,25R dibiarkan ke TP/trail/BE. Tanpa syarat ini semua kemenangan dipanen di angka kecil.
6. **Setiap pelajaran wajib mengubah ANGKA yang dibaca mesin** (ambang skor, RSI minimum, stretch ATR, ukuran margin,
   blokir jam/arah) pada saat keputusan diambil — bukan hanya ditulis di catatan. Buktikan dengan mengubah satu ambang
   lalu lihat kandidat yang dihasilkan berubah; pelajaran yang tidak dibaca screener/engine adalah hiasan.

Resep bedah trade (skrip bucket, contoh keluaran, urutan patch) belum disertakan sebagai berkas rujukan; pakai referensi 01-07 di atas.

## Format jawaban
```
Koin / TF · Bias HTF · Level kunci · Trigger · Invalidasi (SL) · Target TP1/2/3 + RR
Ukuran posisi (size, leverage, liq price, buffer) · Skenario gagal · Catatan derivatif
Status: EKSEKUSI | TUNGGU | TOLAK
```
Kalau data (koin/TF/harga) tidak cukup: nyatakan tidak cukup, jangan mengarang level.

## Larangan
Menjanjikan profit pasti · entry tanpa SL · menambah posisi rugi tanpa rencana · leverage tinggi untuk balas rugi · mengubah sistem tiap kali rugi.

## Indeks berkas pendukung

- `references/01-mekanika-dan-rumus.md` — 01 — Mekanika futures & semua rumus
- `references/02-price-action.md` — 02 — Price action: candle, struktur, level, pattern
- `references/03-indikator-smc.md` — 03 — Indikator, SMC/ICT, dan metodologi klasik
- `references/04-pemilihan-koin.md` — 04 — Memilih koin (filter wajib) & rutinitas screener
- `references/05-strategi-entry.md` — 05 — Strategi entry (pilih sesuai gaya, konsisten)
- `references/06-risiko-exit-psikologi-jurnal.md` — 06 — Risiko, exit, psikologi, jurnal, checklist
- `references/07-kurikulum-90hari.md` — 07 — Kurikulum 90 hari

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
## Detail references
- `references/hukum-mati-ringkas.md` — Hukum mati (ringkas)
- `references/mekanisme-mesin-yang-wajib-benar-paper-live.md` — Mekanisme mesin yang wajib benar (paper/live)
