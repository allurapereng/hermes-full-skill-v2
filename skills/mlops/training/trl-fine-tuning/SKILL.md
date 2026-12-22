---
name: trl-fine-tuning
description: 'Use when SFT, DPO, atau GRPO memakai pustaka TRL.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [training, trl, sft, dpo, grpo, rlhf]
triggers:
  - SFTTrainer
  - GRPOTrainer
  - DPOTrainer
  - reward_funcs
dependencies:
  - python>=3.10
  - trl>=1.20
  - transformers
  - datasets
  - peft
metadata:
  hermes:
    category: training
---

# TRL — SFT, DPO, GRPO, dan reward modeling

TRL menyediakan trainer pasca-latih di atas Transformers: SFT (instruction tuning), DPO (preferensi),
GRPO/RLOO (RL dengan reward function/model), dan reward model. Semua trainer menerima `model` berupa
string repo atau objek model, plus `args` berupa `*Config`.

## When to use

- Punya data prompt-completion dan ingin instruction tuning (SFT).
- Punya pasangan chosen/rejected dan ingin alignment tanpa reward model (DPO).
- Punya reward function yang bisa dievaluasi (jawaban benar/salah, format, panjang) untuk GRPO.
- Perlu pipeline RLHF lengkap: latih reward model lalu optimasi policy dengan RLOO.

Bukan untuk: pretraining dari nol (pakai `torchtitan`/FSDP), fine-tune LoRA tanpa RL (pakai `peft`
atau `unsloth`), atau konfigurasi YAML tanpa kode (pakai `axolotl`).

## Langkah kerja

1. Pasang dan cek versi: `pip install "trl>=1.20" transformers datasets peft accelerate`
   lalu `python3 -c "import trl; print(trl.__version__)"` (1.20.0 pada 2026-12-21).
2. Pilih metode berdasarkan data:
   - **SFT** — data `{"messages": [...]}` atau prompt/completion; `SFTTrainer` + `SFTConfig`.
   - **DPO** — kolom `prompt`, `chosen`, `rejected`; `DPOTrainer` + `DPOConfig`.
   - **GRPO** — dataset prompt saja + `reward_funcs`; `GRPOTrainer` + `GRPOConfig`.
   - **Reward model** — pasangan chosen/rejected; `RewardTrainer` + `RewardConfig`.
   - **RLOO** — reward model sudah ada; `RLOOTrainer` + `RLOOConfig`. PPO sudah dihapus di TRL 1.x.
3. Format data dengan chat template yang sama seperti saat inferensi:
   `tokenizer.apply_chat_template(..., tokenize=False)`; cek satu contoh sebelum latih.
4. Mulai kecil: model 0.5B–1.5B, 50–200 baris, 1 epoch, `per_device_train_batch_size=1`,
   `gradient_accumulation_steps=8`, `bf16=True`, `report_to="none"`. Pastikan loss turun.
5. Untuk model ≥7B: aktifkan LoRA/QLoRA (`peft_config=LoraConfig(...)`) dan gradient checkpointing;
   `SFTConfig.max_length` membatasi token per contoh (bukan `max_seq_length` versi lama).
6. Evaluasi pada held-out dan bandingkan dengan sebelum latih; simpan adapter (`save_pretrained`).
7. Untuk GRPO: tulis `reward_funcs` yang menerima `completions`/`prompts` (dan kolom dataset) lalu
   kembalikan daftar float; uji fungsi reward terpisah sebelum masuk trainer.

## Contoh

```python
# SFT
from datasets import load_dataset
from trl import SFTTrainer, SFTConfig

ds = load_dataset("trl-lib/Capybara", split="train").select(range(500))
trainer = SFTTrainer(
    model="Qwen/Qwen2.5-0.5B-Instruct",
    args=SFTConfig(output_dir="out/sft", per_device_train_batch_size=1,
                   gradient_accumulation_steps=8, num_train_epochs=1,
                   learning_rate=1e-4, bf16=True, max_length=1024,
                   report_to="none"),
    train_dataset=ds,
)
trainer.train()
trainer.save_model("out/sft/final")
```

