---
name: startup-financial-modeling
description: "Use when building a 3-5 year startup financial model."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Startup financial modeling

Menyusun model keuangan startup 3-5 tahun yang bisa dioperasikan: revenue berbasis
kohort, biaya per kategori, headcount, metrik, skenario, dan integrasi pendanaan.

## When to Use

- Working on startup financial modeling tasks or workflows: model 3-5 tahun,
  proyeksi MRR/ARR, cash runway, atau rencana hiring.
- Needing guidance, best practices, or checklists for startup financial modeling.
- When a founder asks "berapa runway kami", "bagaimana model kohort retensi",
  atau "berapa fully loaded cost engineer".
- Bukan untuk: proyeksi investor-ready per lini bisnis yang ringkas untuk deck
  (pakai `startup-business-analyst-financial-projections`); bukan untuk pembukuan
  aktual/akuntansi (pakai skill finance/`3-statement-model`); bukan untuk valuasi
  DCF (pakai `dcf-model`).

## Alur kerja

1. **Define business model** — revenue driver dan pricing (per seat, usage, transaksi).
2. **Project revenue** — kohort bulanan: akuisisi baru, retensi per bulan,
   ARPU, expansion (upsell/cross-sell).
3. **Model costs** — COGS (hosting, payment fee, support variabel), S&M, R&D,
   G&A per bulan.
4. **Plan headcount** — hiring per role dan departemen; gaji × multiplier
   fully-loaded (engineer 1.35, sales 1.30 adalah contoh, sesuaikan negara).
5. **Compute metrics** — CAC, LTV, burn multiple, runway, gross margin.
6. **Create scenarios** — conservative, base, optimistic (ubah 2-3 driver, bukan semua).
7. **Validate assumptions** — bandingkan dengan benchmark; cek aritmetika dan
   apakah biaya tumbuh konsisten dengan headcount.
8. **Integrate fundraising** — putaran, kas masuk, milestone yang dibeli.

## Struktur sheet yang disarankan

| Sheet | Isi |
|---|---|
| Assumptions | pricing, churn, CAC, hiring, multiplier |
| Revenue | kohort × retensi × ARPU + expansion |
| Costs | COGS, S&M, R&D, G&A per bulan |
| Headcount | role, FTE, start month, fully-loaded |
| Cash | beginning + collected − opex − capex = ending |
| Dashboard | MRR, ARR, burn, runway, rule of 40 |

## Perintah nyata

```bash
# MRR kohort: cohort_size x retention^month x ARPU, plus expansion
python3 - <<'PY'
cohorts = [(100, 0.92, 40), (150, 0.90, 40)]   # size, monthly retention, ARPU
for size, ret, arpu in cohorts:
    mrr = size * (ret ** 6) * arpu
    print(f"size={size} M6 MRR={mrr:,.0f} ARR={mrr*12:,.0f}")
PY

# runway hanya bermakna bila net burn > 0
python3 -c 'cash=1_200_000; burn=100_000; print(cash/burn if burn>0 else "burn<=0: model kas per bulan")'

# fully-loaded cost
python3 -c 'print(150_000*1.35, 100_000*1.30)'
```

Formula inti:

```
MRR = sum over cohorts (Cohort Size x Retention Rate x ARPU) + Expansion
ARR = MRR x 12
Net Cash Burn = Cash Outflows - Operating Cash Inflows
Runway = Current Cash Balance / Net Cash Burn   # only when Net Cash Burn > 0
Fully-loaded = base salary x multiplier
Burn multiple = Net Burn / Net New ARR
```

## Jebakan

- **Single scenario is never accurate** — sajikan minimal 3 skenario.
- **Menghitung runway saat net burn ≤ 0** — hasil negatif/tak bermakna; model
  kas bulanan dan waktu pendanaan secara terpisah.
- **Retensi linear** padahal churn bulanan majemuk; pakai `ret^bulan`.
- **COGS hanya hosting** — lupa payment fee, support, biaya model/AI, refund.
- **Headcount tanpa tanggal mulai** — biaya muncul terlalu awal/akhir.
- **Double counting expansion** di ARPU dan baris expansion.
- **Menggabungkan collection dengan revenue** — pembayaran terlambat (payment terms)
  harus menggeser kas, bukan MRR.
- **Mengubah semua asumsi di skenario** sehingga tidak jelas apa yang diuji.

## Verifikasi

- Jumlahkan ulang MRR dari kohort = angka dashboard; ARR = MRR×12.
- Cash flow: beginning + collected − opex − capex = ending, tiap bulan.
- Runway dihitung hanya bila net burn > 0; bila tidak, tampilkan tanggal kas
  minimum dari model bulanan.
- Jalankan skrip dua kali; angka identik. Uji satu skenario dengan churn 100%:
  MRR harus nol di bulan berikutnya.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md

## Sumber

- https://sequoiacap.com/article/writing-a-business-plan — kerangka rencana bisnis dan proyeksi.
- https://www.thesaascfo.com/how-to-calculate-the-burn-multiple/ — definisi dan batas burn multiple.
- https://www.ycombinator.com/library/8I-managing-startup-finances — kesalahan umum keuangan startup (YC).
