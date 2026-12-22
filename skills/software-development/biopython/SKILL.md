---
name: biopython
description: 'Use when Biopython handles sequences, Entrez, or PDB I/O.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [biopython, bioinformatics, fasta, entrez, pdb]
triggers:
  - "baca/tulis FASTA, GenBank, FASTQ, atau PDB dengan Python"
  - "ambil data NCBI lewat Entrez atau parsing hasil BLAST"
dependencies:
  - python3 >= 3.9
  - biopython (pip/uv)
  - koneksi internet untuk Entrez/BLAST
metadata:
  hermes:
    category: software-development
---

# Biopython — Sequence, Entrez, BLAST, Struktur

## When to Use

- Membaca, menulis, atau mengonversi format biologi (FASTA, GenBank, FASTQ, PDB, mmCIF).
- Mengambil record NCBI (GenBank, PubMed, Protein, Gene) lewat `Bio.Entrez`.
- Menjalankan/men-parse BLAST, alignment, pohon filogenetik, atau analisis struktur 3D.
- Menghitung statistik sekuens (GC content, berat molekul, Tm) atau mencari motif.

- Bukan untuk: analisis statistik tabel umum (pakai `python`/pandas biasa), visualisasi interaktif (`p5js`), atau riset literatur tanpa data sekuens (`deep-research`).

## Langkah kerja

1. Pasang: `uv pip install biopython` (atau `python3 -m pip install biopython`).
2. Tentukan modul: `Bio.SeqIO` (I/O), `Bio.Entrez` (NCBI), `Bio.Align` (alignment), `Bio.BLAST`, `Bio.PDB`, `Bio.Phylo`, `Bio.motifs`.
3. Untuk Entrez: set `Entrez.email` (wajib) dan `Entrez.api_key` dari env; hormati batas 3 req/s tanpa key, 10 req/s dengan key (Biopython mengatur throttle otomatis).
4. Uji pada satu record kecil sebelum memproses file besar; catat jumlah record dan format.
5. Simpan hasil antara; jangan mengulang query NCBI untuk data yang sama.
6. Validasi keluaran: jumlah record, panjang sekuens, dan isi field kunci.

```bash
uv pip install biopython
python3 -c "import Bio; print(Bio.__version__)"
```

```python
import os
from Bio import Entrez, SeqIO

Entrez.email = "you@example.com"
Entrez.api_key = os.environ.get("NCBI_API_KEY")

with Entrez.efetch(db="nucleotide", id="NM_000546", rettype="gb", retmode="text") as h:
    record = SeqIO.read(h, "genbank")
print(record.id, len(record.seq), record.annotations.get("organism"))

for rec in SeqIO.parse("sequences.fasta", "fasta"):
    print(rec.id, len(rec.seq))
SeqIO.convert("input.gb", "genbank", "output.fasta", "fasta")
```

```python
from Bio.PDB import PDBParser
structure = PDBParser(QUIET=True).get_structure("1crn", "1crn.pdb")
for model in structure:
    for chain in model:
        print(chain.id, len(chain))
```

## Jebakan

- `Entrez.email` kosong → NCBI menolak; jangan pakai email palsu.
- Entrez mengembalikan handle berupa bytes; `SeqIO.parse`/`read` yang mengurai, bukan `open()`.
- File FASTQ/FASTA besar: `SeqIO.parse` generator aman, tetapi `list(...)` membengkak di RAM; gunakan `SimpleFastaParser` untuk sekuens tanpa kualitas.
- `Bio.pairwise2` sudah deprecated sejak Biopython 1.80 — pakai `Bio.Align.PairwiseAligner` / `PairwiseAlignment`.
- `PDBParser` longgar terhadap file rusak; cek `structure.header` dan jumlah atom sebelum dipakai.
- Jangan mengarang id/aksesi NCBI; ambil dari hasil query yang benar-benar dijalankan.

## Kriteria selesai

- [ ] `Bio.__version__` tercetak dan import berhasil.
- [ ] Jumlah record/panjang sekuens cocok dengan sumber.
- [ ] Query Entrez memakai email + API key dari env (tidak di-hardcode).
- [ ] Konversi format menghasilkan file yang bisa dibaca ulang.
- [ ] Tidak ada panggilan jaringan berulang untuk data yang sama.

## Rujukan

- references/asli.md
- references/sequence_io.md
- references/alignment.md
- references/blast.md
- references/databases.md
- references/structure.md
- references/phylogenetics.md
- references/advanced.md

## Sumber

- https://biopython.org/docs/latest/Tutorial
- https://biopython.org/docs/latest/Tutorial/chapter_entrez.html
- https://biopython.org/docs/latest/api/Bio.Entrez.html
- https://biopython.org/docs/latest/Tutorial/chapter_phylo.html
