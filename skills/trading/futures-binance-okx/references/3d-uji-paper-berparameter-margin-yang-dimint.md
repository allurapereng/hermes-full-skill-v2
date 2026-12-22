# 3d. UJI PAPER BERPARAMETER MARGIN (yang diminta operator: "SL 25% margin, lev 20x")

## 3d. UJI PAPER BERPARAMETER MARGIN (yang diminta operator: "SL 25% margin, lev 20x")
Saat operator menyebut SL dalam **persen MARGIN**, ubah dulu ke persen HARGA — kalau tidak, SL 25% dibaca sebagai
pergerakan harga 25% dan seluruh hasil uji jadi fiksi:
```
sl_harga   = sl_pct_margin / leverage          # 25% / 20x = 1,25% gerak harga
TP_harga   = RR × sl_harga                     # RR 2 → 2,5%
f_R        = leverage × (fee_in + fee_out) / sl_pct_margin   # 20 × 0,001 / 0,25 = 0,08R
W_BE       = (1 + f_R) / (1 + RR)              # 1,08 / 3 = 36%
rugi/trade = sl_pct_margin × margin / equity   # 0,25 × 100 / 500 = 5% equity
```
Implikasi yang wajib dilaporkan ke operator SEBELUM dia membaca hasil: dengan RR 1:2 **win rate di bawah 36% = uji merah**
walau sesekali menang besar; dan satu SL menghabiskan ~5% equity, jadi 3 posisi bersamaan = risiko ~16%.

Aturan engine uji:
- Modal uji, margin/trade, leverage, SL-margin, dan RR disimpan di satu `CFG` dan **ditampilkan di panel** — kalau
  parameter hanya hidup di kepala, hasil tidak bisa ditinjau ulang.
- `margin = min(margin_per_trade, equity × 0,25)` supaya modal uji tidak habis dalam satu putaran; berhenti bila
  `equity < min_equity`.
- Fee taker **dua sisi** dihitung per trade (`notional × fee × 2`); tanpa itu win rate terlihat lebih baik daripada kenyataan.
- Tutup posisi memakai **harga SL/TP**, bukan harga terakhir saat terdeteksi — kalau tidak, gap membuat PnL tampak lebih
  baik daripada fill yang realistis.
- Riwayat append-only (`histori.jsonl`) + agregat per koin: operator menilai dari "untung di koin apa", bukan hanya total.
- Jangan buka koin yang baru ditutup dalam 15 menit (cooldown) — tanpa itu, SL yang sama langsung dibuka ulang dan
  kerugian berlipat pada satu setup buruk.
- **State dibaca ULANG dari disk di awal setiap siklus**, dan berkas state hanya ditulis dari salinan yang baru dibaca.
  Engine yang memuat state sekali di memori lalu menulisnya kembali tiap siklus akan MENIMPA perubahan dari luar — posisi
  yang dibuka lewat skrip terpisah (atau setelan dari panel) hilang pada siklus berikutnya tanpa error, dan panel
  menunjukkan satu posisi lebih sedikit daripada kenyataan. Verifikasi: buka satu posisi dari luar, tunggu dua siklus,
  pastikan posisi masih ada.
- **Membuka posisi dari luar wajib lewat fungsi entry milik engine** (`buka(state, sinyal)`), bukan dengan mengedit JSON
  state secara manual — supaya gerbang presisi/ukuran milik engine tetap berlaku — lalu simpan state dan restart engine
  sekali agar ia memuat state baru.

> Dipindah ke `references/3e-semesta-simbol-akuntansi-uji-aturan-operator.md` — detail topik ini tidak lagi memakan konteks tiap muat.

> Dipindah ke `references/3f-belajar-dari-lapangan-tiap-trade-menang-atau.md` — detail topik ini tidak lagi memakan konteks tiap muat.

