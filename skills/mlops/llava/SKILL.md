---
name: llava
description: 'Use when running LLaVA vision-language inference.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [llava, vlm, vision-language, vqa, captioning, multimodal]
triggers:
  - "bertanya jawab tentang isi gambar (VQA)"
  - "captioning atau deskripsi gambar dengan model lokal"
  - "butuh CLI atau Gradio LLaVA untuk multi-turn"
dependencies:
  - python 3.10+, torch, transformers
  - GPU NVIDIA (VRAM 14 GB untuk 7B fp16; 4-bit ~4 GB)
  - bitsandbytes untuk load_4bit/load_8bit
metadata:
  hermes:
    category: mlops
---

# LLaVA - Large Language and Vision Assistant

Open-source vision-language model for conversational image understanding.
Repo: `haotian-liu/LLaVA` (25k+ stars per 2026-12-21, Apache-2.0), paper arXiv:2304.08485.

## When to use LLaVA

**Use when:**
- Building vision-language chatbots
- Visual question answering (VQA)
- Image description and captioning
- Multi-turn image conversations
- Visual instruction following
- Document understanding with images

**Metrics**:
- **25,000+ GitHub stars**
- GPT-4V level capabilities (targeted)
- Apache 2.0 License
- Multiple model sizes (7B-34B params)

**Use alternatives instead**:
- **GPT-4V**: Highest quality, API-based
- **CLIP**: Simple zero-shot classification
- **BLIP-2**: Better for captioning only
- **Flamingo**: Research, not open-source

Bukan untuk: klasifikasi zero-shot ringan (`mlops/clip`), captioning satu arah saja (BLIP-2), atau serving GPU teroptimasi (`mlops/inference/serving-llms-vllm`).

## Langkah kerja

1. Siapkan GPU dan cek VRAM (`nvidia-smi`); model 7B fp16 butuh ~14 GB, 4-bit ~4 GB.
2. Clone repo LLaVA dan pasang dependensinya (lihat README); untuk varian `-hf` pakai `transformers` + `trust_remote_code=True`.
3. Pilih model dari tabel (mulai 7B) dan cocokkan dengan repo: `liuhaotian/llava-v1.5-7b` atau `llava-hf/llava-v1.6-34b-hf`.
4. Jalankan CLI satu gambar dengan `python -m llava.serve.cli --model-path … --image-file … --query …`.
5. Untuk multi-turn, jalankan CLI tanpa `--query` lalu ketik pertanyaan berurutan; untuk UI pakai `llava.serve.gradio_web_server`.
6. Cek jawaban terhadap gambar (bukan hanya lancar); catat model, quantisasi, dan VRAM terpakai.

## Available models

| Model | Parameters | VRAM | Quality |
|-------|------------|------|---------|
| LLaVA-v1.5-7B | 7B | ~14 GB | Good |
| LLaVA-v1.5-13B | 13B | ~28 GB | Better |
| LLaVA-v1.6-34B | 34B | ~70 GB | Best |

```python
# Load different models
model_7b = "liuhaotian/llava-v1.5-7b"
model_13b = "liuhaotian/llava-v1.5-13b"
model_34b = "liuhaotian/llava-v1.6-34b"

# 4-bit quantization for lower VRAM
load_4bit = True  # Reduces VRAM by ~4×
```

Catatan: LLaVA-v1.6-34B di HF card memakai base LLM `NousResearch/Nous-Hermes-2-Yi-34B` dan dirilis Des 2023; ada juga varian
`llava-hf/llava-v1.6-34b-hf` untuk `transformers` (tanpa kode repo LLaVA).

## CLI usage

```bash
# Single image query
python -m llava.serve.cli \
    --model-path liuhaotian/llava-v1.5-7b \
    --image-file image.jpg \
    --query "What is in this image?"

# Multi-turn conversation
python -m llava.serve.cli \
    --model-path liuhaotian/llava-v1.5-7b \
    --image-file image.jpg
# Then type questions interactively
```

Argumen CLI ada di `llava/serve/cli.py` (mis. `--load-4bit`, `--load-8bit`, `--temperature`, `--max-new-tokens`, `--conv-mode`).

## Web UI (Gradio)

```bash
# Launch Gradio interface
python -m llava.serve.gradio_web_server \
    --model-path liuhaotian/llava-v1.5-7b \
    --load-4bit  # Optional: reduce VRAM

# Access at http://localhost:7860
```

## Multi-turn conversations

```python
# Initialize conversation
conv = conv_templates["llava_v1"].copy()

# Turn 1
conv.append_message(conv.roles[0], DEFAULT_IMAGE_TOKEN + "\nWhat is in this image?")
conv.append_message(conv.roles[1], None)
response1 = generate(conv, model, image)  # "A dog playing in a park"

# Turn 2
conv.messages[-1][1] = response1  # Add previous response
conv.append_message(conv.roles[0], "What breed is the dog?")
conv.append_message(conv.roles[1], None)
response2 = generate(conv, model, image)  # "Golden Retriever"

# Turn 3
conv.messages[-1][1] = response2
conv.append_message(conv.roles[0], "What time of day is it?")
conv.append_message(conv.roles[1], None)
response3 = generate(conv, model, image)
```

## Common tasks

### Image captioning

```python
question = "Describe this image in detail."
response = ask(model, image, question)
```

### Visual question answering

```python
question = "How many people are in the image?"
response = ask(model, image, question)
```

### Object detection (textual)

```python
question = "List all the objects you can see in this image."
response = ask(model, image, question)
```

### Scene understanding

