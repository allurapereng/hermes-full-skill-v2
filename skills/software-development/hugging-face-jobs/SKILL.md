---
name: hugging-face-jobs
description: 'Use when running scripts on Hugging Face Jobs.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [huggingface, jobs, hf-cli, gpu, uv, training]
triggers:
  - menjalankan skrip Python/UV di infrastruktur Hugging Face Jobs
  - butuh GPU/TPU sementara tanpa membuat Space
  - memonitor, menunggu, atau mengulang job HF dari CLI/API
dependencies:
  - huggingface_hub dengan CLI `hf` (sudah `hf auth login`)
  - saldo kredit Hugging Face positif
  - skrip UV dengan header dependensi PEP 723 (untuk `hf jobs uv run`)
metadata:
  hermes:
    category: software-development
    tags: [huggingface, jobs, gpu, uv]
---

# hugging-face-jobs — compute sementara di Hugging Face Jobs

Job berjalan di infrastruktur Hugging Face: satu perintah, satu image
(Hugging Face Spaces atau Docker Hub), dan satu `--flavor` hardware (CPU, GPU,
TPU). Butuh akun ter-login dan saldo kredit positif. Timeout default 30 menit,
jadi set `timeout` untuk training. Job non-detached keluar dengan kode non-zero
bila gagal, sehingga bisa dirantai dengan `&&`.

## When to use

- Ingin menjalankan skrip training/eval/OCR sekali jalan dengan GPU tanpa
  mengelola Space atau server sendiri.
- Perlu menjalankan skrip lokal atau URL remote yang dependensinya ditulis
  inline sebagai UV script.
- Perlu memantau, menunggu, mengulang, atau SSH ke job yang sedang berjalan.

**Bukan untuk:** layanan inference permanen (pakai Inference Endpoints);
job yang butuh lebih dari batas waktu/kuota akun; menjalankan kode tanpa
meninjau isi dan izinnya lebih dulu — selalu review skrip dan secret yang
dikirim.

## Langkah kerja

1. Pastikan login dan hardware tersedia:

```bash
hf auth whoami
hf jobs hardware
```

2. Jalankan skrip lokal dengan UV (dependensi di header PEP 723):

```bash
hf jobs uv run --name eval-run --flavor a10g-small \
  --timeout 2h scripts/eval.py
```

3. Atau jalankan image + perintah gaya Docker:

```bash
hf jobs run --name hello-world python:3.12 python -c "print('Hello world')"
```

4. Untuk job panjang, pakai `--detach`, lalu pantau dan tunggu:

```bash
hf jobs ls -q
hf jobs wait <job_id>
hf jobs rerun <job_id>
```

5. Dari Python, kirim secret hanya bila workload memang butuh Hub:

```python
from huggingface_hub import HfApi, get_token

api = HfApi()
job = api.run_uv_job(
    "train.py",
    flavor="a10g-small",
    timeout="2h",
    secrets={"HF_TOKEN": get_token()},
)
print(job.id, job.url)
```

6. Verifikasi hasil: exit code 0, log job, dan artefak (mis. repo/dataset yang
   di-push) benar-benar ada.

## Contoh

- Mount direktori lokal untuk input/output: `hf jobs uv run -v ./pdfs:/input
  -v ./md-out:/output:rw ocr.py`.
- `hf jobs uv run` memakai image `astral-sh/uv:python3.12-bookworm` secara
  default; ganti dengan `--image` bila perlu.
- `hf jobs wait` exit 0 hanya jika semua job sukses — cocok untuk CI.

## Edge case

- Tanpa `--flavor`, job memakai CPU; GPU harus disebut eksplisit (mis.
  `a10g-small`).
- Timeout default 30 menit; job training lebih lama akan dihentikan.
- `run_uv_job("x.py")` di Python tidak identik dengan `hf jobs uv run x.py`:
  API butuh `image`/`flavor` eksplisit, CLI memakai default.
- Secret yang tidak dibutuhkan jangan dikirim; `get_token()` hanya untuk
  workload yang perlu mengakses Hub.
- Kredit habis atau login kedaluwarsa → job gagal sebelum mulai.
- `hf jobs ssh <job_id>` hanya untuk pengguna dengan akses tulis namespace.

## Guardrail

- Review skrip sebelum submit; jangan menjalankan URL remote yang tidak
  dipercaya.
- Jangan menempelkan token ke argumen/log; gunakan secret atau env.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan menganggap job selesai hanya karena submit berhasil; cek status.

## Kriteria selesai

- Job berstatus `COMPLETED` (atau exit code sesuai harapan) dan URL job dicatat.
- Log/artefak diperiksa; tidak ada secret yang bocor di log.
- Biaya/flavor dan timeout sesuai kebutuhan.

## Sumber

- https://huggingface.co/docs/huggingface_hub/en/guides/jobs — CLI, API, timeout, secret, volume
- https://huggingface.co/docs/hub/en/jobs-quickstart — quickstart dan batas
- https://huggingface.co/docs/hub/en/jobs-configuration — konfigurasi job
