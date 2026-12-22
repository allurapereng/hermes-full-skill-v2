---
name: research-design-helper
description: "Use when framing a research question into a design brief."
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [research, research-design, socratic, design-brief, research-hub]
triggers: ["frame this research question", "design my study before I start coding", "sharpen my hypothesis", "build a design brief", "walk me through the design"]
dependencies: [research-hub]
metadata:
  hermes:
    category: research
---

# Research Design Helper (Stage 3a)

Stage 3a (sharp problem framing) dan front-of-Stage-4 (model design) helper. Panduan
Socratic 5 segmen yang mengubah pertanyaan riset menjadi `.research/design_brief.md`.
Berjalan tanpa Zotero/Obsidian/NotebookLM. Skill ini **tidak mengarang** pertanyaan
riset atau desain model: ia meninggalkan `_TODO_` alih-alih menebak, dan nilainya ada
pada paksaan menyatakan apa yang biasanya dibiarkan implisit sebelum berminggu-minggu
menulis kode.

## When to use

- "Frame this research question" / "Sharpen my hypothesis".
- "Design my study before I start coding" / "Build a design brief".
- "Walk me through the design" / "Help me think through what model to build".
- Ada `.research/topic_dossier.gaps.yml` (handoff Stage 2) yang perlu ditindaklanjuti.
- `.research/design_brief.md` sudah ada dan perlu refresh (bukan run pertama).

**Bukan untuk:** menulis kode model (kerja user, opsional `codex-delegate`); manifest
konteks proyek (`research-context-compressor`); perbandingan literatur
(`literature-triage-matrix`); penulisan manuskrip (`academic-writing-skills`);
penilaian kelayakan topik (`gap-to-topic`).

## Langkah kerja

1. **Baca input berurutan:** `.research/project_manifest.yml` → `.research/topic_dossier.gaps.yml`
   → `.research/design_brief.md` (refresh) → `.research/literature_matrix.md`. Jangan
   memindai kode/data/PDF; ini skill percakapan.
2. **§0 Deteksi handoff Stage 2.** Filter `gaps[]` ke `verdict` `go`/`conditional-go`.
   Satu kandidat eligible ≠ dipilih: tanya dulu bila tidak ada pilihan user yang jelas.
   `no-go` adalah penilaian, bukan penolakan user. Jika user memilih, pra-isi segmen 1
   (RQ) dari `gaps[].statement` verbatim dan segmen 5 (risiko) dari `open_questions[]`
   + `feasibility`; catat provenance `source: topic_dossier.gaps.yml#<id>` dan
   `gap_verdict`. Segmen 2–4 JANGAN pra-isi. Alur lengkap: `references/workflow.md`.
3. **Jalankan segmen 1–5 berurutan**, satu per satu, rekam jawaban user verbatim:

   | # | Segmen | Keluaran |
   |---|---|---|
   | 1 | Sharpening pertanyaan | RQ yang bisa dijawab + batas klaim/waktu + versi terkecil + nonklaim |
   | 2 | Mekanisme yang diharapkan | mekanisme/argumen + anotasi ketidakpastian |
   | 3 | Cek identifiabilitas | bukti pembeda + penjelasan alternatif + rencana material hilang |
   | 4 | Rencana validasi | kriteria penilaian + komparator info-setara + gain minimum + kontrol |
   | 5 | Register risiko | 3–5 risiko, masing-masing early-warning + mitigasi |

   Prompt lengkap: `references/socratic-segments.md`.
4. **Tulis `.research/design_brief.md`** dari `references/design_brief_template.md`;
   frontmatter wajib: `project`, `last_updated`, `stage: design`, `status`.
   Jawaban yang belum ada ditulis `_TODO: <alasan>_`, bukan dikarang. Jika file sudah
   ada: **update, jangan replace**; pertahankan bagian yang diedit manusia. Jika
   provenance berbeda, tanya sebelum refresh.
5. **Mode `.docx` (opsional, plugin v0.3.14+).** Setelah markdown ada:
   ```bash
   npm install -g docx    # sekali saja
   node scripts/brief_to_docx.js design_brief --no-toc
   ```
   `--no-toc` dianjurkan; varian `design_brief.zh-TW` memilih Microsoft JhengHei
   otomatis. Hasil Word hanya alat berbagi, bukan keluaran kontrak Stage 3a.
6. **Laporkan** sections selesai, titik terkuat/terlemah, dan langkah berikutnya.

## Contoh

```text
[research-design-helper]
  Wrote: .research/design_brief.md
  Sections completed: 4 / 5 (Risk register _TODO_ — circle back)
  Strongest spot: Identifiability check — negative control clear.
  Weakest spot: Validation plan — baseline not specified.
  Suggested next: refine baseline, then re-run to lock the brief.
```

```yaml
# frontmatter .research/design_brief.md
project: single-cell-perturbation
last_updated: 2026-12-21
stage: design
status: draft
```

## Edge case

- **User tidak bisa menjawab satu segmen** → `_TODO_` + lanjut; jangan menebak.
- **`gaps[]` kosong** → jelaskan belum ada kandidat layak, beri jalur revisi; jangan
  mulai design brief.
- **User memilih opsi `no-go`** → hormati pilihan, tampilkan assessment penghambat.
- **Segmen 2–4 terisi tanpa dialog** → catat di `placeholder_segments:` frontmatter
  agar downstream tidak menganggapnya hasil dialog nyata.
- **Riset non-empiris/teoretis** → sesuaikan pertanyaan; `not-applicable: <alasan>`
  lebih baik daripada mengarang hipotesis.
- **Brief sudah ada dan diedit manusia** → merge, jangan replace; tanya bila provenance
  (`source:`) berubah.
- **`docx` tidak terpasang** → lewati langkah 5; `.md` tetap keluaran sah.

## Guardrail

- JANGAN mengarang pertanyaan riset, mekanisme, sitasi, ambang, atau hasil.
- JANGAN menulis ke `.paper/` (itu `paper-memory-builder`) atau mengubah
  `.research/project_manifest.yml` (itu `research-context-compressor`).
- JANGAN mengusulkan arsitektur model; skill berhenti di spesifikasi desain.
- JANGAN menimpa provenance (`source:`) tanpa bertanya.

## Kriteria selesai

- `.research/design_brief.md` ada dengan 5 heading segmen dan frontmatter lengkap.
- Setiap segmen berisi jawaban user verbatim atau `_TODO_` beralasan.
- Laporan akhir menyebut segmen terkuat/terlemah dan langkah berikut.

## Detail references

- `references/socratic-segments.md` — prompt lengkap 5 segmen.
- `references/design_brief_template.md` — template Markdown keluaran.
- `references/workflow.md` — alur §0 dan aturan pra-isi.
- `references/output-research-design-brief-md.md` — kontrak berkas keluaran.

## Sumber

- https://github.com/WenyuChiou/research-hub/blob/master/skills/research-design-helper/SKILL.md
  — sumber kanonik (5 segmen, aturan provenance, §0 handoff).
- https://github.com/WenyuChiou/ai-research-skills/blob/main/docs/pipeline.md —
  posisi Stage 3a dalam pipeline.
- https://github.com/WenyuChiou/research-hub/blob/master/docs/cli-reference.md
- https://manuelgarcia.info/guides/research/guide/study-distinguish-competing-explanations
  — dasar segmen identifiabilitas (penjelasan alternatif).
