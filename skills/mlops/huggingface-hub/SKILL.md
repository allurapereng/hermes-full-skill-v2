---
name: huggingface-hub
description: 'Use when kelola model dan dataset lewat CLI hf.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, huggingface, cli, hub, download, upload]
triggers:
  - hf download
  - hf upload
  - huggingface-cli
  - snapshot_download
  - HF_TOKEN
dependencies:
  - python>=3.10
  - huggingface_hub>=2.8
  - git-lfs
metadata:
  hermes:
    category: mlops
---

# Hugging Face Hub — CLI `hf` dan Python client

`hf` adalah CLI resmi `huggingface_hub` (menggantikan `huggingface-cli` yang sudah usang). Versi
terbaru yang tercatat: `huggingface-hub` 2.8.0. Di v2, API lama dihapus dan dependensi HTTP berganti
ke `httpx2`; kode 1.x perlu dicek ulang.

## When to use

- Mengunduh model/dataset/gated repo ke cache atau direktori lokal sebelum training.
- Mengunggah adapter, checkpoint, atau folder dataset ke repo Hub.
- Mengelola repo (buat, hapus file, branch, tag), cache, atau job di Hub.
- Skrip Python butuh `HfApi`, `snapshot_download`, atau `upload_folder`.

Bukan untuk: melamar/menjalankan inference endpoint produksi (pakai klien inferensi), atau transfer
file antar dua cloud non-Hub. Untuk training setelah unduh, lanjut ke skill `peft`/`accelerate`.

## Langkah kerja

1. Pasang CLI: `curl -LsSf https://hf.co/cli/install.sh | bash` (Windows: skrip PowerShell resmi).
   Alternatif: `pip install -U huggingface_hub`. Cek dengan `hf --version`.
2. Login: `hf auth login` (token dari huggingface.co/settings/tokens) atau set `HF_TOKEN`. Cek
   `hf auth whoami`. Jangan menaruh token di argumen yang terlihat di history.
3. Cari dan lihat: `hf models list --search <kata>`, `hf models info <repo>`,
   `hf datasets info <repo>`.
4. Unduh: `hf download <repo> --include "*.safetensors" "config.json" --local-dir ./model`. Untuk
   repo gated, buka halaman model dan terima lisensi dulu.
5. Unggah: `hf upload <repo> ./folder . --commit-message "..."`. Di v2, `upload_large_folder` dan
   `hf upload-large-folder` **dihapus** — pakai `hf upload` / `Api.upload_folder`.
6. Kelola cache: `hf cache list`, `hf cache verify`, `hf cache prune`.
7. Otomatisasi: tambahkan `--format json` dan baca JSON, jangan mem-parsing tabel teks.

## Contoh

CLI:

```bash
hf auth login
hf download Qwen/Qwen2.5-7B-Instruct \
  --include "*.safetensors" "*.json" "tokenizer*" \
  --local-dir ./models/qwen2.5-7b

hf upload my-org/my-lora ./out/adapter . \
  --commit-message "add adapter r=16" --private

hf cache list | head
hf cache prune --dry-run
```

Python:

```python
from huggingface_hub import HfApi, snapshot_download

path = snapshot_download(
    "Qwen/Qwen2.5-7B-Instruct",
    allow_patterns=["*.safetensors", "*.json", "tokenizer*"],
    local_dir="./models/qwen2.5-7b",
)

api = HfApi()
api.upload_folder(
    repo_id="my-org/my-lora",
    folder_path="./out/adapter",
    commit_message="add adapter r=16",
    repo_type="model",
)
print([r.id for r in api.list_models(search="qwen2.5", limit=5)])
```

## Edge case (pitfalls)

- **`huggingface-cli` tidak dikenal**: sudah diganti `hf`; di v2 `hf repo`/`hf repo-files delete`
  menjadi `hf repos`/`hf repos delete-files`.
- **`upload_large_folder` AttributeError**: dihapus di v2; pakai `upload_folder`/`hf upload`.
- **401/403 pada repo gated**: token belum punya akses atau lisensi belum diterima di web.
- **Token bocor**: jangan di-`--token` di skrip bersama; pakai `HF_TOKEN` dari env/secret.
- **Disk penuh**: cache default ada di `HF_HOME`/`~/.cache/huggingface`; set `HF_HOME` ke disk besar
  dan jalankan `hf cache prune --dry-run` dulu.
- **Upload terputus**: `hf upload` melakukan commit; untuk folder besar mulai ulang aman (file yang
  sudah ada tidak diunggah ulang), tetapi hindari dua penulis bersamaan.
- **Kode 1.x di lingkungan 2.x**: `httpx`/exception lama tidak kompatibel; impor dari
  `huggingface_hub.utils` (`get_session`, `httpx`).
- **`--format json`**: output bisa berubah antar versi; pin versi di CI.

## Guardrail

- Jangan pernah menulis token HF ke repo, log, atau pesan; pakai secret env.
- Jangan mengunggah data pribadi/berlisensi ke repo publik; cek `--private` dan lisensi dataset.
- Jangan menghapus repo (`hf repos delete`) tanpa konfirmasi; operasi ini permanen.
- Hormati lisensi model (Llama, Gemma, dll.) sebelum mengunduh dan mendistribusikan ulang.

## Kriteria selesai

- [ ] `hf --version` dan `hf auth whoami` berhasil (atau mode anonim memang disengaja).
- [ ] File yang diminta ada di `--local-dir` dan jumlahnya cocok dengan `--include`.
- [ ] Upload selesai dan muncul di halaman repo (dicek via `hf models info`/web).
- [ ] Tidak ada token/secret di file yang diunggah.

## Sumber

- https://huggingface.co/docs/huggingface_hub/en/guides/cli (instalasi, `hf`, daftar perintah)
- https://huggingface.co/docs/huggingface_hub/concepts/migration_v2 (API yang dihapus, `hf upload`, `httpx2`)
- https://pypi.org/project/huggingface-hub (2.8.0)
- https://huggingface.co/docs/huggingface_hub/en/guides/download
