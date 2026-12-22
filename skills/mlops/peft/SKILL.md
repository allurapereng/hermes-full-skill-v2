---
name: peft
description: 'Use when fine-tune LLM hemat VRAM dengan LoRA/QLoRA.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, training, peft, lora, qlora, fine-tuning]
triggers:
  - LoRA fine-tune
  - QLoRA
  - LoraConfig
  - get_peft_model
  - adapter merge
dependencies:
  - python>=3.10
  - peft>=0.22
  - transformers
  - bitsandbytes
metadata:
  hermes:
    category: mlops
---

# PEFT — LoRA, QLoRA, dan adapter lain

`peft` membekukan bobot dasar dan melatih matriks low-rank tambahan. Satu basis model bisa punya banyak
adapter kecil (ukuran MB, bukan GB), dan adapter bisa digabung ke bobot saat ekspor.

## When to use

- Fine-tune 7B–70B di GPU terbatas; LoRA penuh atau QLoRA 4-bit.
- Melatih beberapa tugas dari satu basis model dan menyimpan adapter terpisah per tugas.
- Butuh lanjut ke SFT/DPO/GRPO lewat TRL tanpa mengubah arsitektur model.
- Menggabungkan adapter ke bobot untuk deploy di vLLM/llama.cpp.

Bukan untuk: training dari nol atau pretraining (pakai `torchtitan`/FSDP), serving (pakai
`serving-llms-vllm`), atau fine-tune penuh model besar di banyak node.

## Langkah kerja

1. Pasang: `pip install peft transformers bitsandbytes accelerate` (peft 0.22.0 per Des 2026).
2. Muat model. Untuk QLoRA siapkan `BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
   bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.bfloat16)`.
3. Tentukan `LoraConfig`: `r` 8–16 awal, `lora_alpha=2*r`, `target_modules="all-linear"`,
   `lora_dropout=0.05`, `task_type="CAUSAL_LM"`. Naikkan `r` hanya bila kualitas kurang.
4. Bungkus dengan `get_peft_model(model, config)`; cek `print_trainable_parameters()`.
5. Latih dengan `Trainer`/`SFTTrainer`; aktifkan gradient checkpointing bila perlu dan panggil
   `model.enable_input_require_grads()` agar gradien sampai ke adapter.
6. Simpan adapter: `model.save_pretrained("out/adapter")`. Untuk deploy, gabung dengan
   `merged = model.merge_and_unload()` lalu `save_pretrained`.
7. Evaluasi pada data held-out sebelum dan sesudah merge; bandingkan loss dan satu metrik tugas.

## Contoh

```python
import torch
from transformers import AutoModelForCausalLM, BitsAndBytesConfig
from peft import LoraConfig, get_peft_model

bnb = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_use_double_quant=True,
    bnb_4bit_compute_dtype=torch.bfloat16,
)
model = AutoModelForCausalLM.from_pretrained(
    "Qwen/Qwen2.5-7B-Instruct", quantization_config=bnb, device_map="auto"
)
model.gradient_checkpointing_enable()
model.enable_input_require_grads()

lora = LoraConfig(
    r=16, lora_alpha=32, lora_dropout=0.05,
    target_modules="all-linear", task_type="CAUSAL_LM",
)
model = get_peft_model(model, lora)
model.print_trainable_parameters()   # harus << 1% dari total

from trl import SFTTrainer, SFTConfig
trainer = SFTTrainer(
    model=model,
    args=SFTConfig(output_dir="out/qwen-lora", per_device_train_batch_size=1,
                   gradient_accumulation_steps=16, num_train_epochs=2,
                   learning_rate=1e-4, bf16=True, logging_steps=10),
    train_dataset=dataset,
)
trainer.train()
model.save_pretrained("out/qwen-lora/adapter")
```

Gabung adapter (setelah evaluasi adapter lolos):

```python
from peft import PeftModel
base = AutoModelForCausalLM.from_pretrained("Qwen/Qwen2.5-7B-Instruct", torch_dtype=torch.bfloat16)
merged = PeftModel.from_pretrained(base, "out/qwen-lora/adapter").merge_and_unload()
merged.save_pretrained("out/qwen-lora-merged")
```

## Edge case (pitfalls)

- **Adapter tidak aktif**: `model.active_adapters` kosong atau `print_trainable_parameters()` 0 → config
  `task_type` salah / model belum dibungkus `get_peft_model`.
- **Gradien hilang dengan gradient checkpointing**: aktifkan `enable_input_require_grads()`; tanpa itu
  adapter tidak belajar meski loss turun.
- **QLoRA lalu merge**: bobot dasar 4-bit tidak bisa langsung di-merge; simpan adapter dan merge di
  atas bobot fp16/bf16, atau tetap pakai adapter saat inferensi.
- **OOM**: turunkan batch, naikkan akumulasi, `optim="paged_adamw_8bit"`; `r` lebih kecil jarang menolong
  banyak — yang paling menentukan adalah urutan, panjang konteks, dan optimizer.
- **`target_modules="all-linear"`** hanya linear; `lm_head`/embedding tidak masuk kecuali disebut. Cek
  daftar modul dengan `model.named_modules()`.
- **Kualitas turun**: naikkan `r`, tambah modul (gate/up/down), atau lebih banyak data; `lora_alpha=2*r`
  adalah titik awal, bukan aturan.
- **DoRA**: `use_dora=True` menambah memori dan waktu; jangan aktifkan bersamaan dengan `r` besar tanpa
  benchmark.
- **Ukuran adapter**: simpan hanya adapter (`save_pretrained`), jangan `save_pretrained` seluruh model
  dalam training.

## Guardrail

- Jangan melaporkan hasil kualitas tanpa evaluasi held-out dan tanpa menyebut basis model serta `r`.
- Jangan commit token HF atau data sensitif ke repo adapter.
- Cek lisensi basis model sebelum fine-tune dan sebelum mendistribusikan bobot gabungan.
- Simpan adapter per eksperimen; jangan menimpa adapter yang sudah lolos evaluasi.

## Kriteria selesai

- [ ] `print_trainable_parameters()` menunjukkan parameter trainable jauh di bawah 1%.
- [ ] Run menghasilkan adapter tersimpan dan satu evaluasi held-out tercatat.
- [ ] Ada perbandingan loss/metrik sebelum dan sesudah; tidak ada klaim tanpa angka.
- [ ] Keputusan merge/deploy dicatat (merge hanya setelah evaluasi lolos).

## Sumber

- https://pypi.org/project/peft (0.22.0, integrasi Transformers/Accelerate)
- https://huggingface.co/docs/peft/main/developer_guides/quantization.md (BitsAndBytesConfig, QLoRA)
- https://github.com/huggingface/peft/blob/main/docs/source/package_reference/lora.md (LoRA, merge)
- https://huggingface.co/docs/peft/en/developer_guides/lora (panduan LoRA)

## Referensi

- `references/lora-parameter-selection.md`, `references/loading-and-merging-adapters.md`
- `references/troubleshooting.md`, `references/peft-methods-comparison.md`
