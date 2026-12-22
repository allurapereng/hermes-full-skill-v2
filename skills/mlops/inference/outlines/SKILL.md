---
name: outlines
description: 'Use when output LLM harus valid JSON atau Pydantic.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, inference, structured-output, pydantic, grammar]
triggers:
  - from_transformers
  - outlines.generate
  - "output_type"
  - model_validate_json
dependencies:
  - python>=3.10
  - outlines>=1.3
  - pydantic
metadata:
  hermes:
    category: inference
---

# Outlines — constrained decoding: JSON, regex, Pydantic

Outlines memaksa token yang dihasilkan mengikuti grammar/skema, sehingga output model lokal
(Transformers, llama.cpp, vLLM) valid tanpa retry. Ini bukan prompt engineering: invalid token
dibuang saat sampling.

## When to use

- Output harus JSON valid yang cocok dengan `BaseModel` Pydantic atau JSON Schema.
- Model lokal (Transformers/llama.cpp/vLLM) dan tidak boleh ada loop validasi-retry.
- Butuh constraint ketat: pilihan `Literal[...]`, regex, atau skema function-calling.
- Butuh lebih cepat dari pendekatan "generate lalu validasi" (Outlines mengklaim 1.2–2×).

Bukan untuk: memanggil API tertutup yang sudah punya function-calling/JSON mode (`instructor`
atau SDK provider), fine-tuning (pakai `peft`/`trl-fine-tuning`), atau serving throughput tinggi
(pakai `serving-llms-vllm` dan aktifkan backend terstruktur di sana).

## API v1 (penting)

Outlines 1.x menghapus helper pra-1.0 (`outlines.models.transformers(...)`,
`outlines.generate.json/choice/regex/...`). Pola sekarang:

```python
model = outlines.from_transformers(llm, tokenizer)   # atau from_vllm, from_llamacpp, from_openai
result = model(prompt, OutputType)                   # OutputType: BaseModel, Literal, regex str, JSON schema
```

Model yang dipanggil langsung mengembalikan **string JSON** untuk tipe Pydantic/skema; parse dengan
`YourModel.model_validate_json(result)`. `Literal[...]` mengembalikan string pilihan.

## Langkah kerja

1. Pasang: `pip install outlines` (1.3.3 pada 2026-12-21) + backend:
   `pip install transformers` (HF), `llama-cpp-python`, atau `vllm`.
2. Muat model + tokenizer, lalu bungkus: `outlines.from_transformers(llm, tok)`.
3. Tentukan tipe output: `BaseModel` Pydantic, `Literal["a","b"]`, regex string, atau dict JSON schema.
4. Panggil `model(prompt, OutputType, max_new_tokens=...)`. Untuk Pydantic, hasilnya string JSON.
5. Validasi: `obj = T.model_validate_json(result)`; jangan pernah `json.loads` tanpa validasi tipe.
6. Uji kasus negatif: prompt yang mustahil dipenuhi skema harus menghasilkan output valid tapi
   kosong/berisi default, bukan JSON rusak. Tambahkan aturan bisnis setelah parse.
7. Untuk batch, panggil berulang atau pakai backend vLLM; automaton di-cache per tipe output.

## Contoh

```python
import outlines
from typing import Literal
from transformers import AutoModelForCausalLM, AutoTokenizer

name = "microsoft/Phi-3-mini-4k-instruct"
model = outlines.from_transformers(
    AutoModelForCausalLM.from_pretrained(name, device_map="auto"),
    AutoTokenizer.from_pretrained(name),
)

print(model("Sentiment of 'This product is amazing!': ",
            Literal["positive", "negative", "neutral"]))
```

```python
from pydantic import BaseModel
import outlines

class User(BaseModel):
    name: str
    age: int
    email: str

result = model("Extract user: John Doe, 30 years old, john@example.com", User, max_new_tokens=200)
user = User.model_validate_json(result)      # dijamin sesuai skema
print(user.name, user.age, user.email)
```

Regex / pilihan:

```python
print(model("Kode produk (format AB-1234): ", r"[A-Z]{2}-\d{4}"))
```

## Pitfalls

- **`outlines.generate` tidak ada lagi**: contoh lama di blog/StackOverflow memakai
  `outlines.generate.json(model, Schema)`. Di 1.x itu `AttributeError`; pakai `model(prompt, Schema)`.
- **Hasil Pydantic adalah string**: `model(prompt, User)` mengembalikan `str` JSON, bukan objek.
  Lupa `model_validate_json` → error `'str' object has no attribute ...`.
- **Model terlalu kecil**: grammar membatasi bentuk, bukan kebenaran isi. Model 0.5B bisa
  menghasilkan JSON valid berisi halusinasi; uji isi pada held-out.
- **Tokenizer aneh**: backend `from_transformers` butuh tokenizer yang punya `vocab`/`convert_ids_to_tokens`;
  model dengan tokenizer custom bisa gagal membangun FSM. Coba backend vLLM/llama.cpp.
- **`max_new_tokens` terlalu kecil**: output terpotong dan JSON tidak lengkap. Petakan panjang
  skema ke batas yang cukup; cek `finish_reason`.
- **Tidak ada retry otomatis**: berbeda dari Instructor, Outlines tidak mengulang saat skema
  mustahil. Tangani kasus kosong di logika aplikasi.
- **Regex terlalu umum**: `.*` membuat constraint tak berguna; tulis pola yang membatasi panjang.
- **Backend berbeda, perilaku beda**: `from_transformers` vs `from_vllm` punya dukungan constraint
  berbeda (mis. skema kompleks). Uji skema Anda di backend yang akan dipakai.

## Verifikasi

- Satu prompt menghasilkan JSON yang lolos `Model.model_validate_json` 20× berturut-turut.
- Satu kasus salah: prompt di luar domain tetap menghasilkan JSON valid (tidak ada `JSONDecodeError`),
  dan isinya ditandai tidak dapat dipercaya.
- `python3 -c "import outlines; print(outlines.__version__)"` tercatat.
- Waktu generate dibandingkan dengan tanpa Outlines pada prompt sama (catat angka, bukan klaim).

## Kriteria selesai

- [ ] Versi outlines + backend dicatat.
- [ ] Contoh Pydantic berjalan end-to-end dan tervalidasi.
- [ ] Kasus negatif diuji; tidak ada retry loop yang tersembunyi.
- [ ] Tidak memakai API pra-1.0.

## Sumber

- https://dottxt-ai.github.io/outlines/main/features/models/transformers — `outlines.from_transformers(llm, tokenizer)`.
- https://dottxt-ai.github.io/outlines/reference/generation/json — Pydantic/function sebagai tipe output.
- https://pypi.org/project/outlines — versi 1.3.3 (dibuka 2026-12-21).
- https://dottxt-ai.github.io/outlines/latest/features/core/generator — API generator v1.

## Referensi

- `references/core-concepts.md`, `references/json_generation.md`, `references/common-patterns.md`
- `references/backends.md`, `references/backend-configuration.md`, `references/examples.md`
- `references/best-practices.md`
