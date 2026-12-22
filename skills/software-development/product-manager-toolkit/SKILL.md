---
name: product-manager-toolkit
description: 'Use when scoring features with RICE or writing a PRD.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [product-management, rice, prd, roadmap, interviews]
triggers:
  - memprioritaskan fitur dengan skor RICE dan kapasitas tim
  - menulis atau meninjau PRD dari hasil discovery
  - menganalisis transkrip wawancara pelanggan menjadi tema
dependencies:
  - python3 >= 3.10
  - scripts/rice_prioritizer.py dan scripts/customer_interview_analyzer.py
  - references/prd_templates.md
metadata:
  hermes:
    category: software-development
    tags: [product-management, rice, prd, roadmap, interviews]
---

# product-manager-toolkit — RICE, PRD, dan sintesis wawancara

RICE = (Reach × Impact × Confidence) / Effort. Reach adalah pengguna terdampak
per kuartal; Impact memakai skala `massive/high/medium/low/minimal`; Confidence
`high/medium/low` (dihitung sebagai persentase); Effort dalam person-month
(`xl/l/m/s/xs`). Skrip `rice_prioritizer.py` memvalidasi label, menghitung skor,
dan memecah roadmap sesuai `--capacity`. PRD dimulai dari template di
`references/prd_templates.md`, diisi dari discovery, direview, lalu diverifikasi
di tool PM.

## When to use

- Ada daftar feature request dan perlu urutan berbasis skor yang bisa dibahas
  dengan stakeholder.
- Perlu menulis PRD untuk fitur yang sudah melewati discovery.
- Punya transkrip wawancara dan butuh ekstraksi pain point, request, dan tema.

**Bukan untuk:** menggantikan strategi produk atau keputusan bisnis; analisis
statistik kuantitatif (ini heuristik kualitatif); menulis spesifikasi teknis
rinci (pakai design doc/RFC). Jangan memberi skor RICE pada fitur tanpa data
reach yang bisa dipertanggungjawabkan.

## Langkah kerja

1. Kumpulkan input: feedback pelanggan, permintaan sales, utang teknis, dan
   inisiatif strategis. Deduplikasi sebelum memberi skor.
2. Buat/lihat contoh CSV, lalu isi kolom wajib
   `name,reach,impact,confidence,effort` (opsional `description`):

```bash
python3 scripts/rice_prioritizer.py sample
python3 scripts/rice_prioritizer.py features.csv --capacity 15
python3 scripts/rice_prioritizer.py features.csv --output json
```

3. Tinjau hasil: quick wins vs big bets, distribusi effort, kesesuaian dengan
   strategi. Ingat dependency mapping tidak dihitung skrip.
4. Tulis PRD: pilih template, isi masalah, pengguna, tujuan, non-goal, metrik,
   kebutuhan, risiko, dan rencana rilis. Review dengan stakeholder dan simpan
   versi di tool PM.
5. Analisis wawancara:

```bash
python3 scripts/customer_interview_analyzer.py interview_transcript.txt
python3 scripts/customer_interview_analyzer.py interview_transcript.txt json
```

   File dibatasi 5 MiB; keluaran mencakup pain point, feature request, jobs to
   be done, sentimen, tema, dan kutipan.
6. Sintesis lintas wawancara: kelompokkan tema, cari bukti kutipan, dan tandai
   bias sampel.

## Contoh

CSV:

```csv
name,reach,impact,confidence,effort
User Dashboard,5000,high,high,l
Push Notifications,10000,massive,medium,m
```

Jalankan dengan `--capacity 15` untuk melihat fitur yang masuk kuartal dan
yang tertunda.

## Edge case

- Kolom wajib hilang → `ValueError: Missing required CSV columns`.
- Label impact/confidence/effort tidak dikenal → skrip menolak (`ValueError`).
- `reach` non-numerik → konversi gagal; bersihkan CSV dulu.
- Capacity dihitung dalam person-month; jangan mencampur dengan jumlah orang.
- Sampel wawancara kecil tidak membuktikan prevalensi; laporkan sebagai sinyal.
- `sample` menulis `sample_features.csv` di direktori kerja saat ini.

## Guardrail

- Jangan memakai skor RICE sebagai satu-satunya dasar keputusan; itu alat
  diskusi.
- Jangan mengarang angka reach/confidence; tandai estimasi dan asumsinya.
- Jangan mengutip wawancara di luar konteks atau membocorkan identitas peserta.
- Jangan menulis PRD tanpa non-goal dan kriteria sukses.
- Konfirmasi ke stakeholder sebelum mengubah prioritas roadmap.

## Kriteria selesai

- CSV lengkap, skor RICE dan pemotongan kapasitas bisa direproduksi.
- Roadmap mencatat asumsi, dependency, dan item yang tertunda.
- PRD direview dan punya metrik/non-goal.
- Tema wawancara punya kutipan pendukung dan keterbatasan sampel.

## Sumber

- https://www.intercom.com/blog/rice-simple-prioritization-for-product-managers — rumus dan skala RICE
- https://www.atlassian.com/software/confluence/templates/product-requirements-document — struktur PRD
- https://stetos.co/blog/how-to-analyze-customer-interviews — sintesis transkrip
