---
name: team-composition-analysis
description: 'Use when planning startup hiring, comp and equity.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [startup, hiring, compensation, equity, option-pool, org-design]
triggers:
  - menentukan peran dan urutan hire pertama startup
  - menghitung biaya tim penuh (fully loaded) dan run rate
  - merancang option pool dan alokasi equity per tahap
dependencies:
  - data tahap pendanaan, runway, dan gaji pasar (sumber eksternal/benchmark)
  - model keuangan atau spreadsheet untuk proyeksi
  - kebijakan ekuitas dan vesting perusahaan
metadata:
  hermes:
    category: software-development
    tags: [startup, hiring, compensation, equity, option-pool, org-design]
---

# Team composition analysis — komposisi tim, biaya, dan equity startup

Analisis komposisi tim menjawab tiga hal sekaligus: **peran apa** yang dibutuhkan
sekarang, **berapa biaya penuh**-nya, dan **berapa equity** yang harus
dialokasikan tanpa menghabiskan pool. Tahap menentukan jawabannya: pre-seed
(founder + kontraktor), seed (8–10 orang), Series A (lead fungsi + spesialis).

## When to use

- Menyusun rencana hire 6–12 bulan untuk startup pre-seed/seed/Series A.
- Menghitung fully loaded cost dan run rate tim untuk model keuangan.
- Menentukan ukuran option pool dan alokasi equity per peran/level.
- Mendesain org chart awal (span of control, siapa melapor ke siapa).
- Menilai apakah urutan hire sekarang sesuai prioritas bisnis.

**Bukan untuk:** benchmark gaji perusahaan besar (gunakan data kompensasi
enterprise); menetapkan harga jual produk; perhitungan pajak/legal per
yurisdiksi (libatkan akuntan); membuat labor budgeting untuk proyek non-startup.

## Langkah kerja

1. Tetapkan tahap dan runway. Pre-seed/seed: founder-led, struktur datar;
   seed rata-rata 8–10 orang. Series A: lead fungsi + 2–3 spesialis.

2. Pilih peran yang benar-benar menutup celah. Data Initialized untuk 10 hire
   pertama: 3–4 full-stack engineer, 1–2 sales (sering masih founder-led),
   1 designer, kadang 1 product/growth/people/finance. Hindari memberi titel
   senior/eksekutif terlalu dini.

3. Susun urutan hire berdasarkan critical path (mis. engineer dulu bila produk
   belum ada; sales/GTM setelah ada sinyal permintaan). Founder seed menghabiskan
   ~25–40% waktu untuk hiring — jadwalkan, jangan sisipkan.

4. Hitung biaya penuh per hire:

```
Total Comp = Base Salary × 1,30 (benefits & taxes) + Equity Value
```

   Faktor 1,30 adalah aturan perencanaan kasar (rentang wajar 1,25–1,40
   tergantung negara/benefit), bukan angka universal. Untuk budget kas pakai
   `gaji × faktor`; `Equity Value` hanya nilai akuntansi, bukan kas keluar.

5. Rancang pool. Benchmark pasar AS (Carta, Q3 2025–Q2 2026): median pool
   ~12,9% fully diluted saat seed, 15,1% di Series A, 16,0% di Series B, 17,5%
   di Series C. Seperempat seed ≤10% dan seperempat ≥18%. Pool naik 1–2 poin
   per putaran. Di Inggris term sheet umumnya 10–15%; Index Ventures (data 2018)
   menemukan seed Eropa/AS ~10%.

6. Pahami **option pool shuffle**: pool yang dibuat di dalam pre-money
   dihitung sebelum harga per saham ditetapkan, sehingga biayanya ditanggung
   pemegang saham lama. Contoh: pre-money $10M, investor $5M → post-money
   $15M; pool 15% = $2,25M, dan founder ter-dilusi oleh pembentukan pool
   sebelum uang baru masuk. Tanyakan apakah angka pool di term sheet adalah
   *unallocated reserve* atau termasuk opsi yang sudah granted.

7. Proyeksikan dengan konsistensi: fully diluted sebelum dan sesudah putaran,
   pool yang tersedia, grant per hire (%), dan vesting (umumnya 4 tahun dengan
   cliff 1 tahun). Cek apakah pool cukup untuk 12 bulan hire ke depan.

8. Org chart: mulai datar (founder → kontraktor → hire pertama). Tambahkan
   lead saat ada ≥4–6 orang di satu fungsi; catat span of control.

9. Verifikasi: jumlahkan biaya kas (gaji × faktor) vs runway; jumlahkan equity
   grant + sisa pool ≤ pool total; minta review akuntan/legal untuk angka yang
   akan masuk term sheet.

## Contoh

Tim seed 9 orang: 2 founder + 3 engineer + 1 designer + 1 sales + 1 growth +
1 ops/finance. Fully loaded: total gaji $900k × 1,30 = $1,17M/tahun; dengan
runway 18 bulan untuk 12 bulan hiring, uji apakah $1,17M + hire baru masuk
di dalam kas.

Pre-money $10M + investasi $5M, pool 15% post-money $15M → $2,25M; founder
yang sebelum putaran memiliki 60% sekarang harus menghitung pool sebagai
pengurang sebelum saham baru diterbitkan.

## Edge case

- Kontraktor: biaya per jam/bulan tanpa benefit, tetapi kapasitas dan
  kontinuitas berbeda; jangan masukkan sebagai FTE penuh.
- Equity untuk advisor/board perlu vesting dan dihitung dari pool yang sama.
- Hire internasional: faktor biaya, pajak, dan benefit berbeda — 1,30 bisa
  salah jauh; pakai data employer-of-record lokal.
- Pool di UK/term sheet Eropa bisa berbeda (10–15%) dan perlakuan pre/post-money
  bervariasi; baca definisi term sheet.
- Angka benchmark adalah median, bukan target; sebarannya lebar (seed 10–18%).
- Refresher grant untuk karyawan lama mengurangi pool yang tersedia untuk hire
  baru; sertakan dalam proyeksi.
- Jika pool kurang, opsi: menambah pool di putaran berikut (dilusi), atau
  menyesuaikan grant; jangan menjanjikan angka di luar pool.

## Guardrail

- Jangan memperlakukan benchmark sebagai angka final penawaran; sesuaikan
  dengan pasar, peran, dan tahap.
- Jangan mengklaim faktor 1,30 berlaku universal; dokumentasikan asumsi.
- Jangan mencampur angka pre-money dan post-money dalam satu perhitungan.
- Jangan menjanjikan equity tanpa persetujuan board dan tanpa vesting tertulis.
- Jangan merekomendasikan PHK/pemotongan tanpa data runway yang jelas.

## Kriteria selesai

- Daftar peran, urutan hire, dan alasan tiap hire tertulis.
- Biaya kas (gaji × faktor) dan equity (grant + sisa pool) terhitung dan
  konsisten dengan runway.
- Ukuran pool dan asal benchmark disebut; perlakuan pre/post-money jelas.
- Org chart dan rentang kendali tergambar; asumsi dan ketidakpastian dicatat.

## Sumber

- https://blog.initialized.com/2024/08/your-first-10-hires-building-a-strong-foundation-for-your-startup — komposisi 10 hire pertama, tahap seed 8–10 orang
- https://equidam.com/option-pool-size — median pool Carta 12,9% seed / 15,1% Series A, pool shuffle
- `references/asli.md` — panduan komposisi tim & kalkulator equity upstream
