---
name: river-client-training
description: 'Use when training models on River (SFT or RL).'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [training, river, lora, sft, rl, grpo, distillation]
triggers:
  - river_client
  - train_step River
  - LoRA River GPU
  - River Console metric
  - importance_sampling cispo
dependencies:
  - python>=3.12
  - river-client>=0.27
metadata:
  hermes:
    category: training
---

# River Client — pelatihan LoRA/SFT/RL

## When to use

- Menulis atau meninjau kode yang memakai paket `river_client`: membuat model LoRA di sesi GPU River,
  menyusun data latih untuk `train_step`, sampling dari bobot latih, melaporkan metrik ke River Console,
  atau membangun loop latih yang tahan gagal (session loss, kapasitas, timeout).
- Distilasi teacher→student (target lunak atau on-policy) atau RL/GRPO dengan `importance_sampling`/`ppo`/`cispo`.
- Butuh checkpoint bobot + optimizer yang bisa dilanjutkan lintas sesi.

Bukan untuk: pretraining dari nol (pakai `torchtitan`), fine-tuning lokal dengan Unsloth/Axolotl/TRL tanpa
layanan River, atau inferensi produksi (pakai `serving-llms-vllm`). Untuk data format multimodal gambar,
lihat `references/gambar-multimodal.md`.

## Langkah kerja

1. Pasang `pip install river-client` (0.27.0 saat run; butuh Python ≥3.12) dan siapkan sesi GPU River.
2. Susun data latih sesuai `references/format-data-latih.md`; untuk RL susun dict manual (`old_logprobs`
   dan `advantages` mulai `prompt_len-1`, satu `0.0` di ekor).
3. Pilih loss: `cross_entropy` untuk SFT, `importance_sampling` untuk RL on-policy satu epoch (GRPO),
   `ppo` untuk multi-epoch dengan clip dua sisi, `cispo` untuk sampel stale/off-policy.
4. Ambil langkah dengan `model.train_step(...)` (bukan `forward_backward` + `optim_step` terpisah).
5. Set LR sesuai tabel (semua loss SUM-reduced, LR lebih kecil dari resep mean-reduced).
6. Laporkan metrik ke River Console dengan `define_metric` + `log` (butuh river-client ≥ 0.14).
7. Simpan checkpoint (`save_weights`, mode inference untuk PEFT) dan bangun loop auto-recovery.
8. Verifikasi dengan `scripts/validate_skills.py` bila meninjau skill repo, dan uji satu langkah latih nyata.

## Distilasi teacher → student

Guru tidak butuh model latih: `session.sample(..., base_model=TEACHER)`. Syarat keras: guru dan murid **harus berbagi tokenizer/vocab**.

- Distilasi target lunak: sample guru dengan `logprobs=K`, susun `target_tokens`/`weights` bentuk `[T, K]` (baris `p-1+j` berisi top-K guru untuk token respons ke-j).
- Distilasi on-policy: sample dari murid, skor token yang sama di guru via `return_prompt_logprobs=True`, pakai selisih per-token sebagai advantage pada `importance_sampling`.

## Loss dan learning rate

Semua loss **SUM-reduced** (bukan mean) — LR harus lebih kecil dari resep mean-reduced.

| loss_fn | untuk | kwarg | LR awal |
|---|---|---|---|
| `cross_entropy` | SFT; juga top-K target lunak `[T,K]` | — | `1e-4` |
| `importance_sampling` | RL on-policy satu epoch (GRPO) | — | `4e-5` |
| `ppo` | multi-epoch pada batch sama, clip dua sisi | `clip_low`, `clip_high` | `1e-5`–`4e-5` |
| `cispo` | sampel stale/off-policy, clip satu sisi | `eps_max` (default 6,0) | `1e-5`–`4e-5` |

Metrik RL di `ForwardResult.metrics`: `mean_ratio`, `kl`, `entropy`, `clip_frac`, `truncation_frac`.

## Metrik ke River Console

Butuh `river-client` ≥ 0.14.

```python
model.define_metric("update", hidden=True)
model.define_metric("train/*", step_metric="update")
model.log({"update": update, "train/loss_mean": fb.metrics["loss_mean"]})
```

