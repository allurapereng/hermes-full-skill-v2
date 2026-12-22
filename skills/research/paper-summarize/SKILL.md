---
name: paper-summarize
description: "Use when summarizing papers from full text or abstracts."
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [research, summarization, fulltext, abstract, zotero, obsidian, research-hub]
triggers: ["summarize this paper", "fill the TODO key findings", "read this paper and tell me why what how", "summarize cluster papers", "update Zotero notes for cluster"]
dependencies: [research-hub]
metadata:
  hermes:
    category: research
---

# paper-summarize

Meringkas satu makalah per permintaan. Dua rute, dipilih dari sumber yang diminta:
**full-text native** (default; host AI membaca langsung) dan **abstract-note CLI**
(batch untuk klaster yang baru di-`auto`). Pipeline `auto` hanya menelan metadata +
abstrak, sehingga Summary / Key Findings / Methodology / Relevance tetap `[TODO]`;
skill ini mengisi celah itu.

## When to use

- User bertanya "why / what / how / results / conclusions" tentang satu makalah, atau
  melampirkan PDF/teks makalah untuk diringkas.
- Klaster baru selesai `research-hub auto` dan catatan per-paper masih `[TODO]`.
- "Summarize the papers in cluster X" / "Fill the TODO Key Findings".
- Perlu ringkasan per-paper yang memisahkan klaim `supported`, `analyst_inference`,
  dan `unknown`.

**Bukan untuk:** ringkasan tingkat klaster (→ `research-hub notebooklm generate`);
Q&A/crystal klaster (`research-hub crystal emit/apply`); verifikasi brief vs sumber
(`notebooklm-brief-verifier`); parsing PDF mentah di luar rute native; menulis
manuskrip.

## Langkah kerja

1. **Pilih cakupan sumber lebih dulu.**
   - Full text/badan makalah (default) → rute native: host membaca sumber resmi yang
     tersedia, tanpa `--llm-cli`, tanpa mewajibkan Hub/Zotero/Obsidian.
   - Update catatan abstrak yang sudah ada (batch klaster) → rute CLI
     `research-hub summarize`.
   - Jangan menurunkan permintaan full text menjadi abstract-only tanpa menyebutkannya.
2. **Baca kontraknya:** `references/fulltext-summary.md` (dan
   `references/abstract-note-mode-existing-cli.md` untuk rute CLI).
3. **Rute berdasarkan jenis karya:**
   - **Empiris** → 7 bagian: `why`, `objective`, `methods`, `findings`, `conclusions`,
     `key_points`, `limitations`.
   - **Teoretis/konseptual/formal/historis** → 5 bagian: (1) Core Thesis &
     Propositions, (2) Definitions/Concepts/Premises, (3) Derivation/Argumentation/
     Mechanism, (4) Scope Conditions/Assumptions/Conclusions, (5) Counterexamples/
     Tensions/Legacy. Jangan mengarang ukuran sampel atau checklist eksperimen.
4. **Tandai status bukti** (`supported` / `analyst_inference` / `unknown`) dan sebutkan
   sumber, versi, serta cakupan bacaan aktual.
5. **Rute CLI (bila diminta):**
   ```bash
   research-hub summarize --cluster <slug>                 # pratinjau, tanpa tulis
   research-hub summarize --cluster <slug> --apply         # tulis Obsidian + Zotero
   research-hub summarize --cluster <slug> --llm-cli codex --apply
   research-hub summarize --cluster <slug> --apply --no-zotero
   ```
   Menulis tiga blok callout (`## Key Findings` 3–5 bullet, `## Methodology` 1 kalimat,
   `## Relevance` 1–2 kalimat) di `raw/<cluster>/<paper-slug>.md` dan child note
   Zotero; anchor `^findings`, `^methodology`, `^relevance` dipertahankan. Satu unit
   transaksional per paper: gagal tulis Zotero → perubahan markdown di-rollback.
6. **Simpan hanya ke tujuan yang dipilih dan diizinkan.** Hasil lokal/terbaca belum
   berarti sudah masuk Obsidian/Roam; laporkan penyimpanan sebagai pending bila tujuan
   tidak bisa menyimpan status bukti (`human_acceptance: pending`,
   `semantic_support: not_assessed`).

## Contoh

```bash
# pratinjau: bangun prompt, tampilkan keluaran LLM, tanpa menulis
research-hub summarize --cluster my-review
# terapkan ke Obsidian + Zotero
research-hub summarize --cluster my-review --apply
```

```text
[paper-summarize] 12 paper · cluster my-review
  Key Findings 3–5 bullet · Methodology 1 kalimat · Relevance 1–2 kalimat
  applied 11 · skipped 1 (abstract kosong -> [PDF needed])
```

## Edge case

- **Badan makalah tidak bisa diakses** → jaga klaim yang masih didukung, tandai hasil
  `partial`, jelaskan sumber yang hilang; jangan minta user mengisi JSON.
- **Abstrak kosong/terlalu tipis** → tandai `[PDF needed]`, jangan mengarang temuan.
- **JSON keluaran LLM rusak** → `ok=False`, tidak ada penulisan.
- **Tidak ada LLM CLI di PATH** → prompt disimpan di
  `<vault>/.research_hub/artifacts/<cluster>/summarize-prompt.md`; user menjalankan
  manual lalu `--apply`.
- **Satu paper gagal ditulis ke Zotero** → markdown paper itu di-rollback; paper lain
  tetap diterapkan.
- **Re-run pada klaster yang sudah terisi** → menimpa dengan keluaran LLM baru; pakai
  `--no-zotero`/`--no-obsidian` untuk pratinjau satu sisi.
- **Karya non-empiris** → jangan paksa struktur 7 bagian; gunakan 5 bagian.

## Guardrail

- JANGAN menurunkan permintaan full text menjadi abstract-only secara diam-diam.
- JANGAN mengarang temuan, sitasi, ukuran sampel, atau status penerimaan manusia.
- JANGAN menulis ke vault/Zotero tanpa `--apply` yang diminta eksplisit.
- JANGAN menimpa konten tulisan manusia di catatan vault.

## Kriteria selesai

- Ringkasan memakai struktur sesuai jenis karya dan menyebut cakupan bacaan.
- Setiap klaim berlabel `supported` / `analyst_inference` / `unknown`.
- Bila rute CLI dipakai: jumlah applied/skipped dilaporkan dan `[TODO]` hilang dari
  paper yang berhasil.

## Detail references

- `references/fulltext-summary.md` — kontrak ringkasan per-paper + study-type track.
- `references/abstract-note-mode-existing-cli.md` — rute CLI abstract-note.

## Sumber

- https://github.com/WenyuChiou/research-hub/blob/master/skills/paper-summarize/SKILL.md
  — dua rute (native full text + abstract-note CLI).
- https://github.com/WenyuChiou/research-hub/blob/master/skills/paper-summarize/references/fulltext-summary.md
  — kontrak 7 bagian empiris / 5 bagian non-empiris.
- https://github.com/WenyuChiou/research-hub/blob/master/docs/cli-reference.md —
  `summarize --cluster <slug> [--apply] [--llm-cli] [--no-zotero]`.
