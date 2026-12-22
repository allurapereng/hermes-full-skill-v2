---
name: uniprot-database
description: 'Use when searching UniProt proteins, FASTA, or ID mapping.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [uniprot, protein, fasta, idmapping, bioinformatics, rest-api]
triggers:
  - "cari protein, gene symbol, accession, atau organism di UniProt"
  - "ambil sequence FASTA atau annotation JSON dari rest.uniprot.org"
  - "map ID antar database (Ensembl, RefSeq, PDB, UniRef)"
  - "query Swiss-Prot reviewed vs TrEMBL, atau stream dataset besar"
dependencies:
  - curl atau httpx/requests
  - akses HTTPS ke rest.uniprot.org
metadata:
  hermes:
    category: software-development
---

# UniProt database

Query REST UniProtKB (`rest.uniprot.org`) untuk pencarian protein, sequence FASTA,
annotation, streaming dataset, dan ID mapping — tanpa API key.

## When to Use

- Butuh entri protein berdasarkan nama, gene symbol, accession, organism, panjang, atau GO term.
- Mengambil sequence (FASTA) atau tabel field tertentu (TSV) secara batch.
- Memetakan identifier antar database (UniProtKB ↔ Ensembl/RefSeq/PDB/UniRef/KEGG).
- Mengunduh hasil besar (>10 ribu baris) yang tidak nyaman lewat pagination biasa.

- Bukan untuk: analisis struktur 3D/AlphaFold (pakai API AlphaFold/PDB), alignment atau phylogenetic tree, atau scraping halaman HTML `uniprot.org` — selalu pakai endpoint REST.

## Endpoint inti

| Kebutuhan | Request |
|---|---|
| Cari | `GET https://rest.uniprot.org/uniprotkb/search?query={q}&format=tsv&fields=...&size=500` |
| Satu entri | `GET https://rest.uniprot.org/uniprotkb/{accession}.{format}` (mis. `.fasta`, `.json`) |
| Stream | `GET https://rest.uniprot.org/uniprotkb/stream?query={q}&format=tsv` (maks 10 juta entri) |
| ID mapping | `POST /idmapping/run` → `GET /idmapping/status/{jobId}` → `GET /idmapping/results/{jobId}` |
| Pasangan from/to sah | `GET https://rest.uniprot.org/configure/idmapping/fields` |

Format: `json`, `tsv`, `xlsx`, `xml`, `fasta`, `rdf`, `txt`. Query mendukung `AND/OR/NOT`,
kurung, range `length:[100 TO 500]`, dan field `accession:`, `gene:`, `organism_id:`,
`taxonomy_name:`, `reviewed:true`, `go:0005515`.

## Alur

1. Tulis query tersempit dulu (`gene:BRCA1 AND reviewed:true`), bukan satu kata kunci lebar.
2. Pilih format sesuai tujuan: TSV untuk tabel, FASTA untuk sequence, JSON untuk parsing program.
3. Batasi field dengan `fields=accession,id,protein_name,gene_names,organism_name,length` agar bandwidth kecil.
4. Baca `x-total-results` dan header `Link: <...>; rel="next"`; ikuti `cursor` sampai habis, atau pindah ke `stream` bila hasil sangat besar.
5. Untuk mapping: kirim `ids`, `from`, `to`; polling `status` sampai `FINISHED`/`ERROR`; ambil `results`; cek `resultsCount`/`failedIds`.
6. Simpan hasil ke cache lokal dengan nama query + tanggal release (`x-uniprot-release`) supaya bisa dibandingkan.

## Perintah nyata

```bash
# cari + kolom spesifik (size maks 500 per halaman)
curl -s "https://rest.uniprot.org/uniprotkb/search?query=gene:BRCA1+AND+reviewed:true&format=tsv&fields=accession,id,protein_name,gene_names,organism_name,length&size=500" \
  | head -5

# sequence satu entri
curl -s https://rest.uniprot.org/uniprotkb/P12345.fasta

# jumlah total + link halaman berikutnya
curl -s -D - -o /dev/null "https://rest.uniprot.org/uniprotkb/search?query=insulin+AND+organism_id:9606&format=tsv&size=500" \
  | grep -iE "x-total-results|^link"

# stream query besar
curl -s "https://rest.uniprot.org/uniprotkb/stream?query=taxonomy_id:9606+AND+reviewed:true&format=tsv&fields=accession,gene_names,length" \
  -o human_reviewed.tsv

# ID mapping: submit -> poll -> ambil hasil
job=$(curl -s -X POST https://rest.uniprot.org/idmapping/run \
  --form 'ids=P21802,P12345' --form 'from=UniProtKB_AC-ID' --form 'to=UniRef90' \
  | python3 -c 'import sys,json;print(json.load(sys.stdin)["jobId"])')
curl -s "https://rest.uniprot.org/idmapping/status/$job"
curl -s "https://rest.uniprot.org/idmapping/results/$job?format=tsv" | head

# daftar pasangan database yang sah
curl -s https://rest.uniprot.org/configure/idmapping/fields
```

## Jebakan

- **Swiss-Prot vs TrEMBL.** Tanpa `reviewed:true` hasil bercampur entri manual (Swiss-Prot) dan prediksi komputasi (TrEMBL); jangan sebut semuanya "curated".
- **`size` di atas 500 ditolak/terpotong.** Halaman berikutnya ada di header `Link` (`rel="next"`), bukan nomor halaman; jangan mengarang `page=2`.
- **Query field salah = HTTP 400.** Pakai persis nama yang terdokumentasi (`organism_id`, `taxonomy_id`, `gene`, `accession`); jangan menebak singkatan seperti `organism`.
- **Mapping job tidak instan.** Polling `status` bisa mengembalikan `RUNNING`; jangan langsung minta `results`.
- **Batas mapping.** 100.000 ID per submit, 500.000 ID hasil, 25.000 dengan filter; duplikat di `ids` sebaiknya dibuang dan dipecah per batch.
- **`uniprot_client.py` tidak dibundel.** Referensi di `references/asli.md` menunjuk `<support-root>/scripts/uniprot_client.py`; jangan asumsikan ada — pakai curl/httpx atau tulis helper sendiri.
- **Jangan saklar ke `.json` untuk tabel besar.** JSON jauh lebih berat; TSV/stream lebih hemat memori.

## Verifikasi

- `x-total-results` cocok dengan jumlah baris yang terkumpul setelah mengikuti semua `Link`.
- Kasus sah: `accession:P12345` mengembalikan 1 entri; kasus salah: query field palsu memberi HTTP 400.
- Mapping: `jobStatus` FINISHED dan `resultsCount` masuk akal; ID gagal tercatat di `failedIds`.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md

## Sumber

- https://www.uniprot.org/api-documentation — dokumentasi REST UniProtKB/UniRef/UniParc/ID mapping.
- https://www.uniprot.org/help/id_mapping_prog — alur `POST /idmapping/run`, `status`, `results`, dan batasnya.
- https://www.uniprot.org/help/query-fields — daftar nama field query yang sah.
- https://rest.uniprot.org/uniprotkb/P12345.fasta — contoh endpoint FASTA yang bisa dicek langsung.
