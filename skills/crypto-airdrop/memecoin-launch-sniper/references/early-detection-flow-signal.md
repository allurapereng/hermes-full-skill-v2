# Deteksi dini: potret 10-20 detik vs ALIRAN 60-180 detik

Diuji dari data internal bot sendiri (142-145 koin Solana berjejak mcap 20 detikan,
`data/pumpdump-sejarah.json` + `data/lolos.json` + `data/gugur.json` + `data/scan.json`).
Alat: `tools/analisa_dini.py`, `tools/analisa_dini2.py`, `tools/analisa_aliran.py`.

## Angka dasar (WAJIB dipakai sebagai pembanding)
- Dari 142 koin: **2,8% tembus 2x**, 16% naik 1,2-2x, **81% MATI** (<1,2x).
- Median puncak 1,00x, median akhir 0,95x.
- Beli asal-asalan = **-26,3% per tembakan**.

## TEMUAN 1 — potret sesaat (detik 10-20) LEMAH
| fitur saat filter | n | tembus 2x | hasil/tembakan |
|---|---|---|---|
| lonjakan >= 2x harga awal | 5 | 40,0% | **+22,0%** |
| terangkat >= 8 SOL | 16 | 12,5% | -13,8% |
| progres kurva >= 10% | 15 | 13,3% | -12,7% |
| holder >= 12 | 14 | 14,3% | -11,4% |
| mcap awal $7k-30k | 12 | 16,7% | -8,3% |
| mcap $7k-30k + terangkat>=8 | 8 | 25,0% | +2,5% |
| follower X >= 50 | 5 | 0% | - |
| rasio beli:jual >= 2 | 47 | 0% | - |

**Koin mati bisa berprofil awal IDENTIK dengan pemenang** — contoh: `2QLeDf`
(lonjakan 1,71 · terangkat 9,2 · holder 22 · progres 10,9 · rasio 3,05) tamat **0,38x**,
sedangkan `F63rVL` dengan profil LEBIH LEMAH tembus **2,0x**. -> potret 10-20s saja
TIDAK memisahkan. Follower X tinggi & rasio beli/jual tinggi = anti-sinyal.

## TEMUAN 2 — ALIRAN 60-180 detik JELAS memisahkan
Median pergerakan mcap menurut hasil akhir:
| kelas hasil | 60 detik | 120 detik | 180 detik | akhir |
|---|---|---|---|---|
| TEMBUS >=2x (n=4) | **1,56x** | **1,87x** | **1,80x** | 0,96 |
| 1,2-2x (n=23) | 1,12x | 1,22x | 1,16x | 1,13 |
| MATI <1,2x (n=114) | **0,97x** | **0,94x** | **0,95x** | 0,94 |

Aturan hasil uji:
| aturan | n | tembus 2x | hasil/tembakan |
|---|---|---|---|
| naik >=1,5x di 180 detik | 7 | **42,9%** | **+25,7%** |
| naik >=1,3x di 60 detik | 9 | 33,3% | +13,3% |
| naik >=1,15x di 60 detik | 15 | 20,0% | -4,0% |
| **turun di 60 detik** | 85 | **1,2%** | **-28,5%** |
| **datar 0,95-1,15x di 60 detik** | 76 | **1,3%** | **-28,3%** |

-> Aliran naik menaikkan peluang **12-15x** di atas dasar (2,8% -> 33-43%).
-> Turun/datar di 60 detik = peluang tembus nyaris NOL; ini penyumbang rugi terbesar.

## Aturan praktis
1. **Jangan** putuskan beli dari potret 10-20 detik sendirian.
2. Syarat masuk: sudah naik **>=1,3x dalam 60 detik** ATAU **>=1,5x dalam 180 detik**,
   DAN masih di atas harga 60 detik terakhir saat tembak (momentum belum patah).
3. **Veto keras**: mcap turun / datar (<1,15x) di 60 detik pertama.
4. Jangan pakai follower X, jumlah holder, progres kurva, atau rasio beli:jual sebagai
   syarat utama (anti-sinyal / terlalu lemah di data kita).
5. Sinyal potret yang masih layak dipakai sebagai penambah bobot: lonjakan >=2x harga awal
   (n kecil, hati-hati) dan rentang mcap $7k-30k.

## Pengukuran yang BELUM ada (alasan prediksi masih terbatas)
- **Siapa** yang beli: dompet unik, laju tambah pembeli, dan kehadiran dompet yang dulu
  ikut membeli koin pemenang kita (smart-money cohort) — bisa dihitung dari riwayat sendiri.
- Laju isi kurva (SOL/detik) bukan total; laju tambah pembeli per 10 detik.
- Konsentrasi supply (top10 %, porsi dev) — data lapangan kita masih banyak null.
- Laju virality sosial (pertumbuhan follower/menit), bukan jumlah follower.

## Cara menambah data
Perekam laboratorium: tiap koin baru direkam pada detik 10/20/60/180/300 lalu dicap
otomatis "terbang/mati" setelah 30 menit -> setelah ~1000 koin, ambang bisa dihitung
ulang dengan presisi tinggi (sekarang n masih 4-9 koin per aturan).
