# Skor dev — apakah peluncuran BERIKUTNYA layak diikuti

```bash
python3 ~/.claude/skills/gmgn-dev-score/dev_score.py <chain> <dev_address> [max_pages]   # default 25
```
Skrip mencetak satu objek JSON ke stdout (progres di stderr), tidak menulis laporan. `max_pages`
hanya membatasi penelusuran trade; naikkan untuk dev dengan ratusan peluncuran — JSON menyebut
bila terpotong.

- **Alamat token?** Petakan dulu: `token info --raw` → `dev.creator_address`; sebut alamat hasilnya.
- **Rantai tak disebut?** Probe `portfolio created-tokens` **berurutan** (paralel memblokir kunci),
  analisis hanya rantai `open_count` tertinggi, sebut sisanya ditunda.
- `scored: false` → jangan mengarang. `index_empty` → dompet kosong **atau** indeks rusak; sebut
  kedua bacaan, minta cek ulang.

Verifikasi klaim absolut ("tak pernah dump") diam-diam via `portfolio activity`; bicara hanya bila
hasilnya **membantah** laporan.

## Kerangka laporan (bentuk tetap, kata-kata milikmu, terjemahkan nama seksi)

Judul `## Dev score · <addr 10 awal…4 akhir> · <CHAIN>`; seksi `###`, urutan tetap:

1. vonis tanpa judul: `TOTAL / 100` + band, CONDUCT, POWER · 2. rekam dump terbuka · 3. apa yang
menggeser skor (satu per butir) · 4. koin terbaiknya (alamat penuh, tabel peak/now/drawdown/holder/
pool/tradeable/umur, prosa posisi) · 5. apa yang ia lakukan · 6. supply pindah (hilang bila
`cross_wallet.moves` kosong — nyatakan di §5) · 7. bundel saat pembukaan (hilang bila
`bundler.median` null) · 8. batas cakupan · 9. tindakan (empat bagian: beli/tidak · kapan · sumber
kerugian · kepercayaan).

Format: dolar ASCII + ribuan; persen satu desimal; tanpa emoji/ASCII art; bold hanya vonis, band, §9.

## Aturan isi

- `score.band` = vonis, jangan dilembutkan. `stay_away` dengan `power` besar justru kasus dua sumbu:
  koin lama yang besar tak membeli kembali rekam dump.
- **Hasil ≠ perilaku**: survival, graduasi, drawdown milik POWER, bukan yang ia lakukan ke holder.
- Jangan menyebut angka yang tidak dibawa JSON; `null` = tidak terukur. Simbol disalin apa adanya,
  `「」` dipertahankan.
- Tiap penyesuaian menyala, satu per baris, sebut **akibatnya**: shrink menarik skor tak terbukti
  ke 60 (= belum bisa dinilai); cap = skor bagus yang ditahan. Sisi tipis lewat `coins_with_trades`
  dan `career_days`, bukan jumlah peluncuran.
- Koin terbaik: `top` + `flagship` (peak, now, drawdown, holder, pool, tradeable, umur) + posisi
  flagship; `flagship.holds` `null` = diam soal kantongnya.
- Yang ia lakukan: `his_trades.fastest_first_sell_s`, `median_pull_multiple`, `launches.total/on_curve/
  tradeable`, `liquidity.drained/partial/ignored_rows`.
- Supply pindah: pindah bukan dump, `pending` tak masuk laju dump, pindah belum terverifikasi bisa
  lock/exchange — jangan menuduh.
- Bundel: dilaporkan, **tidak diskor** (tak bisa memisahkan alt miliknya dari bundler/sniper).
- Cakupan: `book_truncated` (buku hanya jendela), `trade_history_truncated`/`unresolved_coins`
  (laju dump adalah lantai — ia tampak lebih bersih), `implausible_peaks` (sebut koinnya),
  `career_days_is_floor`.
- Bagian "apa yang harus dilakukan": kapan **wajib mengutip `fastest_first_sell_s`**, bukan median
  (median pernah menyarankan masuk 2,7 hari pada dev yang mulai menjual 4,6 menit).
- Laporan = seluruh jawaban (tanpa pengantar/ringkasan/tawaran lanjut). Di luar laporan hanya:
alamat kreator yang dipetakan.
