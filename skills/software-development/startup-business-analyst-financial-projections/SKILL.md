---
name: startup-business-analyst-financial-projections
description: "Use when building investor-ready revenue projections."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Startup business analyst financial projections

Menyusun proyeksi keuangan untuk fundraising deck dan due diligence: per lini
bisnis, per kohort, dengan struktur biaya, headcount, kas bulanan, dan tiga skenario.

## When to Use

- Use for fundraising decks: slide proyeksi 3 tahun, tabel MRR/ARR, atau ringkasan
  penggunaan dana.
- Use when an investor asks for a cohort-based revenue model, cost breakdown,
  atau key metrics (CAC, LTV, burn, runway) per line of business.
- Use when existing numbers must be turned into a defensible, investor-ready table
  with assumptions named.
- Bukan untuk: membangun model kerja 3-5 tahun yang lengkap dengan skenario dan
  integrasi pendanaan (pakai `startup-financial-modeling`); bukan untuk laporan
  keuangan aktual/audit; bukan untuk valuation DCF (`dcf-model`) atau LBO.

## Alur kerja

1. **Klarifikasi input** — revenue model (SaaS, marketplace, transaksi), struktur
   harga/tier, segmen pelanggan, MRR/ARR saat ini, jumlah pelanggan, ukuran tim,
   kas, akuisisi bulanan, retensi/churn.
2. **Pecah per lini bisnis** — satu blok per produk/segmen; jangan campur
   asumsi yang berbeda.
3. **Proyeksi kohort**:
   - New customers acquired (per bulan)
   - Existing customers retained (apply churn)
   - Revenue per cohort (customers × ARPU)
   - Expansion revenue (upsells)
4. **Struktur biaya** — COGS, S&M, R&D, G&A; headcount per role.
5. **Cash flow bulanan** — beginning cash + collected (per payment terms) − opex −
   capex = ending cash.
6. **Metrik** — CAC, LTV, burn rate, runway, gross margin, growth %.
7. **Tiga skenario** — conservative/base/optimistic dengan asumsi yang eksplisit.
8. **Sajikan** — tabel ringkas untuk slide + lampiran asumsi; setiap angka punya
   driver yang bisa ditelusuri.

## Perintah nyata

```bash
# proyeksi MRR kohort + expansion per bulan (6 bulan)
python3 - <<'PY'
new, churn, arpu, expansion = 50, 0.03, 99, 0.02
total = 0
for m in range(1, 7):
    total = total * (1 - churn) + new * arpu
    total *= (1 + expansion)
    print(f"Month {m}: MRR={total:,.0f} ARR={total*12:,.0f}")
PY

# runway hanya bila net burn positif
python3 -c 'print(2_500_000 / 180_000)'

# baris tabel deck
printf "| Month | New Customers | Total Customers | MRR | ARR | Growth %% |\n"
```

Tabel inti:

```
| Month | New Customers | Total Customers | MRR | ARR | Growth % |
|-------|---------------|-----------------|-----|-----|----------|
```

```text
MRR (Month N) = sum across all cohorts:
  (Cohort Size x Retention Rate x ARPU) + Expansion

Beginning Cash Balance
+ Cash Collected (revenue, consider payment terms)
- Operating Expenses
- CapEx
= Ending Cash Balance

Net cash burn = Cash paid out - operating cash collected (positive when consuming cash)
Runway approximation = Cash Balance / positive monthly net cash burn
If burn is zero/negative, simple runway is not meaningful; model monthly cash dates and funding separately.
```

## Jebakan

- **Satu skenario saja** — investor membaca itu sebagai tidak tahu risiko; sajikan 3.
- **Mencampur lini bisnis** dalam satu ARPU/churn membuat angka tidak bisa diaudit.
- **Retensi dipakai sebagai pengurang linear**; churn harus majemuk per bulan.
- **Collections = revenue**; abaikan payment terms membuat kas terlihat lebih baik.
- **Runway dari net burn negatif** — tidak bermakna; model kas bulanan.
- **Asumsi tanpa sumber** — tulis benchmark atau data historis di lampiran.
- **Proyeksi tanpa biaya headcount** — hiring plan dan tanggal mulai harus masuk.
- **Angka yang tidak konsisten antar slide** — cek total MRR = jumlah kohort.

## Verifikasi

- Total MRR bulan N sama dengan jumlah semua kohort − churn + expansion.
- Kas akhir bulan = kas awal + collected − opex − capex; cek tiap bulan.
- Tabel deck cocok dengan model kerja (bandingkan 3 angka acak).
- Uji churn 100%: MRR bulan berikutnya harus nol; uji burn 0: runway ditandai N/A.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md

## Sumber

- https://www.ycombinator.com/library/8I-managing-startup-finances — kesalahan umum keuangan startup.
- https://www.ycombinator.com/library/3h-series-a-diligence-checklist — dokumen finansial yang diminta saat diligence.
- https://sequoiacap.com/article/writing-a-business-plan — cara menyajikan rencana dan angka ke investor.
