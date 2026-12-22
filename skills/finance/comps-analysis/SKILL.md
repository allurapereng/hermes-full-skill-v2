---
name: comps-analysis
description: "Use when building comparable-company workbooks."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [finance, valuation, comps, multiples, openpyxl, peer-set]
triggers: ["bangun analisis comps", "trading comparables peers", "EV/EBITDA multiple table", "justifikasi peer set", "screening comparable companies"]
dependencies: [excel-author]
metadata:
  hermes:
    category: finance
---

## Environment

Skill ini memakai **openpyxl headless** — hasilnya `.xlsx` di disk. Ikuti konvensi
`excel-author` (warna sel, named ranges, sensitivity). Recalc sebelum serah:
`python ../excel-author/scripts/recalc.py ./out/model.xlsx 60`.

# Comparable Company Analysis

## When to Use

- "Bangun analisis comps" / "trading comparables" untuk valuasi.
- Menyusun tabel multiple (EV/Revenue, EV/EBITDA, P/E) dengan statistik (median, kuartil,
  min/max) lalu menerapkan rentangnya ke perusahaan target.
- Screening peer set: memilih/justifikasi pembanding, menyingkirkan outlier dengan alasan.
- Menyiapkan exit multiple untuk `dcf-model` atau bagian comps untuk `pptx-author`.

**Bukan untuk:** proyeksi DCF eksplisit (→ `dcf-model`); precedent transactions
(lembar terpisah, label sendiri); LBO (→ `lbo-model`); model 3 laporan
(→ `3-statement-model`); deck (→ `pptx-author`); update pasar real-time.

## Core Philosophy

**"Build the right structure first, then let the data tell the story."** Mulai dari header
yang memaksa berpikir strategis, input data bersih, rumus transparan, statistik muncul
sendiri. Comps yang baik langsung terbaca oleh orang yang tidak membangunnya.

## Langkah kerja

1. **Definisikan peer set & kriteria sebelum angka**: sektor/GICS, ukuran (revenue,
   market cap), geografi, model bisnis. Tulis alasan tiap peer masuk/keluar.
2. **Kunci "as of"**: tanggal harga penutupan, tanggal laporan; mencampur kuartal dan
   tahunan = red flag.
3. **Baris minimum**: harga, saham diluted, market cap, net debt (utang berbunga − kas),
   EV, revenue, EBITDA, EBIT, EPS, growth, margin. Sel input biru + sumber.
4. **Multiple berbasis rumus**, bukan hardcode: `EV/Revenue`, `EV/EBITDA`, `P/E`.
   EBITDA ≤ 0 atau P/E ≤ 0 → tulis `NM`, bukan angka negatif yang merusak median.
5. **Statistik**: median, mean, 25th/75th percentile, min/max. Buang outlier hanya
   dengan alasan yang ditulis (sebut mana, kenapa).
6. **Terapkan ke target**: rentang low/median/high × metrik target → nilai ekuitas per
   saham, dibandingkan harga sekarang.
7. **Cross-check fundamental** (margin, growth, ROIC) untuk premium/diskon; sebut
   keterbatasan (one-off, stock-based comp, lease).
8. **Verifikasi**: recalc + checks; laporkan sumber & tanggal data.

## Section 9: Industry-specific additions (opsional)

Hanya bila kritis: Software/SaaS — ARR, NDR, Rule of 40. Financial services — ROE,
NIM, efficiency ratio. E-commerce — GMV, take rate, active buyers. Healthcare —
R&D/revenue, pipeline value, patent timeline. Manufacturing — asset turnover, inventory
turns, backlog.

## Section 10: Red flags & warning signs

**Data quality:** periode campur (kuartal vs tahunan); data hilang tanpa penjelasan;
selisih antar sumber >10%.

**Valuation:** perusahaan EBITDA negatif dinilai dengan multiple EBITDA (pakai multiple
revenue); P/E >100x tanpa cerita hypergrowth; margin tidak masuk akal untuk industrinya.

**Comparability:** akhir tahun fiskal berbeda (masalah timing); mencampur pure-play dan
konglomerat; model bisnis berbeda diberi label "comps".

**When in doubt, exclude the company.** Lebih baik 3 comps yang bersih daripada 6 yang
meragukan.

## Key principles

1. **Structure drives insight** — header yang benar memaksa berpikir benar.
2. **Less is more** — 5–10 metrik yang penting mengalahkan 20 yang tidak.
3. **Choose metrics for your question** — valuasi ≠ analisis efisiensi.
4. **Statistics show patterns** — median/kuartil lebih informatif daripada rata-rata.
5. **Transparency beats complexity** — rumus sederhana yang dipahami semua orang.
6. **Comparability is king** — lebih baik mengecualikan daripada memaksa.
7. **Document your choices** — jelaskan metrik dan alasannya di catatan.

## Edge case

- **EBITDA negatif / P/E negatif** → `NM`; sebutkan berapa peer yang NM; median dari
  sedikit peer tidak bermakna.
- **Mata uang berbeda** → satu mata uang, kurs + tanggal di sel input.
- **Akhir fiskal berbeda** → sejajarkan ke LTM atau sebutkan basisnya.
- **Net debt negatif (kas bersih)** → EV < market cap itu sah; jangan potong ke nol.
- **Diluted vs basic shares** → market cap pakai diluted; ungkapkan opsi/RSU.
- **LibreOffice tidak terpasang** (teruji 2026-12-21: `recalc.py` exit 1 "libreoffice not
  found on PATH") → hitung via `formulas`, atau serahkan dengan catatan; `openpyxl`
  `data_only=True` mengembalikan `None` untuk sel rumus yang belum dihitung.
- **Peer tanpa data** → kosongkan + catatan, jangan estimasi diam-diam.
- **Peer set < 4** → sebutkan bahwa statistik rentan; pertimbangkan revenue multiple.

## Guardrail

- **Jangan mengarang** angka pasar/multiple; tandai `[UNSOURCED]` dan laporkan.
- Jangan menghapus peer yang tidak mendukung kesimpulan tanpa alasan tertulis.
- Jangan menyajikan median tanpa `n` dan rentang.
- Jangan klaim "murah/mahal" tanpa median + rentang + fundamental.

## Kriteria selesai

- Tabel peer lengkap dengan sumber/tanggal; multiple berbasis rumus; `NM` eksplisit.
- Statistik + rentang valuasi diterapkan; kesimpulan menyebut `n` dan keterbatasan.
- Recalc dijalankan atau keterbatasan host disebut.

## Sumber

- https://pages.stern.nyu.edu/~adamodar/ — Damodaran Online, data & diskusi multiple
- https://openpyxl.readthedocs.io/en/stable/tutorial.html — openpyxl tidak menghitung rumus
- https://www.sec.gov/cgi-bin/browse-edgar — filing 10-K/10-Q untuk angka dasar
- https://github.com/anthropics/financial-services — asal skill (Apache-2.0)

## Rujukan lanjutan

- `references/section-11-formulas-reference-guide.md`
- `references/critical-formulas-over-hardcodes-step-by-ste.md`
- `references/section-4-notes-methodology-documentation.md`
- `references/section-6-advanced-features.md`
- `references/output-checklist.md`
- `references/data-sources-mcp-first-web-fallback.md`
- `references/critical-data-source-priority-read-first.md`
- `references/detail-references.md`
