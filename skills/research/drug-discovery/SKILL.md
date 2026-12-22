---
name: drug-discovery
description: "Use when screening molecules for drug-likeness and ADMET."
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [research, cheminformatics, chembl, pubchem, admet, drug-likeness]
triggers: ["screen this molecule for drug-likeness", "ChEMBL target bioactivity", "ADMET properties", "check Lipinski rule of five"]
dependencies: []
metadata:
  hermes:
    category: research
---

# Drug Discovery & Pharmaceutical Research

Riset farmasi dan kimia medisinal: pencarian ChEMBL/PubChem, filter drug-likeness,
ADMET, interaksi obat, dan adverse event. Semua API publik gratis tanpa autentikasi.

## When to use

- "Screen this molecule for drug-likeness" / "check Lipinski rule of five".
- "Find targets/bioactivity for this compound" (ChEMBL) atau properties (PubChem).
- "ADMET properties", "drug interactions", atau "adverse events" untuk obat.
- Butuh tabel properti mentah (MW, LogP, HBD, HBA, TPSA, RotBonds) sebelum penilaian.

**Bukan untuk:** diagnosis atau resep klinis (selalu rujuk tenaga medis); sintesis
senyawa; uji toksisitas in-vivo; sekadar mencari nama obat di web (`web_search`).

## Langkah kerja

1. **Ambil nilai mentah dulu** dari API: MW, LogP, HBD, HBA, TPSA, RotBonds,
   serta SMILES/InChI.
2. **Terapkan filter** yang relevan:
   - **Ro5 (Lipinski)**: MW ≤500, LogP ≤5, HBD ≤5, HBA ≤10 (caveat: aturan ini
     untuk penyerapan oral, punya pengecualian untuk transporter/substrat).
   - **Veber**: RotBonds ≤10, TPSA ≤140 Å².
   - **Ghose** dan filter target-spesifik bila perlu.
3. **Tandai liabilitas**: hot-spot metabolik, risiko hERG, TPSA tinggi untuk penetrasi
   CNS; untuk ADMET, telusuri Absorption → Distribution → Metabolism → Excretion →
   Toxicity secara sistematis (`references/ADMET_REFERENCE.md`).
4. **Usulkan optimasi** (bioisoster, prodrug, pemangkasan cincin) sebagai hipotesis.
5. **Sitasi sumber API** (ChEMBL, PubChem, OpenFDA, OpenTargets) di setiap jawaban.

## Contoh

| Tugas | API | Endpoint |
|---|---|---|
| Cari target | ChEMBL | `/api/data/target/search?q=` |
| Bioaktivitas | ChEMBL | `/api/data/activity?target_chembl_id=` |
| Properti molekul | PubChem | `/rest/pug/compound/name/{name}/property/` |
| Interaksi obat | OpenFDA | `/drug/label.json?search=drug_interactions:` |
| Adverse events | OpenFDA | `/drug/event.json?search=...&count=reaction` |
| Gene-disease | OpenTargets | GraphQL POST `/api/v4/graphql` |

```bash
curl -s "https://www.ebi.ac.uk/chembl/api/data/molecule?molecule_structures__isnull=False&limit=1"
```

## Edge case

- **ChEMBL rate limit** → `sleep 1` di antara batch; cache hasil ke disk.
- **Nama obat ambigu** → cari dengan SMILES/InChI atau ChEMBL ID, bukan nama dagang.
- **Data OpenFDA adalah laporan adverse event** → bukan bukti kausalitas.
- **Nilai properti kosong** → jangan diisi alasan; tandai tidak tersedia.
- **Properti di batas filter** → sebut sebagai flag, bukan vonis; Ro5 bersifat
  heuristik dengan pengecualian.
- **Garam/prodrug** → pastikan bentuk (free base vs salt) sebelum membandingkan MW.

## Guardrail

- JANGAN memberi rekomendasi dosis/klinis; sarankan konsultasi apoteker/dokter.
- JANGAN mengarang nilai properti atau bioaktivitas; ambil dari API dan sebutkan.
- JANGAN menyimpulkan keamanan obat dari satu sinyal (mis. satu laporan AE).
- JANGAN menjalankan sintesis atau uji fisik; ini analisis data saja.

## Kriteria selesai

- Nilai mentah + sumber API tercantum; filter yang dipakai disebut eksplisit.
- Liabilitas/optimasi ditandai sebagai hipotesis dengan alasan.
- Tidak ada klaim klinis tanpa rujukan tenaga medis.

## Sumber

- https://www.ebi.ac.uk/chembl/api/data/molecule (ChEMBL REST)
- https://pmc.ncbi.nlm.nih.gov/articles/PMC7128845/ (Lipinski, Filtering in Drug Discovery)
- https://doi.org/10.1021/jm020017n (Veber, oral bioavailability)
- https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest (PubChem PUG REST)
- https://open.fda.gov/apis/drug/ (OpenFDA)

## Rujukan

- `references/ADMET_REFERENCE.md`, `references/core-workflows.md`
- `scripts/chembl_target.py`, `scripts/ro5_screen.py`
