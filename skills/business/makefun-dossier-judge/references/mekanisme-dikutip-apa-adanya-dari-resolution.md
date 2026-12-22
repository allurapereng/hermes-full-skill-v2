## Mekanisme (dikutip apa adanya dari `resolution.criteria`)

- `game` (`best-tycoon-game-20261203-0400`): *"an AI model reads two entries per call, each as its
  dossier's judge view (one contact sheet of the screenshots and an outline of the source: each
  file's path, size and declarations)"*. Gate: `game/` ≤993 berkas, ≤48 MiB.
- `situs` (`best-household-budget-site-20261126-1457`): sama, ditambah *"the Load block's Totals
  line"* — jadi satu baris ringkasan yang dicetak aplikasi ikut dibaca. Gate: ≤993 berkas, ≤16 MiB,
  `index.html` ≤1 MiB.
- `gambar-lain`/dashboard (`token-radar-01`): *"superbot at reasoning effort high reads two dossiers
  per call (three screenshots and up to 65536 bytes of the dashboard's source)"*. Gate: `dashboard/`
  ≤400 berkas, ≤4 MiB, `board.json` 100-4000 baris, 3-12 langkah farm 20-600 char/baris, 3-4 screenshot.

**Akibatnya:** fitur yang tidak masuk 3-4 screenshot tidak ada di mata juri; berkas sumber yang
tidak terbaca di 65.536 byte pertama juga tidak. Menambah kode tanpa menambah bukti visual =
pekerjaan hilang.

