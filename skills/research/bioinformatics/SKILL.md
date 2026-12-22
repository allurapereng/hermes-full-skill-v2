---
name: bioinformatics
description: "Use when gateway ke 400+ skill bioinformatika."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [research, bioinformatics, genomics, gateway, clawbio, bioskills]
triggers: ["bioinformatics task", "variant calling GATK", "single-cell RNA-seq analysis", "pharmacogenomics VCF", "gateway 400+ genomics skills"]
dependencies: []
metadata:
  hermes:
    category: research
---

# Bioinformatics Skills Gateway

Gateway ke dua pustaka skill bioinformatika open-source. Daripada membundel ratusan
skill domain, indeks ini mengambil yang diperlukan sesuai permintaan. **Jumlah & status
kedua repo berubah**: per 2026-12-21 bioSkills memuat 562 `SKILL.md` di 76 direktori
dan **sudah diarsipkan** (read-only), sedangkan ClawBio memuat 112 skill di
`skills/catalog.json`.

## When to use

- "gateway 400+ genomics and computational biology skills" — permintaan bioinformatika, genomik, sekuensing.
- Tugas: variant calling (GATK/DeepVariant), gene expression (DESeq2/edgeR), single-cell
  (Seurat/Scanpy), protein structure, pharmacogenomics, metagenomics, phylogenetics.
- Perlu pipeline yang bisa dijalankan (`clawbio run ... --demo`) alih-alih resep kode.

**Bukan untuk:** menulis pipeline bioinformatika baru dari nol tanpa referensi;
analisis statistik umum di luar biologi (→ `research-analysis-verifier`); memilih
database biologis (→ `uniprot-database`, `biopython`, `scanpy`); penulisan makalah
(→ `academic-writing-skills`); data klinis pasien nyata tanpa izin/anonimisasi.

## Sumber (status 2026-12-21)

◆ **bioSkills** — 562 `SKILL.md` (code patterns, parameter guides, decision trees),
  **repo diarsipkan** (MIT, 1.249 bintang; tidak ada update/perbaikan lagi).
  Repo: https://github.com/GPTomics/bioSkills
  Format: `<kategori>/<skill>/SKILL.md`, Python/R/CLI. Evaluasi: Bio-Task Bench
  (`resources/bioskills_eval_20260328.pdf`). Karena arsip: **fork** bila butuh perubahan.

◆ **ClawBio** — 112 skill (catalog `skills/catalog.json`, `skill_count: 112`,
  114 `SKILL.md` di tree), Python 3.12+, MIT, CLI `clawbio`.
  Repo: https://github.com/ClawBio/ClawBio
  Format: `skills/<nama>/SKILL.md` + kode Python tervalidasi + demo + tes; tiap entri
  punya `cli_alias` (mis. `affprot`) dan `maturity_tier`.

## How to fetch and use a skill

1. Tentukan domain dan nama skill dari indeks (`references/skill-index-by-domain.md`)
   atau `skills/catalog.json` ClawBio.
2. ClawBio — jalur tercepat (tanpa clone):
   ```bash
   pip install clawbio                    # Python 3.12+
   clawbio run pharmgx --demo             # contoh; selesai < 2 detik
   python clawbio.py list                 # daftar skill
   from clawbio import run_skill; run_skill("pharmgx", demo=True)
   ```
3. bioSkills (arsip) atau kerja offline — shallow clone:
   ```bash
   git clone --depth 1 https://github.com/GPTomics/bioSkills.git /tmp/bioSkills
   cat /tmp/bioSkills/variant-calling/gatk-variant-calling/SKILL.md
   ```
4. Baca skill yang diambil sebagai **materi referensi ahli**, bukan skill Hermes:
   keduanya bukan format Hermes dan tidak punya frontmatter `name/description`.
5. Jalankan hanya setelah prasyarat tools/data dicek (`samtools --version`,
   `python -c "import scanpy"`); catat versi database referensi/genom yang dipakai.

## Environment Setup

```bash
# Python
pip install biopython pysam cyvcf2 pybedtools pyBigWig scikit-allel anndata scanpy mygene

# R/Bioconductor
Rscript -e 'BiocManager::install(c("DESeq2","edgeR","Seurat","clusterProfiler","methylKit"))'

# CLI tools (Ubuntu/Debian)
sudo apt install samtools bcftools ncbi-blast+ minimap2 bedtools

# CLI tools (macOS)
brew install samtools bcftools blast minimap2 bedtools

# Conda (rekomendasi untuk reproduktifitas)
conda install -c bioconda samtools bcftools blast minimap2 bedtools fastp kraken2
```

## Pitfalls

- **bioSkills diarsipkan** — jangan mengutipnya sebagai "terus diperbarui"; fork dulu
  kalau perlu perubahan. Skill yang di-fetch tidak akan menerima perbaikan bug.
- Skill yang di-fetch BUKAN format Hermes: bioSkills = cookbook pola kode; ClawBio =
  `SKILL.md` + skrip. Jangan panggil sebagai skill Hermes.
- ClawBio butuh Python 3.12+; `pip install clawbio` lebih baru daripada instruksi
  `pip install -r requirements.txt` di README lama.
- `clawbio run <skill>` tanpa `--demo` menuntut input nyata; cek `--help` dulu.
- Data genom besar: cek ruang disk sebelum men-download reference genome/SRA/index.
- Jangan commit data pasien; anonimkan sebelum memakai pipeline klinis.

## Guardrail

- Sebut repo + commit/versi skill yang dibaca; jangan mengklaim hasil tanpa menjalankan.
- Jangan mengarang parameter (mis. threshold kallisto/STAR) — ambil dari skill atau `--help`.
- Hasil klinis (pharmacogenomics) = bahan diskusi, bukan resep; rujuk guidelines resmi.

## Kriteria selesai

- Skill/ pipeline yang dirujuk ada (path/URL), versi dan perintahnya tercatat.
- Perintah yang dijalankan beserta exit code/keluaran nyata dilaporkan.
- Keterbatasan (data tidak ada, tool tidak terpasang, repo arsip) disebut.

## Sumber

- https://github.com/GPTomics/bioSkills — README: "This repo is archived", 562 SKILL.md, MIT
- https://github.com/ClawBio/ClawBio — README: `pip install clawbio`, `clawbio run pharmgx --demo`
- https://raw.githubusercontent.com/ClawBio/ClawBio/main/skills/catalog.json — `skill_count: 112`, `cli_alias`, `maturity_tier`
- https://github.com/ClawBio/ClawBio/blob/main/skills/catalog.json
- `references/skill-index-by-domain.md` — indeks lokal per domain