```python
# DPO
from trl import DPOTrainer, DPOConfig

trainer = DPOTrainer(
    model="Qwen/Qwen2.5-0.5B-Instruct",
    args=DPOConfig(output_dir="out/dpo", beta=0.1, per_device_train_batch_size=1,
                   gradient_accumulation_steps=8, bf16=True, report_to="none"),
    train_dataset=pref_ds,          # kolom prompt / chosen / rejected
)
trainer.train()
```

```python
# GRPO dengan reward function
from trl import GRPOTrainer, GRPOConfig

def reward_format(completions, **kwargs):
    return [1.0 if c.strip().endswith(".") else 0.0 for c in completions]

trainer = GRPOTrainer(
    model="Qwen/Qwen2.5-0.5B-Instruct",
    args=GRPOConfig(output_dir="out/grpo", num_generations=4, bf16=True, report_to="none"),
    reward_funcs=[reward_format],
    train_dataset=prompt_ds,
)
trainer.train()
```

## Pitfalls

- **API berubah cepat**: TRL 1.x menghapus PPO; SFT lama memakai `max_seq_length` → sekarang
  `max_length` di `SFTConfig`; `tokenizer`/`processing_class` di trainer. Baca changelog sebelum
  menyalin snippet lama.
- **Chat template tidak cocok**: data mentah dilatih tanpa template padahal inferensi memakai
  template → model tampak "bodoh". Cetak satu baris hasil `apply_chat_template` dan periksa.
- **OOM**: DPO menyimpan model referensi (2× memori); turunkan `per_device_train_batch_size`,
  `max_length` (mis. 512), pakai `gradient_checkpointing=True`, LoRA, atau `optim="paged_adamw_8bit"`.
- **GRPO reward semua sama**: advantage nol dan loss tidak bergerak. Uji `reward_funcs` pada
  beberapa completion nyata; pastikan ada variasi.
- **`beta` di DPO**: 0.1 default; naikkan (0.5) untuk lebih konservatif, turunkan (0.01) untuk
  alignment lebih agresif. Jangan disetel tanpa metrik held-out.
- **Dataset kosong setelah filter**: `load_dataset(...).filter(...)` bisa menghasilkan 0 baris;
  cetak `len(ds)` sebelum `trainer.train()`.
- **Generasi lambat di GRPO**: butuh `num_generations` × prompt; mulai 2–4, batch kecil, dan
  pertimbangkan `use_vllm=True` bila vLLM tersedia.
- **Checkpoint memakan disk**: `save_strategy` default per epoch; model 7B LoRA tetap besar bila
  trainer menyimpan optimizer state. Batasi `save_total_limit`.

## Verifikasi

- `trainer.train()` selesai dengan `train_loss` tercetak dan tidakNaN.
- Satu contoh data dicetak setelah `apply_chat_template`; jumlah token < `max_length`.
- Evaluasi held-out: bandingkan 10 prompt sebelum/sesudah; catat minimal satu metrik.
- Kasus salah: model path tidak ada harus gagal cepat; dataset tanpa kolom `chosen`/`rejected`
  untuk DPO harus error jelas, bukan latih kosong.

## Kriteria selesai

- [ ] Versi TRL, model dasar, dan metode tercatat.
- [ ] Data contoh sudah dicek (format + panjang token).
- [ ] Loss turun atau dihentikan dengan alasan; evaluasi held-out ada.
- [ ] Adapter/model tersimpan; ukuran dan lokasi dicatat.

## Sumber

- https://huggingface.co/docs/trl/en/sft_trainer — `SFTTrainer`/`SFTConfig` (halaman versi 1.20.0).
- https://huggingface.co/docs/trl/grpo_trainer — `GRPOTrainer`, `reward_funcs`, `trl.rewards`.
- https://pypi.org/project/trl — versi 1.20.0 (dibuka 2026-12-21).
- https://github.com/huggingface/trl/blob/v1.5.1/trl/trainer/sft_config.py — definisi `SFTConfig`.

## Referensi

- `references/sft-training.md`, `references/dpo-variants.md`, `references/reward-modeling.md`
- `references/online-rl.md`, `references/grpo-training.md`, `references/common-workflows.md`
- `templates/basic_grpo_training.py`
