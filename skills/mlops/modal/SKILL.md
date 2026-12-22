---
name: modal
description: 'Use when jalankan job GPU serverless di Modal.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, serverless, gpu, modal, inference]
triggers:
  - modal deploy
  - modal run
  - serverless GPU
  - Modal Volume
  - app.function gpu
dependencies:
  - python>=3.10
  - modal>=1.7
metadata:
  hermes:
    category: mlops
---

# Modal — GPU serverless untuk job dan API

Modal menjalankan fungsi Python di container yang dibuat dari `Image` dan dikonfigurasi di kode. Versi SDK di PyPI saat run: 1.7.2.dev4. Mode eksekusi: `modal run` (ephemeral), `modal serve` (dev + live
reload), `modal deploy` (persisten). Perintah GPU memerlukan metode pembayaran yang valid.

## When to use

- Job training/inferensi GPU sekali jalan atau batch besar tanpa mengelola cluster.
- Menyajikan model sebagai web endpoint yang scaling-nya otomatis.
- Butuh image Python + CUDA yang didefinisikan di kode dan persisten volume untuk bobot model.
- Scheduling berkala (cron) untuk job berat.

Bukan untuk: layanan yang butuh state lama di disk lokal (container ephemeral; pakai Volume atau
database eksternal), job yang harus selalu hidup (gunakan VM/K8s), atau GPU di luar daftar resmi.
Untuk serving LLM ber-throughput tinggi, pertimbangkan `serving-llms-vllm` di infrastruktur sendiri.

## Langkah kerja

1. Pasang dan login: `pip install modal && modal setup` (atau `modal token new`).
2. Tulis app: `app = modal.App("nama")`; definisikan `Image` dengan method chaining, mis.
   `modal.Image.debian_slim(python_version="3.12").uv_pip_install("torch==2.8.0")`.
3. Definisikan fungsi: `@app.function(image=image, gpu="L40S", timeout=3600)`.
4. Untuk data yang harus bertahan: buat Volume (`modal volume create --version=2 nama`), pasang
   `volumes={"/models": vol}`, dan panggil `vol.commit()` setelah menulis.
5. Uji lokal: `modal run app.py` (atau `fn.local()` untuk unit test cepat). Untuk API: `modal serve app.py`.
6. Deploy: `modal deploy app.py`; pantau `modal app logs <nama>` dan `modal app list`.
7. Verifikasi endpoint dengan `curl` atau klien, lalu matikan app yang tidak dipakai (`modal app stop`).

## Contoh

```python
import modal

app = modal.App("llm-infer")
image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("git")
    .uv_pip_install("torch==2.8.0", "transformers", "accelerate")
)
vol = modal.Volume.from_name("model-cache", create_if_missing=True)

@app.function(image=image, gpu="L40S", volumes={"/models": vol}, timeout=1800)
def generate(prompt: str) -> str:
    import os
    assert os.path.exists("/models/llama"), "model belum diunduh"
    vol.commit()
    return "ok: " + prompt

@app.function(image=image, gpu="H100:8", timeout=3600)
def train():
    ...

@app.local_entrypoint()
def main():
    print(generate.remote("halo"))
```

```bash
modal volume create --version=2 model-cache
modal run app.py
modal serve app.py          # endpoint dev
modal deploy app.py         # persisten
modal app logs llm-infer
modal shell --volume model-cache
```

## Edge case (pitfalls)

- **GPU tidak tersedia/kredit**: `gpu` harus salah satu dari `T4`, `L4`, `A10`, `L40S`, `A100-40GB`,
  `A100-80GB`, `RTX-PRO-6000`, `H100`/`H100!`, `H200`, `B200`/`B200+`, `B300`. B300 butuh CUDA ≥13.1;
  `gpu="H100:8"` meminta 8 GPU dalam satu container.
- **Cold start**: naikkan `scaledown_window` atau pakai `@modal.enter()` untuk memuat model sekali;
  container idle tetap ditagih selama window.
- **Image default**: tanpa `Image`, Modal memakai Debian + Python dengan minor version sama dengan
  Python lokal; jangan mengandalkan itu untuk CUDA.
- **Volume v1 default**: Volume baru sebaiknya `version=2` (`modal volume create --version=2`).
  Setelah menulis, `vol.commit()` wajib agar perubahan persisten; data yang dihapus bisa tetap
  ditagih hingga 4 hari.
- **Filesystem ephemeral**: file di luar Volume hilang saat container berhenti; jangan simpan
  checkpoint di `/tmp` lalu menganggapnya ada.
- **`modal run` vs `modal deploy`**: `run` ephemeral dan berhenti saat klien keluar (`--detach` untuk
  menahan); `deploy` persisten sampai `modal app stop`.
- **`.map` tak terkendali**: memetakan 10.000 item bisa membuat banyak container; batasi dengan
  `max_containers`/chunking.
- **Build image gagal**: pin versi dependensi dan samakan CUDA dengan versi torch; jangan
  `pip_install("torch")` tanpa versi di GPU baru.

## Guardrail

- Jangan menaruh secret di kode/image; pakai `modal.Secret` dan `secrets=[...]` di fungsi.
- Jangan meninggalkan app/deploy aktif tanpa batas; set `timeout`, `max_containers`, dan hentikan
  setelah job selesai.
- Jangan mengunggah data pribadi ke Volume publik; periksa kebijakan retensi dan enkripsi.
- Pantau biaya: GPU mahal (H100/B200), volume ditagih harian; cek pricing sebelum job besar.

## Kriteria selesai

- [ ] `modal run` berhasil untuk fungsi uji dan mencetak output.
- [ ] `modal deploy` (bila dipakai) menghasilkan URL/endpoint yang merespons.
- [ ] Volume terpasang dan data bertahan setelah container berikutnya (commit terbukti).
- [ ] Tidak ada secret di kode; timeout dan batas container diset.

## Sumber

- https://modal.com/docs/guide/images (definisi Image, `uv_pip_install`, default Python)
- https://modal.com/docs/guide/gpu (daftar GPU, `H100:8`, B300 CUDA 13.1)
- https://modal.com/docs/guide/volumes.md (Volume v2, `commit()`, penagihan 4 hari)
- https://modal.com/docs/guide/apps (`modal run`/`deploy`, ephemeral vs deployed)
- https://pypi.org/project/modal (1.7.2.dev4 saat run)

## Referensi

- `references/advanced-usage.md`, `references/gpu-configuration.md`, `references/web-endpoints.md`
- `references/troubleshooting.md`, `references/performance-optimization.md`
