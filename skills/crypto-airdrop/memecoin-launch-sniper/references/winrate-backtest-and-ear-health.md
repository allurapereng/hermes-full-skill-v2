# Backtest winrate dari riwayat posisi + kesehatan telinga

Dipakai saat operator bilang "winrate gue turun / kenapa kalah terus, perbaiki".
Jangan menebak dan jangan menuduh gerbang tertentu tanpa data.

## 1. Ambil data masuk yang NYATA (bukan baris antrean)

Baris `[MCAP-LOLOS] ... — ANTREAN BELI` adalah satu-satunya catatan yang memuat
angka SEKALIGUS saat koin dipakai beli:

```
[MCAP-LOLOS] <SYM> NAIK +28.9% dari acuan $4,814 → $6,205 · liq $1,413 (13s) — ANTREAN BELI
```

Arti tiap field: `naik` = kenaikan dari acuan (harga awal), `$setelah panah` = mcap
SAAT BELI, `liq` = likuiditas saat beli, `(13s)` = umur jendela tunggu.

Baris `MCAP-BATAL`/`GUGUR`/notif layak-beli TIDAK memuat harga beli — jangan dipakai.
Jebakan: baris pertama yang ketemu di log sering baris antrean dengan `naik` yang
seragam (semua +8.0%) — itu ambang, bukan kenyataan.

## 2. Pasangkan dengan hasil tiap koin

Dari riwayat posisi tertutup ambil `entry_sol`, `realized_sol`, `peak_ratio`,
`closed_at`, lalu:

- `pnl% = (realized_sol/entry_sol - 1) * 100`
- `puncak% = (peak_ratio - 1) * 100`

**`peak_ratio` itu senjata utama: puncak 0.0% = posisi TIDAK PERNAH hijau sedetik pun
= bot beli pas di puncak lonjakan.** Di kasus nyata 21 koin: 8 koin puncak 0.0%,
RUGI SEMUA (−19% s/d −57%). Kelas ini yang paling gampang dibunuh pakai filter mcap.

## 3. Backtest kandidat filter (tabel before/after)

Uji beberapa ambang sekaligus dan laporkan `tembak / menang / winrate / total %`:

| aturan | tembak | menang | winrate | total PnL |
|---|---|---|---|---|
| mcap >= $6,200 (sekarang) | 21 | 7 | 33.3% | −188.1% |
| mcap >= $7,000 | 12 | 6 | 50.0% | +86.1% |
| + mcap <= $30,000 | 11 | 6 | 54.5% | +105.6% |
| + naik <= +40% | 8 | 5 | 62.5% | +173.4% |

Hitung juga **harapan per koin** = `winrate*rata_menang - (1-winrate)*rata_kalah`.
Dengan rata menang +50% dan rata kalah −27%: winrate 33% = −1.8%/koin (rugi tipis),
50% = +5%/koin, 62% = +19%/koin. Winrate 50% ke bawah masih bisa profit kalau
rata menang jauh lebih besar dari rata kalah — sampaikan ini, jangan cuma winrate.

## 4. Jangan janji >80% dari 21 sampel

Sampel kecil = overfit. Sampaikan batasnya secara eksplisit: "aturan ini naikin
winrate dari 33% ke 50-62% di 21 koin; jaminan >80% butuh data lebih banyak,"
lalu tawarkan tuning ulang setelah 50-100 koin terkumpul. Operator menghargai
angka jujur lebih dari janji.

## 5. SEBELUM menuduh "bug filter": cocokkan TIMESTAMP

Kasus nyata: ketemu 4 koin dibeli di mcap $5.3k-6.2k padahal lantai $6,200.
Ternyata keempatnya dibeli SEBELUM filter itu dipasang (patcher punya backup
bernama `...-pre-<nama-fitur>`). **Bandingkan jam-beli vs jam-patch sebelum
mengklaim bug** — salah klaim langsung mematikan kepercayaan operator.
Checklist menuduh bug gerbang: (a) jam beli > jam boot terakhir, (b) baca ulang
kode gerbang yang JALAN (bukan sisa file lama), (c) uji fungsi keputusan dengan
angka koin yang gagal itu.

## 6. Pagar atas (ceiling) sering kelupaan

Lantai mcap saja tidak cukup: koin lama/gemuk (`mcap $73,973 · liq $69,029`)
masuk karena lantai cuma batas bawah. Strategi scalp butuh **rentang**, bukan
cuma lantai. Pasang `max_mcap_usd` di 3 titik seperti gerbang lain:
`_putusan_mcap` (keputusan), pengecekan `cukup` di jalur rute awal, dan
revalidasi tepat sebelum beli. Uji batas: 6.999 tunggu / 7.000 beli /
30.000 beli / 30.001 tunggu.

## 7. Telinga: "diam" bukan berarti "mati" — PROBE dulu

Gejala: log cuma punya satu baris `[ear:x] connect ke ... — InvalidStatus: HTTP 413`
(DEFAULT endpoint) lalu tak ada apa-apa lagi; daftar scan berhenti menerima koin
dari sumber itu (cek jam entri terakhir per `sumber`).

- **HTTP 413 dari RPC publik Solana itu tolakan sesaat, bukan mati.** Probe ulang
  22 detik langsung dapat ~35 log `CreateV2`. Jangan simpulkan "endpoint mati".
- Probe beberapa endpoint sekaligus (subscribe `logsSubscribe` ke program
  launchpad, hitung pesan `CreateV2` dalam ~22s) sebelum memilih daftar fallback.
  Hasil nyata: `api.mainnet-beta` 35 koin, `solana-rpc.publicnode.com` 4 koin
  (HIDUP — bukan diam seperti catatan lama), extrnode/ankr/rpcpool/drpc GAGAL.
- **Backoff panjang = supply koin kering.** Cap backoff 30s membuat satu tolakan
  413 diikuti 85 menit tanpa koin dari sumber itu. Cap ≤8 detik: 413 itu sesaat,
  dan telinga punya daftar endpoint untuk dirotasi.
- **Ukur dampaknya ke hasil:** pisahkan koin yang dibeli saat satu telinga sedang
  mati vs hidup. Di kasus nyata, rentetan kalah dimulai tepat setelah telinga
  utama berhenti menerima (jam entri terakhir per sumber vs jam posisi kalah).
