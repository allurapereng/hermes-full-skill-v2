---
name: hugging-face-community-evals
description: 'Use when publishing HF model eval results.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [huggingface, evaluation, inspect-ai, lighteval, vllm, leaderboard]
triggers:
  - menjalankan evaluasi model dengan Inspect atau lighteval
  - menulis .eval_results YAML untuk halaman model HF
  - mengirim hasil eval sebagai community-provided PR
dependencies:
  - uv (disarankan) atau python >= 3.10
  - HF_TOKEN untuk model gated/private
  - GPU lokal (vLLM/Transformers) atau Inference Provider untuk mode remote
metadata:
  hermes:
    category: software-development
    tags: [huggingface, evaluation, inspect-ai, lighteval, vllm, leaderboard]
---

# Hugging Face community evals — menjalankan dan menerbitkan hasil evaluasi

Hasil evaluasi di Hub disimpan sebagai YAML di folder `.eval_results/` pada
repo model. Benchmark (dataset dengan tag Benchmark + `eval.yaml`) menampilkan
leaderboard; hasil dari PR komunitas ditandai **community-provided**, dan
`verifyToken` yang valid (dijalankan di HF Jobs dengan `inspect-ai`) memberi
badge **verified**.

## When to use

- Ingin mengevaluasi model open-source dengan `inspect-ai` atau `lighteval`
  dan menghasilkan skor yang bisa dilaporkan.
- Perlu menulis `.eval_results/*.yaml` atau mengirim PR hasil eval ke repo
  model.
- Memilih backend inferensi: Inference Providers remote, vLLM lokal, atau
  Transformers/accelerate lokal.
- Melanjutkan ke HF Jobs untuk eksekusi remote dengan skrip + argumen sama.

**Bukan untuk:** mengubah tabel README/model card secara manual; mengimpor
Artificial Analysis atau mengekstrak tabel dari model card (di luar cakupan
alur ini); membuat PR otomatis/automation community-evals; klaim skor tanpa
log; evaluasi proprietary API yang tidak mengizinkan publikasi hasil.

## Langkah kerja

1. Cek perkakas dan akses:

```bash
uv --version
printenv HF_TOKEN >/dev/null && echo "token ada"
nvidia-smi            # hanya untuk GPU lokal
```

2. Pilih framework dan backend:
   - `inspect-ai` untuk kontrol task eksplisit + alur Inspect-native.
   - `lighteval` untuk harness HF yang ringan.
   - Remote via Inference Providers: `scripts/inspect_eval_uv.py`.
   - GPU lokal vLLM: `scripts/inspect_vllm_uv.py` /
     `scripts/lighteval_vllm_uv.py`.
   Untuk remote compute, serahkan ke skill `hugging-face-jobs` dengan skrip
   dan argumen yang sama.

3. Smoke test dulu, baru skala:

```bash
uv run scripts/inspect_eval_uv.py --model meta-llama/Llama-3.2-1B --task mmlu --limit 20
uv run scripts/inspect_vllm_uv.py --model meta-llama/Llama-3.2-1B --task gsm8k --limit 20
```

   Periksa exit code 0, log task, dan jumlah sampel. Jika gagal, ganti backend
   (vLLM ↔ Transformers ↔ provider) sebelum menaikkan `--limit`.

4. Tulis hasil ke `.eval_results/<nama>.yaml` di repo model. Skema (dari docs
   Hub):

```yaml
- dataset:
    id: cais/hle          # wajib: dataset Hub yang ber-tag Benchmark
    task_id: default      # wajib: ID task dari eval.yaml dataset
    revision: <hash>      # opsional
    value: 20.90          # wajib: nilai metrik
    verifyToken: <token>  # opsional: bukti auditable (HF Jobs + inspect-ai)
    date: "2025-01-15"
    source:
      url: https://huggingface.co/spaces/user/logs   # wajib bila source diisi
      name: Eval traces
      user: user
    notes: "no-tools"     # detail setup, mis. tools/no-tools
```

   Hanya tiga field wajib yang diperlukan (`dataset.id`, `task_id`, `value`);
   field lain menambah badge dan konteks.

5. Verifikasi format: YAML valid, `task_id` benar-benar ada di `eval.yaml`
   dataset, dan nilai sesuai log (bukan dibulatkan dari ingatan). Jalankan
   ulang evaluasi pada subset kecil untuk memastikan angka stabil.

6. Terbitkan lewat PR: buka halaman model → tab Community → PR yang menambah
   `.eval_results/*.yaml`. Selama PR terbuka, hasil tampil sebagai
   "community-provided"; setelah merge, hasil muncul di halaman model dan
   leaderboard benchmark. Untuk badge verified, jalankan di HF Jobs dengan
   `inspect-ai` agar `verifyToken` valid.

7. Catat konfigurasi lengkap (model revision, dataset revision, limit, tools,
   backend) di `notes` atau log agar bisa direproduksi.

## Contoh

Model `meta-llama/Llama-3.2-1B` pada `mmlu` dengan `--limit 20` untuk smoke;
setelah lulus, naikkan limit dan kirim skrip yang sama ke HF Jobs untuk
evaluasi penuh, lalu salin YAML hasil ke repo model dan buka PR.

## Edge case

- Dataset yang belum bertanda Benchmark tidak bisa dipakai sebagai `dataset.id`;
  cari/daftarkan benchmark dulu.
- `verifyToken` hanya valid bila evaluasi berjalan di HF Jobs dengan
  `inspect-ai`; hasil lokal tetap bisa dikirim tanpa token (badge berbeda).
- Hasil PR yang belum di-merge tetap tampil sebagai community-provided; jangan
  mengklaim sudah terverifikasi.
- Model gated butuh `HF_TOKEN`; tanpa itu Inference Provider mengembalikan 401.
- `--limit` kecil hanya untuk smoke, bukan angka final; jangan publikasikan
  skor dari smoke test sebagai hasil penuh.
- task_id salah (mis. `mmlu` vs `mmlu_default`) membuat YAML ditolak/ tidak
  cocok dengan `eval.yaml`.
- Tanpa GPU, `inspect_vllm_uv.py`/`lighteval_vllm_uv.py` gagal — pakai provider.
- Model card/README tidak perlu diedit; leaderboard membaca `.eval_results`.

## Guardrail

- Jangan mengarang skor atau menyalin angka dari tempat lain tanpa log.
- Jangan menandai hasil sebagai verified tanpa `verifyToken` dari Jobs+Inspect.
- Jangan mengubah dataset evaluasi atau memilih subset yang menguntungkan tanpa
  mencantumkannya di catatan.
- Jangan melakukan PR massal/automation di luar cakupan (upstream tidak
  mengotomasi PR komunitas).
- Jangan mencetak `HF_TOKEN` ke log atau berkas hasil.

## Kriteria selesai

- Smoke test lulus (exit 0) dan hasil skala penuh/terbatas tercatat.
- YAML `.eval_results` valid, `task_id` cocok dengan dataset, nilai berasal
  dari log.
- PR komunitas terkirim (atau hasil tersimpan dengan konfigurasi lengkap).
- Backend, model revision, limit, dan catatan tools terdokumentasi.

## Sumber

- https://huggingface.co/docs/hub/eval-results — skema `.eval_results`, badge, alur PR komunitas
- https://huggingface.co/blog/community-evals — latar community evals
- https://huggingface.co/docs/lighteval — lighteval; https://inspect.aisi.org.uk/ — inspect-ai
