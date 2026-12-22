---
name: market-research
description: "Use when sizing a market or judging competitors."
version: 2.0.0
author: hermes
license: MIT
vendor: impor-ecc
tags: [agent, market-research, tam, competitors, diligence]
triggers: ["TAM SAM SOM", "market sizing", "competitor comparison", "investor dossier", "market entry thesis", "pricing positioning"]
dependencies: ["akses web", "data laporan publik / universe perusahaan"]
metadata:
  hermes:
    category: agent
    related_skills: ["hx-deep-research", "hx-investor-materials"]
---

# market-research

> Badan ECC dipertahankan; ditambah metode triangulasi dan pemisahan dari deep-research.

## When to use

- Meneliti pasar, kategori, perusahaan, investor, atau tren teknologi untuk keputusan.
- Membangun estimasi TAM/SAM/SOM atau membandingkan kompetitor/produk bersebelahan.
- Menyiapkan dossier investor atau menguji tesis sebelum membangun/mendanai/masuk pasar.
- **Bukan untuk:** riset topik umum tanpa keputusan bisnis (pakai `hx-deep-research`); menyusun model keuangan (skill finance); riset akademik.

## Langkah kerja

1. Pilih mode: due diligence investor, analisis kompetitif, market sizing, atau riset teknologi/vendor.
2. Kumpulkan bukti per mode; utamakan angka publik/terbaru dan sumber primer (laporan, filing, harga).
3. Triangulasi: top-down (laporan/pasar) + bottom-up (asumsi akuisisi pelanggan); tulis setiap asumsi.
4. Cari bukti kontrarian dan downside case; tandai data basi.
5. Terjemahkan jadi implikasi dan rekomendasi keputusan, bukan ringkasan.
6. Tulis struktur: executive summary → key findings → implications → risks/caveats → recommendation → sources.
7. Gerbang mutu: semua angka bersumber atau dilabeli estimasi; rekomendasi mengikuti bukti.

## Market Research

Produce research that supports decisions, not research theater.

### When to Activate

- researching a market, category, company, investor, or technology trend
- building TAM/SAM/SOM estimates
- comparing competitors or adjacent products
- preparing investor dossiers before outreach
- pressure-testing a thesis before building, funding, or entering a market

### Research Standards

1. Every important claim needs a source.
2. Prefer recent data and call out stale data.
3. Include contrarian evidence and downside cases.
4. Translate findings into a decision, not just a summary.
5. Separate fact, inference, and recommendation clearly.

### Common Research Modes

#### Investor / Fund Diligence
Collect:
- fund size, stage, and typical check size
- relevant portfolio companies
- public thesis and recent activity
- reasons the fund is or is not a fit
- any obvious red flags or mismatches

#### Competitive Analysis
Collect:
- product reality, not marketing copy
- funding and investor history if public
- traction metrics if public
- distribution and pricing clues
- strengths, weaknesses, and positioning gaps

#### Market Sizing
Use:
- top-down estimates from reports or public datasets
- bottom-up sanity checks from realistic customer acquisition assumptions
- explicit assumptions for every leap in logic

#### Technology / Vendor Research
Collect:
- how it works
- trade-offs and adoption signals
- integration complexity
- lock-in, security, compliance, and operational risk

### Output Format

Default structure:
1. executive summary
2. key findings
3. implications
4. risks and caveats
5. recommendation
6. sources

### Quality Gate

Before delivering:
- all numbers are sourced or labeled as estimates
- old data is flagged
- the recommendation follows from the evidence
- risks and counterarguments are included
- the output makes a decision easier

## Contoh

```text
TAM (top-down)  : laporan industri 2025 = $4.2B, CAGR 11% (sumber: X)
SAM (bottom-up) : 18k target account x $3k ACV = $54M
SOM (12 bln)    : 4% SAM = $2.2M; asumsi: 6 sales, siklus 90 hari
Risiko          : harga pesaing turun 30% (berita Q2), lock-in rendah
Rekomendasi     : masuk lewat segmen Y; jangan head-on di segmen Z
```

## Edge case

| Gejala | Penanganan |
|---|---|
| Perusahaan privat tanpa data | Pakai sinyal tidak langsung (jumlah karyawan, harga, pelanggan, filing) dan tandai estimasi. |
| Definisi pasar berbeda antar sumber | Sepakati definisi & batas; jangan menjumlahkan TAM beda definisi. |
| Data basi | Sebut tahun; jangan sajikan angka lama sebagai kondisi sekarang. |
| Angka top-down dan bottom-up jauh | Tunjukkan selisih dan asumsinya; jangan pilih salah satu diam-diam. |
| Kompetitor tidak mau diwawancarai | Gunakan harga publik, dokumentasi, job posting, changelog. |

## Guardrail

- Jangan menyajikan proyeksi sebagai fakta.
- Sertakan risiko dan argumen kontrarian.
- Setiap angka: sumber atau label estimasi + asumsi.
- Output harus memudahkan keputusan, bukan teater riset.

## Kriteria selesai

- [ ] Struktur 6 bagian lengkap dengan sumber.
- [ ] Estimasi pasar punya metode dan asumsi eksplisit.
- [ ] Ada rekomendasi yang bisa dieksekusi dan risiko utama.

## Sumber

- https://raw.githubusercontent.com/affaan-m/ECC/main/.agents/skills/market-research/SKILL.md — SKILL.md ECC asal
- https://github.com/m2ai-mcp-servers/mcp-christensen — Kerangka Jobs-to-be-Done (Christensen)
- https://github.com/tripur3121/JTBD — Referensi JTBD untuk wawancara & segmentasi
