---
name: flash-attention
description: 'Use when percepat attention transformer di GPU.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, attention, cuda, performance, flash-attention]
triggers:
  - flash-attn
  - FlashAttention
  - scaled_dot_product_attention
  - long context OOM
  - SDPA backend
dependencies:
  - python>=3.10
  - torch>=2.2
  - cuda-toolkit
  - ninja
  - packaging
metadata:
  hermes:
    category: mlops
---

# Flash Attention — attention hemat memori di GPU

Flash Attention menurunkan IO attention lewat tiling dan rekalkulasi. PyTorch 2.2+ sudah punya jalur
SDPA yang otomatis memilih kernel flash; library `flash-attn` menambah kontrol dan fitur (varlen,
rotary, dll.). Versi PyPI yang tercatat: `flash-attn` 2.8.3.post2; FlashAttention-3 beta ada di
direktori `hopper` repo, dan `flash-attn-4` masih beta.

## When to use

- Training/inference transformer dengan sequence >512 token di GPU NVIDIA.
- OOM pada attention standar dan butuh pengurangan memori tanpa mengubah matematika.
- Ingin memaksa/menonaktifkan backend SDPA untuk benchmark atau debugging numerik.
- Butuh kernel FA2 untuk head dim khusus atau `flash_attn_varlen_func`.

Bukan untuk: CPU, Apple MPS, atau GPU Volta (V100) — tidak didukung; sequence pendek (<256) yang
overhead-nya tidak sepadan; atau model dengan head dim di luar dukungan kernel (cek dokumentasi
sebelum memaksa). Untuk TPU/ROCm gunakan jalur resmi masing-masing.

## Langkah kerja

1. Cek GPU: `nvidia-smi` dan `python -c "import torch; print(torch.cuda.get_device_capability())"`.
   FA2 butuh sm75+ (Turing/Ampere/Ada); FA3 hanya Hopper (H100/H800, sm90).
2. Pakai jalur termudah dulu: `F.scaled_dot_product_attention(q, k, v, is_causal=True)` pada
   PyTorch ≥2.2. Cek backend yang terpilih dengan `torch.nn.attention.sdpa_kernel`.
3. Bila perlu fitur library: `pip install flash-attn --no-build-isolation` (butuh CUDA toolkit,
   `ninja`, `packaging`, PyTorch ≥2.2; kompilasi bisa lama).
4. Untuk Hopper/FA3: masuk `hopper/`, `python setup.py install`, lalu
   `import flash_attn_interface`. Jangan memasang FA3 di A100/T4 — kernel tidak ada untuk sm80.
5. Perhatikan tata letak: SDPA memakai `[B, H, S, D]`, `flash_attn_func` memakai `[B, S, H, D]`.
6. Ukur sebelum/sesudah pada bentuk tensor nyata: waktu per step, memori puncak, dan selisih maksimum
   output terhadap attention referensi.

## Contoh

```python
import torch
import torch.nn.functional as F

q = torch.randn(2, 8, 4096, 64, device="cuda", dtype=torch.bfloat16)  # [B,H,S,D]
k = torch.randn_like(q)
v = torch.randn_like(q)

with torch.nn.attention.sdpa_kernel(torch.nn.attention.SDPBackend.FLASH_ATTENTION):
    out = F.scaled_dot_product_attention(q, k, v, is_causal=True)
print(out.shape, out.dtype)
```

```python
from flash_attn import flash_attn_func

# q, k, v: [batch, seqlen, nheads, headdim]
q = q.transpose(1, 2).contiguous()
out = flash_attn_func(q, k.transpose(1, 2).contiguous(), v.transpose(1, 2).contiguous(),
                      dropout_p=0.0, causal=True)
```

```bash
# cek dukungan GPU
python - <<'PY'
import torch
print(torch.cuda.get_device_name(), torch.cuda.get_device_capability())
PY
# FA3 (khusus Hopper, CUDA >= 12.3)
cd flash-attention/hopper && python setup.py install
```

## Edge case (pitfalls)

- **`ImportError: cannot import flash_attn`**: sering karena build isolation; pasang dengan
  `--no-build-isolation` setelah `ninja --version` berfungsi (exit 0).
- **FA3 di A100/RTX**: gagal atau jatuh ke kernel lain; FA3 hanya untuk Hopper. Di sm80 gunakan FA2
  (`flash-attn` 2.x) atau SDPA.
- **`RuntimeError: CUDA error`**: cek compute capability; V100 (7.0) tidak didukung.
- **FP32**: kernel hanya fp16/bf16 (FA3 menambah fp8 untuk forward); konversi dtype sebelum memanggil.
- **Tidak ada speedup**: ukur panjang sequence. <512 token keuntungan kecil; 512–2K sedang; >2K
  paling terasa. Overhead pemanggilan bisa menghabiskan keuntungan pada batch kecil.
- **Bentuk salah**: `[B,H,S,D]` vs `[B,S,H,D]` adalah sumber bug paling umum; transpose + contiguous.
- **`dropout_p` saat eval**: SDPA selalu menerapkan dropout sesuai argumen; berikan `0.0` saat eval.
- **Head dim besar**: di luar batas kernel, SDPA akan memilih backend lain; jangan mengklaim memakai
  flash tanpa memeriksa backend.
- **CUDA/kompilasi**: butuh `nvcc` yang cocok dengan PyTorch; wheel pra-bangun bisa dipakai untuk
  menghindari kompilasi.

## Guardrail

- Selalu benchmark pada GPU dan sequence length Anda sendiri; angka 2–4× dari paper bukan jaminan.
- Jangan mengaktifkan FA3/FA4 beta di produksi tanpa uji numerik dan rollback.
- Jangan mengubah dtype model hanya untuk memenuhi kernel tanpa memeriksa dampak akurasi.
- Verifikasi output terhadap referensi (mis. `F.scaled_dot_product_attention` dengan backend math)
  pada satu batch sebelum mempercayai speedup.

## Kriteria selesai

- [ ] Compute capability dan versi CUDA/PyTorch dicatat.
- [ ] Backend yang dipakai benar-benar terpilih (dicek, bukan diasumsikan).
- [ ] Ada angka waktu dan memori sebelum/sesudah pada bentuk tensor nyata.
- [ ] Selisih numerik terhadap referensi dalam toleransi yang Anda tetapkan.

## Sumber

- https://pypi.org/project/flash-attn (2.8.3.post2; FA3 butuh H100/H800, CUDA ≥12.3; PyTorch ≥2.2)
- https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.scaled_dot_product_attention.html (SDPA, dropout)
- https://docs.pytorch.org/docs/main/generated/torch.nn.attention.SDPBackend.html (backend enum)
- https://github.com/Dao-AILab/flash-attention (repo, `hopper/`, `flash_attn_interface`)
- https://pypi.org/project/flash-attn-4 (4.0.0b44, masih beta)

## Referensi

- `references/benchmarks.md`, `references/transformers-integration.md`
- `references/common-workflows.md`
