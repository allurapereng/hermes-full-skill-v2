# BELIJUAL v2 — mesin keputusan & pengukuran winrate

Berlaku untuk `/root/belijual` (port 8113, proksi `/belijual/`).

## Sumber koin (v2)

Hanya **dua**:
1. `/analisa` → koin berstatus **NAIK** saja.
2. `/dexpaid` → koin **lolos** DEX PAID.

Scanner umum **dimatikan** (`_koin_umum()` tidak dipanggil lagi). Alasan terukur: daftar umum
membuat 200-360 koin, sebagian besar mati, dan membaca grafiknya menghabiskan kuota
Dexscreener yang seharusnya dipakai koin yang benar-benar bergerak.

## Mesin keputusan (`v2.py::putuskan`)

Skor kualitas 0-100 dari 7 komponen — **bukan** daftar kelengkapan identitas:

| komponen | maks | isi |
|---|---|---|
| tren | 20 | EMA9>EMA21, higher-high 3 candle, mcap di atas EMA21 |
| momentum | 20 | pita sehat 3-25%; >80% = veto "terlalu ekstrem" |
| arus & volume | 15 | pembeli >60%, volume/mcap 0,15-3× |
| likuiditas | 15 | liq/mcap ≥8% (15), ≥4% (11), ≥1,5% (7), di bawah = veto |
| distribusi | 10 | top-10 <30%, dev <8% |
| kesegaran | 10 | umur 3-25 menit paling ideal |
| risiko | 10 | drawdown >-10%, RSI <70 |

Ambang: `SKOR_BELI=62`, `SKOR_BELI_KUAT=75`. Kelas tetap hanya `beli` / `tunggu`.

### Veto (langsung MENUNGGU, apa pun skornya)
- momentum > 80% atau < -1%
- likuiditas < 1,5% mcap
- grafik SPIKE / FADE / TURUN
- bahaya instan rilis, harga di bawah rilis
- RSI ≥85 + momentum ≥50 (overbought ekstrem)
- drawdown ≤ -35%
- candle < 6 (data belum cukup)

## Level TP/SL dari volatilitas (ATR)

`atr()` dihitung dari candle 30 detik (mcap sebagai proxy harga).

```
TP1 = clamp(3,0 × ATR%, 18, 70)
TP2 = clamp(6,0 × ATR%, 36, 140)
SL  = -clamp(1,5 × ATR%, 10, 22)   # mcap < $20K dipaksa minimal -12%
RR  = TP1 / |SL|
```

Kenapa SL minimal 10%: tiga sinyal pertama v2 (SL -8%) kalah semua karena koin mcap kecil
bergerak 8% dalam hitungan detik — itu derau, bukan pembalikan tren.

## Rejim pasar (breadth)

Dihitung dari ringkasan `/analisa`: `breadth = naik / (naik+turun+datar) × 100`.

| breadth | rejim | tambahan ambang beli | momentum minimal |
|---|---|---|---|
| < 15% | lesu | +8 | 5% |
| 15-35% | normal | 0 | 2% |
| > 35% | panas | -3 | 0% |

Saat pasar lesu panel menolak beli hampir semua koin — itu memang tujuannya.

## Winrate terukur (bukan klaim)

Tabel `sinyal` di `riwayat.db`:

```sql
sinyal(id, mint, t, mcap_masuk, tp1, sl, skor, sinyal, hasil, t_tutup, mcap_tutup)
```

- Setiap sinyal BELI dicatat **sekali per koin** (satu posisi terbuka). Wajib dikunci
  (`threading.Lock`) karena `ambil()` berjalan dari jalur HTTP **dan** pemanas latar —
  tanpa kunci, koin yang sama tercatat 2-3× dalam detik yang sama.
- `_nilai_sinyal()` menutup posisi: mcap ≥ TP1 → `menang`; ≤ SL → `kalah`;
  lewat 60 menit → `kedaluwarsa`. Harga diambil dari jalur kilat (`_KILAT`), cadangan `snap`.
- `_winrate()` menghitung 24 jam terakhir; panel menampilkan `winrate v2 (terukur)` + `n`.

Sampel kecil = angka belum berarti. Jangan menyimpulkan apa pun sebelum ≥ 30 sinyal tertutup.

## Batas backtest historis (penting)

`uji_v2.py` membaca `riwayat.db` (snap 5 menit, 3 hari). Hasil uji 3 Nov: dari 9.162 titik,
**9.102 berakhir "seri"** karena mcap di `snap` sering bernilai sama berulang (sampling agen
riwayat hanya menyalin nilai terakhir). Artinya data historis kita **terlalu kasar** untuk
menghitung winrate retrospektif yang layak dipercaya.