- Nilai dan sumbu-x **dalam satu panggilan**; jangan bergantung pada `model.step`.
- Evaluasi tertunda pakai sumbu sendiri (`eval_step`).
- Nilai harus angka finite; jangan pernah `log(None)`.
- Bandingkan run: tag `project` sama, `run` berbeda.

## Checkpoint

```python
ckpt = model.save_weights("my_ckpt")                       # bobot + optimizer
model.load_weights(ckpt.path, load_optimizer=True)
sampler_ckpt = model.save_weights("for_infer", mode="inference")   # PEFT, tanpa optimizer
session.create_model(..., checkpoint=ckpt)                 # pulihkan step & optimizer
```

## Edge case

- **Sesi hilang di tengah run** → sesi tidak durable; tanpa loop auto-recovery (lihat
  `references/auto-recovery-wajib-untuk-run-panjang.md`) pekerjaan hilang. Simpan checkpoint berkala.
- **FB gagal tetapi `optim_step` jalan** → `train_step` tidak membatalkan optimizer; `model.step` sudah maju.
- **Off-by-one RL** → `old_logprobs`/`advantages` mulai `prompt_len-1`, satu `0.0` di ekor.
- **Menyalin LR resep mean** → overshoot karena SUM-reduced; turunkan.
- **`return_logprobs` di forward-backward** → sudah no-op/deprecated.
- **Placeholder gambar mismatch** → selalu lewat renderer/`model_input`.
- **Kapasitas penuh/timeout** → backoff + retry dengan checkpoint terakhir, jangan mulai dari nol.

## Guardrail

- Jangan pernah `log(None)`/NaN ke Console; validasi angka finite sebelum kirim.
- Jangan menimpa checkpoint yang masih dipakai untuk inferensi; pakai nama berversi (`my_ckpt-<step>`).
- Untuk run panjang, batasi retry dengan backoff dan simpan state terakhir sebelum retry.
- Uji perubahan loss/LR pada beberapa langkah kecil dulu; jangan langsung run panjang.

## Jebakan (checklist)

- Jangan panggil `forward_backward` + `optim_step` berurutan bila maksudnya satu langkah penuh — pakai `train_step`.
- Ingat jalur error `train_step`: FB gagal tidak membatalkan optimizer; `model.step` sudah maju.
- Off-by-one RL: `old_logprobs`/`advantages` mulai `prompt_len-1`, satu `0.0` di ekor.
- LR SUM-reduced: menyalin LR resep mean akan overshoot.
- `return_logprobs` sudah no-op (deprecated) di forward-backward.
- Tidak ada helper bawaan untuk datum RL — susun dict manual seperti contoh.
- Sesi tidak durable; tanpa kerangka auto-recovery, run panjang pasti kehilangan pekerjaan.
- Gambar: selalu lewat renderer / `model_input` agar mismatch placeholder terdeteksi di klien.

## Kriteria selesai

- Satu `train_step` nyata selesai (exit 0) dan `ForwardResult.metrics` berisi angka finite.
- Metrik muncul di River Console dengan sumbu `update`/`eval_step` yang benar.
- Checkpoint tersimpan dan bisa dimuat ulang (`load_weights`), step/optimizer pulih.
- `scripts/validate_skills.py` lulus bila meninjau repo skill.

## Referensi

- Panduan lengkap (SKILL.md asli repo, verbatim): `references/panduan-lengkap.md`
- Alat validasi resmi repo: `scripts/validate_skills.py` (jalankan di root berisi `skills/*/SKILL.md`)
- Arsip paket repo: `README.md`, `references/repo/` (`LICENSE`, `plugin.json`, `marketplace.json`, `ci.yml`)
- Detail: `references/format-data-latih.md`, `references/auto-recovery-wajib-untuk-run-panjang.md`,
  `references/train-step-cara-utama-mengambil-langkah.md`, `references/rl-grpo-style-layout-pre-shift.md`,
  `references/pasang-dan-sambung.md`, `references/gambar-multimodal.md`,
  `references/catatan-penerapan-di-vps-ini.md`

## Sumber (dibuka saat run)

- https://github.com/riverai-org/river-skills (isinya, install, Apache-2.0, canonical di dalam paket)
- https://pypi.org/project/river-client/ (versi 0.27.0, Python ≥3.12)
- https://river.ai

## Verifikasi

- Jalankan `scripts/validate_skills.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
