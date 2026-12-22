---
name: unsloth
description: 'Use when fine-tuning LLMs 2x faster with Unsloth.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, training, lora, qlora, unsloth]
triggers:
  - unsloth
  - FastLanguageModel
  - QLoRA fine-tune
  - 2x faster fine-tuning
dependencies:
  - python>=3.10
  - unsloth
  - trl
  - peft
  - bitsandbytes
metadata:
  hermes:
    category: training
---

# Unsloth — LoRA/QLoRA cepat, VRAM hemat

Unsloth menambal kernel attention/MLP dan memakai patched trainer dari TRL supaya
LoRA/QLoRA 2–5× lebih cepat dengan VRAM lebih kecil. Semua lewat `FastLanguageModel`;
tidak ada arsitektur baru yang perlu ditulis.

## When to use

- Fine-tune 7B–70B di GPU tunggal (T4 16GB, A100, RTX) dengan LoRA/QLoRA.
- Butuh iterasi cepat di dataset instruksi format chat (Alpaca, ShareGPT, OpenAI messages).
- Melatih DPO/GRPO/ORPO dengan TRL + Unsloth sebagai backend.
- Menyiapkan adapter untuk di-export ke vLLM/Ollama setelah training.

Bukan untuk: training model 70B+ multi-node tanpa Unsloth (pakai `pytorch-fsdp` atau `torchtitan`),
serving produksi (pakai `serving-llms-vllm`), atau training tanpa GPU sama sekali.

## Langkah kerja

1. Cek GPU dan pasang: `pip install unsloth trl peft bitsandbytes accelerate` (versi CUDA harus cocok dengan `torch`).
2. Muat model: `FastLanguageModel.from_pretrained(name, max_seq_length=2048, load_in_4bit=True)`.
3. Pasang adapter: `get_peft_model(model, r=16, lora_alpha=32, use_gradient_checkpointing="unsloth")`.
4. Siapkan dataset chat; normalisasi ShareGPT lewat `standardize_sharegpt` bila perlu.
5. Latih dengan `SFTTrainer` — `per_device_train_batch_size=2`, `gradient_accumulation_steps=4`,
   `learning_rate=2e-4`, `num_train_epochs=1..3`, `optim="adamw_8bit"`, `lr_scheduler_type="linear"`.
6. Simpan: `model.save_pretrained("lora")` + `tokenizer.save_pretrained("lora")`, atau
   `save_pretrained_merged("out", tokenizer, save_method="merged_16bit")` untuk model gabungan.
7. Uji 2–3 prompt dari data validasi sebelum menyebut selesai.

## Contoh

```python
from unsloth import FastLanguageModel
from trl import SFTTrainer, SFTConfig
from datasets import load_dataset

model, tok = FastLanguageModel.from_pretrained(
    "unsloth/Llama-3.2-1B-Instruct-unsloth-bnb-4bit",
    max_seq_length=2048, load_in_4bit=True, dtype=None)

model = FastLanguageModel.get_peft_model(
    model, r=16, lora_alpha=32,
    target_modules=["q_proj","k_proj","v_proj","o_proj",
                    "gate_proj","up_proj","down_proj"],
    use_gradient_checkpointing="unsloth", random_state=3407)

ds = load_dataset("json", data_files="data.jsonl", split="train")

tr = SFTTrainer(
    model=model, tokenizer=tok, train_dataset=ds,
    args=SFTConfig(output_dir="out", num_train_epochs=2,
                   per_device_train_batch_size=2, gradient_accumulation_steps=4,
                   learning_rate=2e-4, optim="adamw_8bit", max_seq_length=2048))
tr.train()
```

Bila loss turun tapi jawaban tidak mengikuti gaya data, prompt user ikut dihitung sebagai loss.
Pakai `train_on_responses_only` (versi TRL yang mendukung) atau masking manual pada label.

## Edge case

- **OOM saat start**: lupa `load_in_4bit=True`, `max_seq_length` terlalu besar, atau batch > 2.
  Turunkan batch, naikkan `gradient_accumulation_steps`.
- **OOM saat step pertama**: aktifkan `use_gradient_checkpointing="unsloth"`; jangan pakai
  `gradient_checkpointing=True` biasa (lebih lambat di Unsloth).
- **`dtype` salah**: Ampere+ pakai `torch.bfloat16`, T4 hanya fp16; `dtype=None` memilih otomatis.
- **Dataset ShareGPT**: `conversations` berisi `{from,value}`, bukan `{role,content}` —
  panggil `standardize_sharegpt(ds)` lebih dulu.
- **Versi `trl` beda**: `SFTTrainer` pindah argumen ke `SFTConfig` (TRL >=0.12); error
  `unexpected keyword 'max_seq_length'` berarti argumen harus masuk config.
- **`unsloth` + vLLM**: jangan import keduanya di proses yang sama; export dulu lalu serve terpisah.

## Guardrail

- Jangan klaim "2× lebih cepat" tanpa angka: catat waktu wall-clock dan VRAM puncak sebelum–sesudah.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan paksa `r` > 64 pada dataset < 1.000 baris — overfit, bukan kualitas.
- Bila loss NaN: turunkan `learning_rate` ke 1e-4 atau ganti `optim="adamw_torch"` dulu.

## Kriteria selesai

- [ ] `trainer.train()` selesai tanpa OOM dan loss turun (bukan NaN).
- [ ] Adapter tersimpan dan bisa dimuat ulang (`PeftModel.from_pretrained`).
- [ ] Dua prompt uji menjawab mengikuti gaya data latih.
- [ ] Waktu/VRAM tercatat sebelum–sesudah di log.

## Sumber

- https://docs.unsloth.ai/get-started/fine-tuning-llms-guide
- https://docs.unsloth.ai/get-started/fine-tuning-llms-guide/lora-hyperparameters-guide
- https://huggingface.co/blog/unsloth-trl
- https://book.st-hakky.com/en/data-science/unsloth-t4-oom-troubleshooting

Referensi lokal: `references/index.md`, `references/llms-txt.md`, `references/llms-full.md`.