Karena itu v2 **tidak** menyetel ambang dari backtest yang lemah — ambang dipilih dari
prinsip trading (tren + arus + ruang + likuiditas) lalu **diukur ke depan** lewat tabel `sinyal`.
Kalau nanti ada feed harga rapat (Helius/Geyser), ulangi `uji_v2.py` dengan data itu.

## Feed harga rapat (tick 2 detik)

Tiga lapis, semuanya tanpa API berbayar:

1. **Jupiter v3** (`lite-api.jup.ag/price/v3?ids=…`, maks 50 mint/panggilan) — jalur UTAMA,
   batch bergilir tiap **1,8 detik**. mcap = `usdPrice × _SUPLAI[mint]`.
   `_SUPLAI` diisi `mcap/harga` setiap kali Dexscreener memberi angka terpercaya.
2. **Dexscreener** — tetap jalan, tapi sekarang untuk likuiditas/arus/m5-h1 dan menyegarkan `_SUPLAI`.
   Pernah jadi jalur utama: sering 429 karena scanner memakai IP yang sama → "live" diam 20-30 dtk.
3. **Tick memori** `_TICK[mint]` (600 titik ≈ 20 menit) + tabel `tick(mint,t,mcap)` di `riwayat.db`,
   ditulis thread terpisah tiap 15 dtk, retensi 3 jam.

### Jebakan yang sudah kena (jangan diulang)
- **Jangan menulis DB dari jalur harga**: `sqlite3` menunggu lock beberapa detik → harga ikut tertahan.
  Tulis tick di thread sendiri, `timeout=2`.
- **Jangan gabung snapshot lama dengan tick tanpa saringan skala**: pool lain / supply berubah → grafik
  melonjak 20.000× dan ATR palsu. Saring snapshot ke `0,33–3×` nilai tick pertama.
- **Tolak tick yang melonjak >3× (atau <1/3) dalam satu langkah** — itu data silang, bukan gerakan harga.
- **Winsorize ATR**: satu bar dengan lonjakan >60% dibatasi sumbangannya (`tr = min(tr, pc*0.6)`).
  Sebelum ini ATR sempat 70-20316%.
- Candle memakai lebar **15 dtk** bila tick ≥ 40 titik (lebih halus), selain itu 30 dtk.

### Hasil terukur (3 Nov)
| | sebelum | sesudah |
|---|---|---|
| umur harga (penanda live) | 23,7 dtk | 0,0–0,2 dtk |
| grafik garis lurus | banyak | 0-1 dari 11-22 koin (sisanya memang tidak bergerak) |
| titik per grafik | 0-2 | rata-rata 27 (14-39) |
| ATR | palsu (sd 70%+) | 0-29% |

Koin yang grafiknya tetap datar diberi keterangan **"grafik datar — harga belum bergerak dalam 10 menit
terakhir (bukan data hilang)"** — jangan mengarang grafik.

## Tembak mengikuti kualitas v2

`/tembakadm` memakai **kualitas** (`skor_v2`, 0-100), bukan lagi "skor" lama 0-14:

- kunci setelan: `pil_kualitas` + `pil_kualitas_min` (bawaan **62** = ambang boleh beli di v2;
  75 = ambang BELI SEKARANG).
- migrasi otomatis: berkas lama berisi `pil_skor_min` ≤ 20 dianggap skala lama → jadi 62;
  `0` tetap `0` (syarat mati).
- saringan cepat `pindai._lolos_cepat` dan syarat lengkap `aturan.putuskan_pindai`
  sama-sama membaca `skor_v2` dengan cadangan `skor`.
- nilai yang disimpan ke posisi juga `skor_v2`, supaya riwayat sebanding dengan panel.

### Daftar pemenang (klik kotak winrate)

`GET /api/winrate?hasil=menang|kalah|kedaluwarsa` → `{ok, hasil, ringkas, daftar[]}`.
Tiap baris: `nama, simbol, mint (CA), jam, mcap_masuk, mcap_tutup, pct, kualitas, audit_lulus,
audit_cek, sinyal`.

Tabel `sinyal` punya kolom `nama, audit_lulus, audit_cek, mcap_awal` (ALTER TABLE otomatis di
`_siapkan_sinyal`). **Catat identitas SAAT sinyal dibuat** — kalau tidak, koin hilang dari tabel
scanner dan nama tidak bisa dipulihkan lagi (audit bahkan tidak bisa ditebak: tampilkan
"audit tak tercatat" daripada mengarang).

## Berkas

- `/root/belijual/v2.py` — mesin keputusan (fungsi murni, mudah diuji)
- `/root/belijual/uji_mesin_v2.py` — 12 skenario sintetis (harus 12/12 sesuai harapan)
- `/root/belijual/uji_v2.py` — backtest historis (keterbatasan lihat di atas)
- `/root/belijual/server.py` — `_catat_sinyal`, `_nilai_sinyal`, `_winrate`
