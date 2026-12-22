---
name: investor-materials
description: 'Use when a deck, memo, or use-of-funds must agree.'
vendor: impor-ecc
version: 1.1.0
author: hermes
license: MIT
tags: [investor, pitch-deck, memo, fundraising, financial-model]
triggers:
  - "bikin atau revisi pitch deck / investor memo"
  - "susun use of funds, milestone, atau model keuangan untuk fundraising"
dependencies:
  - sumber kebenaran tunggal (JSON/Markdown) untuk semua angka
  - python3 (cek konsistensi angka), pandoc/pptx opsional
metadata:
  hermes:
    category: agent
---

# Investor Materials

Semua materi investor (deck, memo, one-pager, model, aplikasi akselerator) harus
setuju satu sama lain dan bisa dipertahankan di partner meeting.

## When to Use

- Membuat atau merevisi pitch deck, investor memo, one-pager, atau tabel use of funds.
- Menyusun model keuangan, milestone, atau menjawab pertanyaan akselerator/inkubator.
- Menyelaraskan beberapa dokumen fundraising ke satu sumber kebenaran.

- Bukan untuk: presentasi internal/non-fundraising (`frontend-slides` untuk deck web), laporan keuangan audit (`3-statement-model`), atau riset pasar tanpa angka perusahaan sendiri (`market-research`).

## Langkah kerja

1. **Inventaris fakta kanonik**: traction, pricing, raise size + instrumen, use of funds, tim, milestone. Simpan di satu file (`facts.json`).
2. **Identifikasi asumsi yang hilang** dan tandai eksplisit; jangan isi dengan angka karangan.
3. **Pilih aset**: deck (12–14 slide), memo/one-pager, model, atau jawaban aplikasi.
4. **Draft dengan logika eksplisit** — setiap angka bisa dilacak ke `facts.json`.
5. **Cross-check** semua angka dan role/title; hentikan bila ada konflik.
6. **Uji**: total use-of-funds = raise; lapisan revenue menjumlah benar; TAM/SAM/SOM punya asumsi.

```bash
python3 - <<'PY'
import json
f = json.load(open("facts.json"))
raise_usd = f["raise_usd"]
uses = f["use_of_funds"]
total = sum(uses.values())
assert total == raise_usd, f"use of funds {total} != raise {raise_usd}"
months = f["runway_months"]
monthly = f["monthly_burn_usd"]
print(f"raise ${raise_usd:,} · uses ${total:,} · burn ${monthly:,}/bln · runway {months} bln")
print("sisa setelah runway:", raise_usd - monthly * months)
PY
```

Urutan deck: company + wedge → problem → solution → product/demo → market → model → traction → team → competition → ask → use of funds/milestones → appendix. Deck web: pasangkan dengan `frontend-slides`.

## Jebakan

- Angka beda antar deck, memo, dan model → investor menganggap tidak teliti; perbaiki sumbernya dulu.
- Market sizing tanpa asumsi (TAM/SAM/SOM) adalah red flag.
- Peran/jabatan tim tidak konsisten; harga atau raise berubah tanpa versi.
- Pre-money vs post-money dan SAFE vs equity dicampur; tulis instrumennya.
- Klaim "traction" tanpa unit economics (CAC, LTV, retensi, churn).
- Bahasa hype ("revolusioner") tanpa bukti; lebih baik angka + batasan.

## Kriteria selesai

- [ ] `facts.json` adalah sumber tunggal dan semua dokumen cocok dengannya.
- [ ] Total use-of-funds = raise; revenue layers menjumlah.
- [ ] Asumsi terlihat, bukan terkubur; ada skenario bear/base/bull bila relevan.
- [ ] Role/title tim konsisten di semua aset.
- [ ] Tidak ada klaim yang tidak bisa diverifikasi.

## Sumber

- https://github.com/affaan-m/ECC/blob/main/skills/investor-materials/SKILL.md
- https://mebius.design/decks/guides/sequoia-pitch-deck-template
- https://awesome-skills.dev/skills/affaan-m-ecc-cursor-skills-investor-materials-d32a2b
