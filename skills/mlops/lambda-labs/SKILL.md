---
name: lambda-labs
description: 'Use when sewa instans GPU on-demand Lambda Cloud.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, gpu, cloud, lambda, training, ssh]
triggers:
  - Lambda Cloud instance
  - sewa GPU on-demand
  - lambda cloud API
  - Lambda Stack
  - ssh instance GPU
dependencies:
  - python>=3.9
  - curl
  - ssh
metadata:
  hermes:
    category: mlops
---

# Lambda Cloud GPU

Panduan menjalankan beban ML di Lambda Cloud (on-demand VM + 1-Click Clusters). Domain resmi saat run:
`lambda.com` (dulu `lambda.ai` dialihkan), konsol `cloud.lambda.com`, docs `docs.lambda.com`.
API: `https://cloud.lambda.com/api/v1/...` dengan header `Authorization: Bearer <API_KEY>`.

## When to use

- Butuh GPU on-demand per jam untuk training/fine-tuning tanpa mengelola cluster (A10/A6000/H100/B200).
- Ingin instans Linux siap pakai dengan driver NVIDIA, CUDA, PyTorch/JAX (Lambda Stack).
- Otomasi buat/hapus instans lewat Cloud API atau 1-Click Clusters multi-node.

Bukan untuk: job serverless/event-driven (pakai `modal`), inferensi CPU murah (pakai VPS biasa), atau
butuh auto-stop saat idle (Lambda tidak punya auto-stop; harus terminate manual). Untuk cluster Kubernetes
terkelola pertimbangkan penyedia lain.

## Langkah kerja

1. Buat akun di https://lambda.com, tambah metode pembayaran, buat API key, dan unggah SSH key
   (wajib sebelum launch).
2. Launch lewat konsol `https://cloud.lambda.com/instances` atau API:
   `POST https://cloud.lambda.com/api/v1/instance-operations/launch` dengan `region_name`,
   `instance_type_name`, `ssh_key_names`, `file_system_names` (opsional), `name`.
3. Tunggu 3–15 menit sampai IP muncul; `ssh ubuntu@<IP>` (atau `ssh -i ~/.ssh/key ubuntu@<IP>`).
4. Verifikasi lingkungan: `nvidia-smi`, `python -c "import torch; print(torch.cuda.is_available())"`,
   `nvcc --version`.
5. Siapkan data: pakai filesystem persisten di region yang sama agar tidak unduh ulang setelah terminate.
6. Pantau pemakaian di dashboard; **terminate manual** setelah selesai (tidak ada auto-stop).
7. Untuk multi-node, gunakan 1-Click Cluster atau API; jangan berbagi filesystem lintas region.

## Contoh

```bash
# Melihat instans yang aktif
curl -s https://cloud.lambda.com/api/v1/instances \
  -H "Authorization: Bearer $LAMBDA_API_KEY" -H "accept: application/json"

# Launch 1x H100 (cek nama instance type di GET /api/v1/instance-types dulu)
curl -s -X POST https://cloud.lambda.com/api/v1/instance-operations/launch \
  -H "Authorization: Bearer $LAMBDA_API_KEY" -H "Content-Type: application/json" \
  -d '{"region_name":"us-west-1","instance_type_name":"gpu_1x_h100_pcie",
       "ssh_key_names":["lambda_key"],"name":"train-1","quantity":1}'

# Terminate (id dari respons /instances)
curl -s -X POST https://cloud.lambda.com/api/v1/instance-operations/terminate \
  -H "Authorization: Bearer $LAMBDA_API_KEY" -H "Content-Type: application/json" \
  -d '{"instance_ids":["<INSTANCE-ID>"]}'

# Akses Jupyter lewat tunnel
ssh -L 8888:localhost:8888 ubuntu@<IP>
```

## Edge case

- **Instans tidak mau launch** → cek ketersediaan region/GPU; coba region atau tipe lain.
- **SSH connection refused** → instans masih inisialisasi (3–15 menit), tunggu lalu coba lagi.
- **Data hilang setelah terminate** → root volume ikut hilang; pakai filesystem persisten.
- **API launch 429** → endpoint launch dibatasi 1 request/12 detik (5/menit); beri jeda dan retry.
- **UUID region/type baru** → ambil ulang dari `GET /api/v1/instance-types` dan `/api/v1/regions`
  (nama bisa berubah antar-rilis API).
- **GPU tidak terdeteksi** → reboot instans atau cek image/driver; jangan langsung reinstall driver.
- **Transfer data lambat** → filesystem harus di region sama dengan instans.

## Guardrail

- Jangan hard-code API key di skrip/repo; pakai env var dan rotasi bila bocor.
- Selalu `terminate` instans yang tidak dipakai — tagihan berjalan terus meski idle.
- Jangan simpan data penting hanya di root volume; sinkron ke filesystem persisten/backup.
- Batasi retry launch (rate limit) dan cek `quantity` sebelum eksekusi massal.

## SSH & JupyterLab

```bash
ssh-keygen -t ed25519 -f ~/.ssh/lambda_key     # unggah public key ke konsol
ssh -i ~/.ssh/lambda_key ubuntu@<IP>
ssh -L 8888:localhost:8888 ubuntu@<IP>         # tunnel JupyterLab
# Di instans: jupyter lab --ip=0.0.0.0 --port=8888
```

Firewall default hanya port 22 (SSH); port lain diatur di konsol. Bandwidth inter-instans satu region
hingga ~200 Gbps; outbound internet dibatasi. Tambah kunci lain dengan menambah baris ke
`~/.ssh/authorized_keys` atau `ssh-import-id gh:<username>`.

## Cost optimization

| Task | GPU disarankan |
|---|---|
| Fine-tune LLM 7B | A100 40GB / H100 |
| Fine-tune LLM 70B | 8× H100 |
| Inference | A10, A6000 |
| Development | V100, A10 |

1. Gunakan filesystem agar tidak unduh ulang data. 2. Checkpoint sering. 3. Jangan over-provision GPU.
4. Terminate instans idle secara manual.

## Kriteria selesai

- Instans aktif terlihat di `GET /api/v1/instances`, `nvidia-smi` mendeteksi GPU, dan `torch.cuda.is_available()` True.
- Koneksi SSH berhasil dan pekerjaan tersimpan di filesystem persisten (bila dipakai).
- Instans yang tidak dipakai sudah di-terminate; tidak ada tagihan menggantung.

## Detail references

- `references/advanced-usage.md`, `references/troubleshooting.md`, `references/python-api.md`,
  `references/training-workflows.md`, `references/when-to-use-lambda-labs.md`,
  `references/common-workflows.md`, `references/gpu-instances.md`, `references/persistent-storage.md`,
  `references/cli-with-curl.md`, `references/1-click-clusters.md`

## Sumber (dibuka saat run)

- https://docs.lambda.com/ (redirect dari docs.lambda.ai; on-demand, Lambda Stack Ubuntu 22.04)
- https://docs.lambda.com/api/ (Bearer auth, POST /api/v1/instance-operations/launch, rate limit 1/12s)
- https://cloud.lambda.com/ (konsol; redirect dari cloud.lambda.ai)
- https://lambda.com/ (redirect dari lambda.ai)

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