```python
question = "What is happening in this scene?"
response = ask(model, image, question)
```

### Document understanding

```python
question = "What is the main topic of this document?"
response = ask(model, document_image, question)
```

## Training custom model

```bash
# Stage 1: Feature alignment (558K image-caption pairs)
bash scripts/v1_5/pretrain.sh

# Stage 2: Visual instruction tuning (150K instruction data)
bash scripts/v1_5/finetune.sh
```

## Quantization (reduce VRAM)

```python
# 4-bit quantization
tokenizer, model, image_processor, context_len = load_pretrained_model(
    model_path="liuhaotian/llava-v1.5-13b",
    model_base=None,
    model_name=get_model_name_from_path("liuhaotian/llava-v1.5-13b"),
    load_4bit=True  # Reduces VRAM ~4×
)

# 8-bit quantization
load_8bit=True  # Reduces VRAM ~2×
```

## Best practices

1. **Start with 7B model** - Good quality, manageable VRAM
2. **Use 4-bit quantization** - Reduces VRAM significantly
3. **GPU required** - CPU inference extremely slow
4. **Clear prompts** - Specific questions get better answers
5. **Multi-turn conversations** - Maintain conversation context
6. **Temperature 0.2-0.7** - Balance creativity/consistency
7. **max_new_tokens 512-1024** - For detailed responses
8. **Batch processing** - Process multiple images sequentially

## Performance

| Model | VRAM (FP16) | VRAM (4-bit) | Speed (tokens/s) |
|-------|-------------|--------------|------------------|
| 7B | ~14 GB | ~4 GB | ~20 |
| 13B | ~28 GB | ~8 GB | ~12 |
| 34B | ~70 GB | ~18 GB | ~5 |

*On A100 GPU*

## Benchmarks

LLaVA achieves competitive scores on:
- **VQAv2**: 78.5%
- **GQA**: 62.0%
- **MM-Vet**: 35.4%
- **MMBench**: 64.3%

## Limitations

1. **Hallucinations** - May describe things not in image
2. **Spatial reasoning** - Struggles with precise locations
3. **Small text** - Difficulty reading fine print
4. **Object counting** - Imprecise for many objects
5. **VRAM requirements** - Need powerful GPU
6. **Inference speed** - Slower than CLIP

## Pitfalls

- **`--load-4bit`/`--load-8bit` butuh `bitsandbytes` dan GPU**; gagal import = jalan di fp16 (VRAM penuh).
- **34B butuh ~70 GB fp16** — tidak muat di satu A100 40GB; pakai 4-bit atau multi-GPU.
- **`llava-v1.6-34b` di repo memakai base Yi-34B**, sedangkan `llava-hf/llava-v1.6-34b-hf` memakai arsitektur HF; jangan menukar `--model-path` antar jalur.
- **`DEFAULT_IMAGE_TOKEN` harus ada** di prompt untuk repo LLaVA; varian HF memakai chat template dengan image token sendiri.
- **`conv_templates["llava_v1"]`** hanya ada di repo LLaVA; `transformers` tidak punya.
- **Konteks gambar berulang di multi-turn** bisa membengkak; satu gambar + banyak pertanyaan masih memakan token.
- **Jawaban mengklaim objek yang tidak ada** — cek manual untuk klaim penting; jangan jadikan satu-satunya sumber.
- **CPU inference sangat lambat**; jangan mengukur kualitas dengan timeout yang memotong jawaban.

## Guardrail

- Jangan mengklaim akurasi benchmark tanpa menyebut model, quantisasi, dan dataset.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Setiap jawaban "berapa banyak" atau "di mana" diverifikasi manual untuk kasus penting.
- Jangan menganggap keluaran model sebagai kebenaran untuk dokumen resmi.

## Integration with frameworks

### LangChain

```python
from langchain.llms.base import LLM

class LLaVALLM(LLM):
    def _call(self, prompt, stop=None):
        # Custom LLaVA inference
        return response

llm = LLaVALLM()
```

### Gradio App

```python
import gradio as gr

def chat(image, text, history):
    response = ask_llava(model, image, text)
    return response

demo = gr.ChatInterface(
    chat,
    additional_inputs=[gr.Image(type="pil")],
    title="LLaVA Chat"
)
demo.launch()
```

## Resources

- **GitHub**: https://github.com/haotian-liu/LLaVA
- **Paper**: https://arxiv.org/abs/2304.08485
- **Demo**: https://llava.hliu.cc
- **Models**: https://huggingface.co/liuhaotian
- **License**: Apache 2.0

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Kriteria selesai

- [ ] `nvidia-smi` menunjukkan VRAM cukup untuk model+quantisasi yang dipilih.
- [ ] Satu gambar menghasilkan jawaban CLI yang relevan (bukan kosong/error).
- [ ] Multi-turn mempertahankan konteks gambar pada giliran kedua.
- [ ] Model, quantisasi, dan VRAM tercatat di laporan.

## Sumber

- https://github.com/haotian-liu/LLaVA — repo resmi (25k+ stars), Model Zoo, skrip `scripts/v1_5/*`.
- https://github.com/haotian-liu/LLaVA/blob/main/llava/serve/cli.py — argumen CLI (`--load-4bit`, `--query`, dsb).
- https://huggingface.co/liuhaotian/llava-v1.6-34b — model card: base `Nous-Hermes-2-Yi-34B`, Des 2023.
- https://huggingface.co/llava-hf/llava-v1.6-34b-hf — varian Hugging Face untuk `transformers`.

## Detail references
- `references/training.md` — berkas pendukung skill ini
- `references/quick-start.md` — Quick start
