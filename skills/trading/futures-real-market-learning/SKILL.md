---
name: futures-real-market-learning
description: "Ubah hasil trade nyata jadi aturan filter bot."
version: 1.2.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [trading, futures, backtest, expectancy, journal]
triggers: ["belajar dari trade", "evaluasi hasil bot futures", "blokir koin", "statistik win rate"]
dependencies: [python3, state-json-ledger, auto-uji-bot]
metadata:
  hermes:
    category: trading
    requires_toolsets: [terminal]
---

# futures-real-market-learning

Skill ini **tumbuh dari hasil lapangan** (paper/real) bot `auto-uji`. Bagian "STATUS ILMU" dan "PELAJARAN TERBARU" ditulis otomatis oleh `/root/TRADE/uji/belajar.py` setiap kali ada trade ditutup — jangan edit manual; ubah aturan/format di skrip lalu jalankan ulang.

## When to use

- Mengevaluasi mengapa entry menang/kalah pada kondisi pasar nyata.
- Menyesuaikan filter (skor minimum, koin diblokir, arah) berbasis bukti trade.
- Menyiapkan upgrade strategi sebelum menaikkan modal.
- Operator bertanya "koin/blokir mana yang harus dilepas".

Bukan untuk: mengubah eksekusi/ukuran posisi (`futures-entry-precision`), mengejar insiden tick (`futures-entry-precision`), atau strategi entry (`fade-scalp-v5`).

## 1. STATUS ILMU

- versi: **v18** · trade dianalisis: **175** · pelajaran: **80**
- min_skor searah: **30** · lawan-bias: **50** · ambang stretch: **1.2 ATR** · margin factor: **1.0**
- blocklist: **STRK, AAVE, SAND, ASTER, SOPH, WIF, GRAM, PI** · arah diblokir: **—**
- terakhir diperbarui: 2026-11-15T19:24:51Z

## 2. ATURAN BELAJAR (dipaku dari lapangan)

1. Satu trade = satu data. Konteks wajib direkam saat entry (bias BTC, skor, RSI, ATR, funding, volume, jam).
2. Bucket dengan ≥3 trade dan WR ≤33% → **tandai untuk dicek**; WR ≥60% dan ≥4 trade → **perkuat**. Ini sinyal, bukan bukti: dengan n < 30, beberapa trade besar bisa menentukan seluruh hasil (lihat bagian 3).
3. Koin dengan ≥2 trade tanpa menang → **blokir sementara**; catat tanggal dan alasan agar bisa dicabut.
4. Arah dengan ≥10 trade dan WR <25% → **blokir arah** sampai dievaluasi ulang.
5. Setiap 10 trade → versi naik; perubahan parameter dicatat, bukan didiamkan.
6. Jangan menaikkan ukuran setelah rugi; ukuran naik hanya bila WR terbukti di atas ambang.

## 3. Batas statistik yang wajib disebut

- Aturan praktis: <30 trade hampir tidak menjawab apa-apa; 30–100 baru mendeteksi edge besar; 100–300 untuk edge moderat; ratusan untuk irisan per kondisi. Jadi bucket 3–5 trade adalah petunjuk, bukan dasar menaikkan modal.
- **Kutip interval, bukan titik.** WR 70% dari 30 trade: Wilson 95% = **[52,1%, 83,3%]**, Clopper-Pearson 95% = **[50,6%, 85,3%]** — batas bawahnya masih dekat 50%, jadi belum bukti edge setelah fee. Tabel cepat (Wilson 95%, WR titik 70%): n=10 → [39,7; 89,2]; n=30 → [52,1; 83,3]; n=100 → [60,4; 78,1]; n=300 → [64,6; 74,9]. WR 55% butuh n≈100 baru batas bawahnya di atas 50% ([45,2; 64,4] di n=100). Selalu cetak `n` dan interval saat mengklaim filter.
- Ukur edge dengan t-stat: `t = mean / (sd / sqrt(n))`; butuh sekitar `t >= 2` sebelum menyebut sebuah filter ber-edge. `n` yang dibutuhkan ≈ `(2 / (mean/sd))²`.
- Untuk irisan (per koin, per jam, per RSI), hitung `n` per irisan dan sebut `n`-nya saat mengutip WR. Jangan membandingkan bucket yang `n`-nya beda jauh tanpa menyebut ketidakpastian.
- Uji banyak filter sekaligus = multiple testing; satu filter yang "menang" dari 20 percobaan bisa kebetulan. Wajib ada jendela uji di luar data pemilihan (split waktu).
- Sumber: `tesseratrades.com/learn/backtest-sample-size` (aturan 30/100, rumus t).

## 4. PELAJARAN TERBARU

