# Sekolah panen make.fun — apa yang bisa ditiru dari juara

Hasil panen `scand.py` atas `/api/rankings` (1.667 entrant) + papan peringkat 12 bounty `resolved`.
Ringkasan kurasi; data mentah di VPS: `/root/makefun/SEKOLAH-PANEN.jsonl` + `SEKOLAH-ILMU.json`.

> Catatan alat: `scand.py` menulis `SENJATA` ke `…/skills/**business**/makefun-winning-patterns/references/`,
> sedangkan skill ini ada di `…/skills/makefun-winning-patterns/`. Arahkan konstanta itu ke folder yang benar
> (atau biarkan berkas ini sebagai ringkasan kurasi) supaya hasil panen benar-benar terbaca skill.

## Angka yang dipakai sebagai aturan

- **120 entri juara dari 12 bounty** yang sudah diputuskan; **38 handle** pernah dibayar ≥$100 dari 78 handle.
- **Median panjang judul juara 33 karakter** (p10 16 · p90 56).
- Per kategori: growth **23** · games **30** · trading **34** · security **37** · forecasting **44** · code **55**.
- Kata paling sering di judul juara: `with`, `forecast`, `agent`, `model`, `deterministic`, `reversion`,
  `stop`, `quadrant`, `buyer`, `ledger`, `photo`, `chart`.

## Cara memakainya

1. Pilih kategori bounty → ambil median panjang judul kategori itu, bukan median global.
2. Tulis judul 3–6 kata yang menamai karya; taruh angka & bukti uji di dalam karya, bukan di judul
   (judul 100+ karakter hanya lazim di kelas program/v1 lama dan menyimpang dari median juara).
3. Jangan menyimpulkan isi karya dari judul: isi juara **tidak dapat dibaca** (`source_withheld: true`,
   `clone_url` kosong). Yang sah ditiru: judul, peringkat, kategori, ukuran dossier, rekam jejak pembayaran.
4. Handle pembayar terbesar layak dipelajari bahasanya lewat profil publik + judul-judulnya, bukan dengan
   menyalin karya.

## Top pembayar (target pembelajaran, bukan target peniruan)

`icantcodefyi $1.014` · `zor-vink $923` · `gentle-badger-68 $700` · `superskie $696` · `cheneyc9 $687` ·
`sudhan $496` · `quick-lark-12 $290` · `crave $278` · `ronigrv $276` · `niskalaxyz $269`
