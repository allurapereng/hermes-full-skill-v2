---
name: data-storytelling
description: "Turn raw data into a narrative brief."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [data-storytelling, narrative, analytics, presentation, reporting]
triggers:
  - mengubah data mentah menjadi ringkasan naratif untuk eksekutif atau non-teknis
  - menyusun QBR, laporan data-driven, atau presentasi investor dengan alur cerita
  - memberi rekomendasi berbasis data dengan dampak yang bisa dihitung
dependencies:
  - Dataset atau hasil query yang sudah terverifikasi
  - Audiens & keputusan yang diinginkan diketahui (atau ditanyakan)
  - Python/pandas opsional untuk verifikasi angka
metadata:
  hermes:
    category: software-development
    tags: [data-storytelling, narrative, analytics]
    related_skills: [matplotlib, pptx-author]
---

# Data Storytelling — dari angka ke keputusan

Narasi data bukan "semua grafik". Pilih **satu pesan utama**, tiga bukti
terkuat, satu rekomendasi dengan dampak terhitung. Mulai dari hook, bukan
metodologi.

## When to use

- Mempresentasikan analitik ke eksekutif, membuat QBR, atau menulis laporan berbasis data.
- Menyusun cerita investor/pitch yang butuh argumen dari angka.
- Mengomunikasikan insight ke audiens non-teknis dan meminta keputusan/anggaran.
- Merapikan dashboard/laporan yang penuh angka tetapi tidak punya kesimpulan.

**Bukan untuk:** membuat grafik/plot teknis (pakai `matplotlib`); analisis statistik
inferensial (pakai skill analisis data); mengarang angka agar cerita menarik; menulis
memo hukum/keuangan formal yang butuh penafian khusus.

## Alur kerja

1. **Tentukan audiens & keputusan**: siapa membaca dan tindakan apa yang diinginkan (approve budget, ubah strategi, lanjut/no-go).
2. **Rumuskan pesan utama dalam satu kalimat** yang memuat angka + konsekuensi.
3. **Pilih kerangka**:
   - Sederhana: `Setup → Conflict → Resolution`.
   - Presentasi: `Hook → Context → Rising Action → Climax → Resolution → Call to Action`.
4. **Pilih 3 bukti maksimal** yang benar-benar mendukung pesan; buang sisanya walau menarik.
5. **Verifikasi angka & baseline** (bandingkan dengan industri/periode sebelumnya) dan sebutkan sumber/skope.
6. **Rancang visual per bukti** (satu grafik satu pesan; sumbu tidak menyesatkan; angka langsung dilabeli).
7. **Tulis rekomendasi** dengan dampak, biaya, dan asumsi yang bisa diuji.
8. **Tutup dengan CTA spesifik** (keputusan, angka anggaran, pemilik, tenggat).

## Contoh kerangka & naskah

```text
1. Hook: Grab attention with surprising insight
2. Context: Establish the baseline
3. Rising Action: Build through data points
4. Climax: The key insight
5. Resolution: Recommendations
6. Call to Action: Next steps
```

```markdown
# Customer Churn Analysis

## The Hook
"We're losing $2.4M annually to preventable churn."

## The Context
- Current churn rate: 8.5% (industry average: 5%)
- Average customer lifetime value: $4,800
- 500 customers churned last quarter

## The Problem
- 73% churned within first 90 days
- Common factor: < 3 support interactions
- Low feature adoption in first month

## The Insight
Customers who don't engage in the first 14 days are 4x more likely to churn.

## The Solution
1. Implement 14-day onboarding sequence
2. Proactive outreach at day 7
3. Feature adoption tracking

## Expected Impact
- Reduce early churn by 40%
- Save $960K annually
- Payback period: 3 months

## Call to Action
Approve $50K budget for onboarding automation.
```

## Perintah nyata

```bash
# Verifikasi aritmetika dampak: 500 churn/kuartal x $4,800 LTV
python3 -c "print('annual loss =', 500*4*4800)"
python3 -c "print('savings 40% =', round(0.40*500*4*4800))"

# Hitung rate & baseline dari CSV (contoh)
python3 - <<'PY'
import pandas as pd
df = pd.read_csv("churn.csv")
rate = df["churned"].mean()
print(f"churn rate: {rate:.1%}, n={len(df)}")
print(df.groupby("cohort")["churned"].mean().sort_values(ascending=False).head())
PY

# Cek angka yang disebut di narasi terhadap tabel
grep -nE "\\$[0-9]|[0-9]+%|[0-9]+x" brief.md
```

## Jebakan

- **Data dump**: menampilkan semua metrik; kurasi ke 3 bukti yang mendukung pesan.
- **Mengubur insight**: temuan utama harus di depan (judul/subjudul), bukan di slide 9.
- **Jargon**: cocokkan kosakata dengan audiens; definisikan istilah sekali bila perlu.
- **Metodologi lebih dulu**: mulai dari konteks lalu metode; lampirkan detail di appendix.
- **Sumbu menyesatkan**: sumbu Y tidak mulai dari nol untuk bar, atau dipotong untuk efek dramatis — sebutkan bila itu disengaja.
- **Cherry-picking**: memilih periode/target agar tren terlihat bagus; tunjukkan periode pembanding.
- **Korelasi = kausalitas**: "churn 4x lebih mungkin" bukan "menyebabkan"; hati-hati klaim.
- **Presisi palsu**: "40% reduction" dari data kecil tanpa interval kepercayaan; beri rentang/asumsi.
- **Metrik vanity**: jumlah klik vs pendapatan/retensi; hubungkan ke outcome bisnis.
- **Lupa biaya & waktu**: rekomendasi tanpa biaya/payback sulit disetujui.
- **CTA kabur**: "pertimbangkan untuk..." bukan keputusan; minta hal spesifik.

## Verifikasi

- Setiap angka di narasi ada di dataset/query; hitung ulang dampak dengan Python dan tampilkan output.
- Baseline dan periode pembanding disebutkan.
- Grafik punya judul yang menyatakan pesan, label sumbu, dan satuan.
- Ada satu pesan utama, maksimal tiga bukti, satu CTA yang bisa dieksekusi.
- Uji pembaca non-teknis: mereka bisa menyebut kesimpulan setelah membaca hook + judul.

## Sumber

- https://www.storytellingwithdata.com/
- https://www.storytellingwithdata.com/blog
- https://www.storytellingwithdata.com/books

## Referensi lokal

- `references/asli.md` — materi upstream (kerangka, contoh, daftar jebakan)
