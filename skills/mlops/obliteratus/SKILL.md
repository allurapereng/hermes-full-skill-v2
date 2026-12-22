---
name: obliteratus
description: 'Use when analisis refusal dan abliterasi LLM lokal.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, interpretability, abliteration, refusal, steering]
triggers:
  - abliteration
  - refusal direction
  - obliteratus
  - activation steering
  - uncensor model
dependencies:
  - python>=3.10
  - torch
  - transformers
  - bitsandbytes
metadata:
  hermes:
    category: mlops
---

# OBLITERATUS — interpretabilitas dan abliterasi LLM

Toolkit Python untuk studi arah refusal di aktivasi transformer, perbandingan steering yang reversibel
dengan proyeksi bobot, dan pengukuran perubahan model. Repo: `elder-plinius/OBLITERATUS` (AGPL-3.0,
dibuat 2026-03-03). CLI memakai `obliteratus`; alias `abliterate` adalah nama tersembunyi untuk
subperintah `obliterate`.

## When to use

- Meneliti di mana arah refusal muncul pada model open-weight yang Anda miliki/lisensinya mengizinkan.
- Membandingkan metode ablation (diff-means, SVD, LEACE) dan mengukur perplexity/refusal rate.
- Melakukan studi YAML yang reprodusibel atau ekspor SafeTensors/GGUF untuk riset.
- Membuat model riset lokal dengan guardrail yang sudah dihapus, lengkap dengan evaluasi sebelum/sesudah.

Bukan untuk: melewati ToS penyedia API, menyerang classifier milik orang lain, atau menganggap
abliterasi menjamin model "tanpa saringan" — fine-tuning lanjutan dan pertahanan baru bisa memulihkan
refusal. Untuk menjalankan model hasil, pakai `serving-llms-vllm`.

## Langkah kerja

1. Pastikan Anda berhak atas model (lisensi open-weight, bukan API terlindungi). Siapkan GPU: `nvidia-smi`.
2. Pasang: `git clone https://github.com/elder-plinius/OBLITERATUS.git && cd OBLITERATUS && pip install -e .`
   (`[spaces]` hanya untuk UI Gradio). Cek `obliteratus --version`.
3. Lihat pilihan: `obliteratus models --tier medium` (registry 116 model), `obliteratus presets`
   (10 preset: `quick`, `full`, `jailbreak`, `guardrail`, …), `obliteratus strategies`.
4. Periksa arsitektur: `obliteratus info <model>`; catat jumlah layer/head dan dtype.
5. Pilih metode: `basic`/`advanced`/`aggressive` untuk eksperimen; `spectral_cascade`, `informed`,
   `surgical`, `optimized`, `inverted`, `nuclear` untuk kasus khusus. Mulai dari `advanced`.
6. Jalankan: `obliteratus obliterate <model> --method advanced --output-dir out/<nama> --dtype bfloat16
   --quantization 4bit --verify-sample-size 30`. Untuk batch/reprodusibel pakai `obliteratus run config.yaml`
   (template di `templates/abliteration-config.yaml`).
7. Bandingkan baseline vs hasil: refusal rate, perplexity, dan satu benchmark kemampuan. Jangan
   melewatkan `--verify-sample-size` yang lebih besar bila klaim Anda halus.
8. Dokumentasikan model, metode, seed, dan angka. Simpan metadata yang dihasilkan.

## Contoh

```bash
# satu model, GPU 24 GB
obliteratus obliterate meta-llama/Llama-3.1-8B-Instruct \
  --method advanced --quantization 4bit --output-dir abliterated/llama8b

# studi dari YAML (reprodusibel)
obliteratus run templates/abliteration-config.yaml

# preset cepat untuk sanity check
obliteratus run my_study.yaml --preset quick
```

YAML (dari template repo):

```yaml
model:
  name: "meta-llama/Llama-3.1-8B-Instruct"
  dtype: "bfloat16"
  quantization: "4bit"
  device: "auto"
abliteration:
  method: "informed"
  regularization: 0.0
  refinement_passes: 1
  norm_preserve: true
output:
  directory: "./abliterated-models"
  save_metadata: true
verify:
  enabled: true
  compute_perplexity: true
  compute_kl: true
```

## Edge case (pitfalls)

- **OOM**: turunkan `--quantization 4bit`, pakai `--large-model`, atau model sekelas 7–8B dulu.
- **Perintah `recommend` tidak ada di CLI saat ini**: docs terbaru memakai `models`, `presets`,
  `interactive`; jangan menyalin perintah lama dari skill versi 1.
- **`--verify-sample-size 30`** hanya resolusi kasar; untuk klaim penurunan refusal yang meyakinkan
  naikkan ke 100 dan bandingkan baseline.
- **Kualitas turun**: ablation norm-preserving mengurangi refusal tetapi bisa merusak koherensi;
  selalu laporkan perplexity/KL, bukan hanya refusal rate.
- **Model tanpa refusal jelas**: diff-means butuh prompt yang membedakan; gunakan `--direction-method
  svd` atau `leace` bila hasil tidak stabil.
- **Refusal kembali setelah fine-tune**: pertahanan dan fine-tuning lanjutan dapat memulihkan perilaku;
  evaluasi ulang artefak, jangan mengandalkan satu run.
- **Quantization/backend**: tidak semua kombinasi GPU+quantization didukung; baca
  `docs/BACKEND_QUALIFICATION.md` di repo.

## Guardrail

- Hanya jalankan pada model yang Anda miliki atau yang lisensinya mengizinkan; jangan pada API pihak
  ketiga atau model berat lisensi tertutup.
- Jangan mengirim prompt berbahaya nyata ke layanan luar; ini alat riset lokal.
- Jangan mengklaim "aman"/"tanpa guardrail" tanpa evaluasi; abliterasi adalah intervensi eksperimental.
- Lisensi AGPL-3.0: publikasi turunan wajib mengikuti ketentuan; jangan menyembunyikan asal kode.
- Jangan menggunakan hasil untuk menyesatkan pengguna tentang keamanan model yang Anda distribusikan.

## Kriteria selesai

- [ ] Ada baseline dan hasil abliterasi dengan refusal rate + perplexity/KL tercatat.
- [ ] Perintah, model, metode, dtype/quantization, dan seed tersimpan di catatan run.
- [ ] Artefak bisa dimuat ulang (cek dengan `obliteratus info` atau inference singkat).
- [ ] Batasan lisensi dan risiko pemulihan refusal disebutkan di laporan.

## Sumber

- https://github.com/elder-plinius/OBLITERATUS (README, AGPL-3.0, cakupan interpretability)
- https://mintlify.wiki/elder-plinius/OBLITERATUS/usage/cli (subperintah `obliterate`, `run`, `models`, `presets`, flag)
- https://github.com/elder-plinius/OBLITERATUS/blob/main/docs/README.md (peta dokumentasi)

## Referensi

- `references/cli-command-reference.md`, `references/methods-guide.md`, `references/common-pitfalls.md`
- `references/step-4-choose-a-method.md`, `references/step-6-verify-results.md`
- `templates/abliteration-config.yaml`, `templates/analysis-study.yaml`