- KOIN WLD: 6 trade, menang 5 (83.3%), avg 0.44R → perkuat / boleh size penuh
- KOIN ZEC: 10 trade, menang 7 (70.0%), avg 0.15R → perkuat / boleh size penuh
- KOIN INIT: 5 trade, menang 2 (40.0%), avg -0.47R → hindari / perkecil
- KOIN W: 4 trade, menang 4 (100.0%), avg 0.45R → perkuat / boleh size penuh
- KOIN PENGU: 4 trade, menang 3 (75.0%), avg -0.0R → perkuat / boleh size penuh
- KOIN VVV: 5 trade, menang 5 (100.0%), avg 0.51R → perkuat / boleh size penuh
- KOIN ZRO: 5 trade, menang 5 (100.0%), avg 0.62R → perkuat / boleh size penuh
- KOIN AKE: 7 trade, menang 3 (42.9%), avg -0.2R → hindari / perkecil
- RSI15 30-45: 49 trade, menang 35 (71.4%), avg 0.14R → perkuat / boleh size penuh
- RSI15 <30: 31 trade, menang 23 (74.2%), avg 0.15R → perkuat / boleh size penuh
- RSI15 >60: 10 trade, menang 1 (10.0%), avg -0.5R → hindari / perkecil
- STOCH15 25-50: 11 trade, menang 8 (72.7%), avg 0.04R → perkuat / boleh size penuh

## Langkah kerja

1. Baca ledger `state.json` → `trades`; hitung per **posisi** (TP1 + sisa = satu posisi), bukan per record.
2. Kelompokkan per koin, arah, jam UTC, RSI/ATR bucket; cetak `n`, WR, avg R tiap bucket.
3. Terapkan aturan bagian 2 sebagai kandidat; tandai mana yang `n`-nya sudah ≥30 dan lolos split waktu.
4. Ubah satu parameter per iterasi; catat versi + tanggal; jalankan ≥20 trade baru sebelum menyimpulkan.
5. Perbarui skill lewat `belajar.py`, bukan sunting tangan.

## Contoh

```bash
python3 /root/TRADE/uji/belajar.py --dry          # lihat rule yang akan ditulis
python3 - <<'PY'
import json,statistics as st
d=json.load(open('/root/TRADE/uji/state.json'))['trades']
r=[t['r'] for t in d if t.get('sebab')]
print(len(r), round(st.mean(r),3), round(st.mean(r)/(st.stdev(r)/len(r)**0.5),2))
PY
```

Interval Wilson tanpa dependensi (tempel di analisis bucket):

```python
import math
def wilson(k, n, z=1.96):
    p = k/n; d = 1 + z*z/n
    c = (p + z*z/(2*n))/d
    h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return round(100*(c-h), 1), round(100*(c+h), 1)
print(wilson(21, 30))   # (52.1, 83.3)
```

## Edge case

- Trade dengan `sebab` kosong/belum ditutup → jangan dihitung.
- Koin delisted / simbol berubah → blokir lama tidak berlaku untuk simbol baru; cek ulang.
- Ledger di-reset → arsipkan dulu; jangan menghapus riwayat yang menjadi dasar blokir.
- Musim pasar berubah (volatilitas turun) → WR historis bukan jaminan; perlakukan aturan sebagai prior, bukan kepastian.

## Guardrail

- Jangan menyimpulkan dari `n` kecil; sebut `n` setiap kali mengutip persentase.
- Jangan menaikkan modal/ukuran atas dasar bucket < 30 trade.
- Catat setiap perubahan parameter (versi, tanggal, alasan); jangan mengubah `belajar.py` untuk memaksa hasil.
- Bukan nasihat investasi; sampaikan risiko dan drawdown.

## Kriteria selesai

- [ ] Angka `n`, WR, avg R untuk bucket yang dibahas dicantumkan.
- [ ] Perubahan aturan tercatat di versi + tanggal; satu iterasi = satu parameter.
- [ ] Ada bukti 20 trade baru (atau penjelasan kenapa belum cukup) sebelum menyimpulkan.
- [ ] `belajar.py` dijalankan ulang dan menghasilkan aturan yang sama (stabil).

## Sumber

- `https://openbacktesting.com/blog/trading-win-rate-confidence-interval` — Wilson 95% [52,12; 83,34] & Clopper-Pearson [50,60; 85,27] untuk 21/30, koreksi dependensi serial.
- `https://davidhbailey.com/dhbpapers/deflated-sharpe.pdf` — Deflated Sharpe Ratio: koreksi seleksi setelah banyak percobaan (multiple testing).
- `https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7549165` — berapa banyak trade sebelum Kelly bisa dipercaya (parameter uncertainty).
