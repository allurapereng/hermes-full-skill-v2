# Backtest gerbang LAYAK BELI (1.147 koin, 10 Okt 2026)

Data: `data/analisa-layak-1pasar.jsonl` (1.339 koin) → `analisa-layak-2puncak.jsonl`
(1.147 ok). Metrik `kali_puncak_notif` = puncak candle SETELAH detik notif ÷ harga
candle terdekat detik notif — persis "kalau beli pas notif". Statistik dihitung
hanya untuk koin dengan jendela candle ≥ 60 menit setelah notif (574 koin) supaya
tidak mencampur koin yang belum sempat bergerak.

Perkakas: `tools/analisa_layak_puncak.py` (sweep, resumable) + `tools/laporan_layak.py`
(ringkasan per gerbang, `laporan_layak.py [menit_min]`).

## Dasar

| metrik | nilai |
|---|---|
| ≥1,5x | 37,1% |
| ≥2x | 23,0% |
| ≥3x | 11,5% |
| median | 1,24x |
| gagal naik 20% | 48,1% |

## Gerbang SAAT NOTIF yang benar-benar nyaring

| gerbang | n | ≥2x | median |
|---|---|---|---|
| liq0 > $5.000 | 13 | **76,9%** | 2,52x |
| liq0 > $3.000 | 29 | **48,3%** | 1,98x |
| liq0 > $1.490 | 58 | 37,9% | 1,45x |
| liq0 > $1.490 + X > 7 hari | 19 | **52,6%** | 2,16x |
| X umur > 30 hari | 28 | 46,4% | 1,89x |
| X umur > 7 hari | 37 | 37,8% | 1,77x |
| mcap0 > $30k | 11 | 72,7% | 2,48x |
| mcap0 $7k-$30k | 43 | 30,2% | 1,38x |
| mcap0 < $7k | 520 | 21,3% | 1,16x |

**Tidak berguna / netral:** `skor` (semua band ~22-24%), `pemegang0` (n kecil,
25%), `top1_0`, `dev0`, umur domain.

Kesimpulan: **likuiditas saat notif adalah prediktor terkuat**, disusul umur akun X.
Kombinasi `liq0 > $1.490` + `X > 7 hari` = 52,6% ≥2x. Ambang KUAT $1.490 yang
sekarang ada masih ~dasar+14 poin; naik ke $3.000 (atau tambah label terpisah
untuk > $5.000) memberi lompatan mutu.

## Jendela keluar (koin yang pernah ≥1,5x, n=213)

median 294 s · p25 83 s · p75 1.013 s

| puncak tercapai | kumulatif |
|---|---|
| ≤2 menit | 31,0% |
| ≤5 menit | 50,2% |
| ≤10 menit | 63,8% |
| ≤30 menit | 83,6% |
| ≤60 menit | 89,2% |

Artinya aturan "2 menit gagal capai +100% → jual semua" memotong separuh peluang
sisa; kalau ingin menangkap 84% puncak, jendela perlu ±30 menit.

## Jebakan membaca data ini

- `liq_kini` (likuiditas SEKARANG) jangan dipakai sebagai gerbang — itu bias
  penyintas (koin mati jadi liq 0 walau dulu besar). Pakai `liq0`/`mcap0`/`*0`
  yang diambil SAAT NOTIF.
- Candle GT dibatasi 1.000 menit (16,7 jam) → puncak setelah itu tidak terukur,
  jadi angka ≥Nx adalah BATAS BAWAH.
- Koin dengan `n_candle` kecil (pool baru beberapa menit) → puncak belum terjadi,
  under-count; itulah alasan filter jendela ≥60 menit.
- `pemegang0` sering `None` karena jalur notif juga gagal baca pemegang untuk
  koin yang belum keindeks Jupiter — jangan simpulkan "pemegang tidak penting"
  dari sampel 20 koin.
