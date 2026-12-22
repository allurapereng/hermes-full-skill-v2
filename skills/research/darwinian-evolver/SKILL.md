---
name: darwinian-evolver
description: "Use when evolving prompts or code with fitness scoring."
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [research, optimization, prompt-optimization, evolutionary-search, code-evolution]
triggers: ["evolve this prompt", "optimize this regex or SQL", "evolutionary search over code", "darwinian evolver"]
dependencies: [git, uv, openrouter]
metadata:
  hermes:
    category: research
---

# Darwinian Evolver

Pembungkus tipis untuk [imbue-ai/darwinian_evolver](https://github.com/imbue-ai/darwinian_evolver):
loop pencarian evolusioner berbasis LLM yang mengoptimalkan **prompt, regex, query SQL,
atau potongan kode kecil** terhadap fungsi fitness.

Tiga komponen yang harus disediakan: **organism** (solusi awal), **evaluator** (fungsi
yang memberi skor numerik + kasus gagal), **mutator** (prompt/agen LLM yang
memperbaiki organism dari kasus gagal).

**Lisensi:** upstream **AGPL-3.0**. Skill ini hanya memanggilnya lewat CLI/`uv run`/
`subprocess` (mere aggregation). JANGAN impor kelas upstream ke dalam Hermes.

## When to use

- "Evolve this prompt" / "Optimize this regex or SQL" terhadap test case atau data.
- Mempunyai evaluator objektif (skor numerik) dan ingin mutasi otomatis berulang.
- "Darwinian evolver" disebut, atau butuh loop mutasi-evaluasi tanpa menulis framework.

**Bukan untuk:** optimasi tanpa fungsi fitness yang bisa diukur; tuning hyperparameter
model ML (pakai `mlops/*`); pekerjaan yang butuh modifikasi kode Hermes sendiri;
pencarian heuristik sekali jalan (lebih murah tulis skrip sendiri).

## Langkah kerja

1. **Pasang sekali** (di scratch, bukan dalam repo):
   ```bash
   mkdir -p ~/.hermes/cache/darwinian-evolver && cd ~/.hermes/cache/darwinian-evolver
   [ -d darwinian_evolver ] || git clone --depth 1 https://github.com/imbue-ai/darwinian_evolver.git
   cd darwinian_evolver && uv sync
   ```
   Verifikasi: `uv run darwinian_evolver --help | head -5`.
2. **Smoke test parrot** (butuh `ANTHROPIC_API_KEY`):
   ```bash
   uv run darwinian_evolver parrot --num_iterations 2 --num_parents_per_iteration 2 \
     --mutator_concurrency 2 --evaluator_concurrency 2 --output_dir /tmp/parrot_demo
   ```
   Keluaran: `snapshots/iteration_N.pkl` dan JSONL log per iterasi. Buka
   `darwinian_evolver/lineage_visualizer.html` dan muat JSONL untuk melihat pohon evolusi.
3. **Tulis `Problem`**: organism awal + evaluator (skor + daftar kegagalan spesifik)
   + mutator. Template: `templates/custom_problem_template.py`; panduan:
   `references/defining-a-custom-problem.md`.
4. **Jalankan driver OpenRouter** (`scripts/parrot_openrouter.py`) bila tidak mau
   memakai Anthropic; CLI upstream sendiri meng-hardcode Anthropic.
5. **Tuning** hyperparameter sesuai tabel; mulai kecil (2 iterasi, concurrency 2) lalu
   naikkan setelah evaluator terbukti stabil.

## Contoh

| flag | default | kapan diubah |
|---|---|---|
| `--num_iterations` | 5 | 10–20 setelah evaluator dipercaya |
| `--num_parents_per_iteration` | 4 | 2 untuk eksplorasi murah |
| `--mutator_concurrency` | 10 | 2–4 bila kena rate limit |
| `--evaluator_concurrency` | 10 | sama; evaluator juga memanggil LLM |
| `--batch_size` | 1 | 3–5 bila mutator menangani banyak kegagalan |
| `--verify_mutations` | off | nyalakan bila mutator boros (hemat >10×) |
| `--midpoint_score` | `p75` | biarkan kecuali skor mengelompok |
| `--sharpness` | 10 | biarkan |

## Edge case

- **Evaluator berisik** → framework tetap maju selama ada sebagian mutasi lebih baik
  (bahkan 20%); pastikan skor deterministik bila bisa.
- **Kunci API hanya OpenRouter** → pakai `scripts/parrot_openrouter.py`, jangan CLI
  default yang butuh Anthropic.
- **Rate limit 429** → turunkan `--mutator_concurrency`/`--evaluator_concurrency`.
- **Budget terbatas** → `--verify_mutations` + batch kecil; evaluasi LLM adalah biaya
  utama.
- **Organism berupa kode yang dieksekusi** → sandbox dulu; evaluator menjalankan kode
  yang dihasilkan LLM.
- **Skor jenuh/plateau** → naikkan `--batch_size` atau ubah `--midpoint_score`; jangan
  menambah iterasi buta.

## Guardrail

- JANGAN impor paket upstream ke proses Hermes; panggil lewat subprocess/CLI saja.
- JANGAN menjalankan mutasi pada repo produksi tanpa salinan/scratch dan tanpa batas
  waktu.
- JANGAN klaim perbaikan dari skor satu running; bandingkan baseline vs hasil pada
  evaluator yang sama.
- JANGAN membakar kunci API di argumen/berkas log.

## Kriteria selesai

- `uv run darwinian_evolver --help` exit 0 dan lineage visualizer ada.
- Satu run parrot/driver selesai dengan JSONL log nyata dan skor baseline tercatat.
- Organism + evaluator + mutator terdokumentasi; hasil dibandingkan dengan baseline.

## Sumber

- https://github.com/imbue-ai/darwinian_evolver
- https://raw.githubusercontent.com/imbue-ai/darwinian_evolver/main/README.md
- https://imbue.com/blog/2026-02-27-darwinian-evolver
- https://arxiv.org/abs/2505.22954 (Darwin Gödel Machines)

## Rujukan

- `references/defining-a-custom-problem.md`
- `references/pitfalls.md`
- `references/when-to-use.md`
- `references/quick-start-openrouter-driver-no-anthropic-k.md`
