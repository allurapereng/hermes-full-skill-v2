---
name: research-analysis-verifier
description: "Use when verifying data, splits, stats, and figures."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: research-hub
tags: [research, verification, data-integrity, statistics, reproducibility, research-hub]
triggers: ["verify my experiments", "check for split leakage", "audit data and stats before writing", "validate results and figures", "cek angka hasil eksperimen"]
dependencies: [research-hub]
metadata:
  hermes:
    category: research
---

# research-analysis-verifier

Stage 4–6 empirical gatekeeper. Runs `research-hub context check-analysis` first, then
applies targeted domain checks so split leakage, impossible bounds, broken artifacts,
or contradicting numbers are caught **before** drafting.

## When to use

- "Verify my experiments" / "cek angka hasil eksperimen sebelum menulis".
- "Check for split leakage" / "audit data and stats before writing".
- "Validate results and figures" — angka di `figures.yml` vs `results/*.json`.
- Sebelum `academic-writing-skills` menulis Results/Discussion, atau sebelum
  `paper-memory-builder` mengekstrak `claims.yml`.

**Bukan untuk:** mengekstrak `.paper/claims.yml` / `.paper/figures.yml`
(→ `paper-memory-builder`); menulis/merevisi prosa naskah
(→ `academic-writing-skills` / `paper-review`); memeriksa brief NotebookLM
(→ `notebooklm-brief-verifier`); menjalankan eksperimen atau melatih model;
audit kode untuk keamanan (→ `code-audit`).

| Task | Use This Skill | Not Here |
|---|---|---|
| Verify datasets, splits, stats, runs & figure numbers | `research-analysis-verifier` | — |
| Extract manuscript `.paper/claims.yml` / `.paper/figures.yml` | — | `paper-memory-builder` |
| Draft, revise, or polish manuscript sections | — | `academic-writing-skills` |
| Verify NotebookLM source brief against papers | — | `notebooklm-brief-verifier` |

## Langkah kerja

1. **Jalankan gerbang CLI deterministik (read-only secara default).**
   ```bash
   research-hub context check-analysis --project .
   # Titik masuk mandiri / laporan JSON ketat:
   research-hub-check-analysis --project . --strict --write-report .research/analysis_audit.json
   ```
   Flag yang benar-benar ada di `research-hub-check-analysis` (`analysis_verifier.v1`):
   `--project/--vault`, `--data <files...>`, `--results <files...>`, `--json`,
   `--write-report <path>`, `--strict` (WARN ikut menggagalkan). Exit code `0` = `ok`,
   `1` = ada FAIL (atau WARN dengan `--strict`), `2` = argumen/pemakaian salah.
2. **Terapkan domain sanity pack** dari `references/domain-packs.md` (`ML/AI`,
   `Econometrics/Causal`, `Biostatistics/Clinical`, `Psychometrics/Survey`) untuk
   pemeriksaan yang tidak terlihat di kode (mis. preprocessing di-fit di luar fold CV,
   clustered standard errors, alignment bobot survei).
3. **Keluarkan verdict satu layar**: 4 status gate (`DATA`, `STATS`, `RUNS`, `FIGURES`),
   berkas/metrik yang gagal persis, dan satu aksi berikutnya. Tulis laporan JSON hanya
   bila diminta atau lewat `--write-report`.

## What Each Gate Verifies

| Gate | Deterministic Checks | Typical `FAIL` |
|---|---|---|
| `DATA` | Manifest existence, 0-row tables, duplicate IDs, train/val/test ID overlap, `NaN`/`Inf` | Shared subject IDs across train & test |
| `STATS` | `p`/AUC/acc/`R²` bounds, `CI_low <= est <= CI_high`, `SD/SE >= 0`, `N` match | `ci_low > estimate` or reported `N > dataset rows` |
| `RUNS` | `.research/experiment_matrix.yml`, run receipts, `claims.yml` artifact paths, seeds | Missing/empty output or workspace path escape |
| `FIGURES` | `.paper/figures.yml` asset existence/size, duplicate IDs, `supports_claims`, `key_numbers` | `key_numbers` metric disagrees with `results/*.json` |

## Edge case

- **Proyek tanpa `data/` atau tanpa manifest** → laporkan `SKIP`, bukan `PASS`
  (gate DATA hanya PASS kalau ada yang diperiksa).
- **`--write-report` ke path di luar workspace** → ditolak (path escape); tulis di
  dalam `.research/`.
- **Dataset besar** → `--data`/`--results` eksplisit membatasi berkas yang diperiksa;
  sebutkan cakupan yang benar-benar dibaca.
- **Angka di abstrak dilaporkan lebih besar dari tabel** → tandai sebagai temuan
  `FIGURES`/`STATS`, jangan "dirapikan" dengan mengubah angka.
- **`--strict` mengubah WARN jadi gagal** → jangan pakai `--strict` untuk menutupi
  WARN; laporkan WARN terpisah.
- **Versi research-hub lama** → `schema_version` bisa beda; catat versi
  (`research-hub-pipeline` 1.15.0 = `analysis_verifier.v1`).

## Guardrail

- **Jangan mengarang** metrik, p-value, CI, ukuran sampel, atau artefak yang hilang.
- Pemeriksaan yang belum dijalankan atau berkas yang tidak ada = `SKIP`/`FAIL`,
  tidak pernah `passed`.
- Laporan default ringkas (`<= 20` baris ringkasan + path/kode gagal); JSON hanya
  dengan `--write-report`/`--json`.
- Jangan menulis ke `.paper/` dari skill ini (itu tugas `paper-memory-builder`).

## Kriteria selesai

- Keempat gate punya status eksplisit (`PASS`/`FAIL`/`SKIP`) dan exit code dilaporkan.
- Setiap FAIL menyebut berkas + kode temuan (mis. `RUNS.PATH_ESCAPE`).
- Cakupan yang belum diperiksa (domain pack, dataset yang tidak dibaca) disebut.

## Sumber

- https://github.com/WenyuChiou/research-hub — `src/research_hub/analysis_verifier.py` (`analysis_verifier.v1`, flag CLI)
- https://github.com/WenyuChiou/research-hub/blob/master/skills/research-analysis-verifier/SKILL.md — SKILL upstream
- https://github.com/WenyuChiou/ai-research-skills/blob/main/docs/verification.md — sinkron katalog 2026-12-20, research-hub 1.15.0
- referensi lokal: `references/domain-packs.md`, `references/analysis-audit.schema.json`
