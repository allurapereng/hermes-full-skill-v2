---
name: research-paper-writing
description: 'Use when writing ML papers for NeurIPS/ICML/ICLR.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: research
---

## When to Use

Use this skill when:
- **Starting a new research paper** from an existing codebase or idea
- **Designing and running experiments** to support paper claims
- **Writing or revising** any section of a research paper
- **Preparing for submission** to a specific conference or workshop
- **Responding to reviews** with additional experiments or revisions
- **Converting** a paper between conference formats
- **Writing non-empirical papers** — theory, survey, benchmark, or position papers (see [Paper Types Beyond Empirical ML](#paper-types-beyond-empirical-ml))
- **Designing human evaluations** for NLP, HCI, or alignment research
- **Preparing post-acceptance deliverables** — posters, talks, code releases

- Bukan untuk: penulisan proposal grant, laporan internal non-publikasi, atau artikel berita; untuk makalah non-ML pakai template venue masing-masing dan `paper-review` untuk menilai naskah.

## Contribution (one sentence)
[The paper's main claim]

## Experiments Run

### Experiment 1: [Name]
- **Claim tested**: [Which paper claim this supports]
- **Setup**: [Model, dataset, config, number of runs]
- **Key result**: [One sentence with the number]
- **Result files**: results/exp1/final_info.json
- **Figures generated**: figures/exp1_comparison.pdf
- **Surprising findings**: [Anything unexpected]

### Experiment 2: [Name]
...

## Figures
| Filename | Description | Which section it belongs in |
|----------|-------------|---------------------------|
| figures/main_comparison.pdf | Bar chart comparing all methods on benchmark X | Results, Figure 2 |
| figures/ablation.pdf | Ablation removing components A, B, C | Results, Figure 3 |
...

## Failed Experiments (document for honesty)
- [What was tried, why it failed, what it tells us]

## Open Questions
- [Anything the results raised that the paper should address]
```

**Why this matters**: When drafting, the agent (or a delegated sub-agent) can load `experiment_log.md` alongside the LaTeX template and produce a first draft grounded in actual results. Without this bridge, the writing agent must parse raw JSON/CSV files and infer the story — a common source of hallucinated or misreported numbers.

**Git discipline**: Commit this log alongside the results it describes.

---

## Phase 5: Paper Drafting

The complete drafting procedure (section-by-section order, LaTeX scaffolding, figure/table
conventions, abstract and intro formulas, related-work positioning) lives in
`references/phase5-paper-drafting.md` — load it with `read_file` when you reach this phase.
Pair it with `references/writing-guide.md` for prose-level style rules.

## Setup
[Exact commands to set up environment]

## Reproduction
To reproduce Table 1: `bash scripts/reproduce_table1.sh`
To reproduce Figure 2: `python scripts/make_figure2.py`

## Citation
[BibTeX entry]
```

**Pre-release checklist:**
```
- [ ] Code runs from a clean clone (test on fresh machine or Docker)
- [ ] All dependencies pinned to specific versions
- [ ] No hardcoded absolute paths
- [ ] No API keys, credentials, or personal data in repo
- [ ] README covers setup, reproduction, and citation
- [ ] LICENSE file present (MIT or Apache 2.0 for max reuse)
- [ ] Results are reproducible within expected variance
- [ ] .gitignore excludes data files, checkpoints, logs
```

**Anonymous code for submission** (before acceptance):
```bash
# Use Anonymous GitHub for double-blind review
# https://anonymous.4open.science/
# Upload your repo → get an anonymous URL → put in paper
```

---

## Experiment: <name>
Status: Complete / Running / Failed

| Task | Method A | Method B | Method C |
|------|---------|---------|---------|
| Task 1 | 85.2 | 82.1 | **89.4** |

Key finding: <one sentence>
Next step: <what happens next>
```

### Decision Points Requiring Human Input

Use `clarify` for targeted questions when genuinely blocked:

| Decision | When to Ask |
|----------|-------------|
| Target venue | Before starting paper (affects page limits, framing) |
| Contribution framing | When multiple valid framings exist |
| Experiment priority | When TODO list has more experiments than time allows |
| Submission readiness | Before final submission |

**Do NOT ask about** (be proactive, make a choice, flag it):
- Word choice, section ordering
- Which specific results to highlight
- Citation completeness (draft with what you find, note gaps)

---

## Reviewer Evaluation Criteria

Understanding what reviewers look for helps focus effort:

| Criterion | What They Check |
|-----------|----------------|
| **Quality** | Technical soundness, well-supported claims, fair baselines |
| **Clarity** | Clear writing, reproducible by experts, consistent notation |
| **Significance** | Community impact, advances understanding |
| **Originality** | New insights (doesn't require new method) |

**Scoring (NeurIPS 6-point scale):**
- 6: Strong Accept — groundbreaking, flawless
- 5: Accept — technically solid, high impact
- 4: Borderline Accept — solid, limited evaluation
- 3: Borderline Reject — weaknesses outweigh
- 2: Reject — technical flaws
- 1: Strong Reject — known results or ethics issues

See [references/reviewer-guidelines.md](references/reviewer-guidelines.md) for detailed guidelines, common concerns, and rebuttal strategies.

---

## Indeks berkas pendukung

- `templates/README.md` — LaTeX Templates for ML/AI Conferences

## Alur kerja

1. Kunci venue, tenggat, dan batas halaman — baca author guide sebelum menulis satu kata.
2. Fase 0: siapkan repo eksperimen dan `experiment_log.md` (klaim, setup, angka, berkas hasil).
3. Literatur: ikuti `references/phase-1-literature-review.md`; simpan kutipan dengan id yang bisa ditelusuri.
4. Eksperimen: phase 2–4; setiap angka di naskah harus punya berkas sumber di `results/`.
5. Draft: `references/phase5-paper-drafting.md` + `references/writing-guide.md`; abstrak 4 kalimat: masalah, metode, hasil, dampak.
6. Self-review: phase-6; cocokkan klaim abstrak ↔ tabel ↔ gambar; cek error bar dan jumlah seed.
7. Submission: phase-7; format venue, anonimkan, cek halaman PDF, jalankan bibtex/cek referensi.
8. Pasca-terima: kamera-ready, poster, rilis kode (`references/phase-8-post-acceptance-deliverables.md`).

## Perintah nyata

```bash
# build naskah dan cek halaman
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
pdfinfo main.pdf | grep -E "Pages|Title"
pdflatex -interaction=nonstopmode main.tex | grep -Ei "undefined|overfull|warning" | sort -u
bibtex main 2>&1 | grep -iE "warning|error"

# cari placeholder dan angka yang belum disinkronkan
grep -rnE "TODO|XXX|\?\?|\[\?\]" sections/ abstract.tex

# kumpulkan semua angka hasil untuk dicocokkan dengan naskah
python3 - <<'PY'
import json, glob
for p in sorted(glob.glob("results/**/final_info.json", recursive=True)):
    d = json.load(open(p))
    print(p, {k: d[k] for k in list(d)[:6]})
PY
```

## Jebakan

- Batas halaman dihitung setelah memakai template venue; margin dan font salah = ditolak administrasi.
- `\cite` tanpa entri `.bib` tampil `[?]`; jalankan bibtex dua kali setelah mengubah sitasi.
- Anonimitas: hapus nama repo pribadi, acknowledgements, dan self-citation yang membuka identitas.
- Angka di abstrak harus sama dengan tabel; perubahan satu seed menuntut pembaruan semua tempat.
- Klaim "significant" tanpa uji statistik dan tanpa jumlah seed adalah celah review.
- Gambar harus terbaca hitam-putih dan tiap tabel/gambar disebut di teks.
- Eksperimen gagal tetap dicatat di `experiment_log.md`; menyembunyikannya membuat klaim rapuh.
- Jangan menyalin paragraf dari related work tanpa atribusi; parafrase + sitasi.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/detail-references.md` — Detail references

## Sumber

- https://neurips.cc/public/guides/PaperChecklist — checklist naskah dan kewajiban pelaporan.
- https://icml.cc/Conferences/2024/PaperGuidelines — pedoman halaman, format, dan anonimitas ICML.
- https://iclr.cc/Conferences/2026/AuthorGuide — aturan penulis dan tenggat ICLR.
- https://info.arxiv.org/help/api/basics.html — API arXiv untuk pencarian literatur.
