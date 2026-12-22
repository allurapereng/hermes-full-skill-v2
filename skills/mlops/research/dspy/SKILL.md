---
name: dspy
description: 'Use when building DSPy LM programs or optimizing prompts.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [dspy, llm, signatures, optimizers, gepa, prompt-optimization]
triggers:
  - "membangun pipeline LM modular dengan Signature"
  - "mengoptimalkan prompt dengan data (BootstrapFewShot/GEPA)"
  - "ingin evaluasi program LM yang terukur"
dependencies:
  - python 3.10+
  - dspy 3.5.1 (per 2026-12-21)
  - provider key (OpenAI/Anthropic/Gemini) atau LiteLLM extra
metadata:
  hermes:
    category: research
---

# DSPy: Declarative Language Model Programming

## When to use

- Builder pipeline LM bertahap (RAG, agent, classifier) yang ingin modular dan bisa diuji.
- Ingin mengganti prompt manual dengan Signature + optimizer berbasis data.
- Butuh evaluasi sistematis (metric, devset) sebelum/sesudah optimasi.
- Ingin membandingkan beberapa LM atau rute provider tanpa menulis ulang prompt.

Bukan untuk: templating prompt sekali jalan (cukup string/format), orkestrasi tool tanpa optimasi, atau pipeline non-LM (cukup Python biasa).

## Langkah kerja

1. Pasang: `pip install dspy` (3.5.1 per 2026-12-21; Python 3.10+). Untuk LiteLLM: `pip install "dspy[litellm]"`.
2. Konfigurasi LM: `lm = dspy.LM("openai/gpt-4o-mini")` lalu `dspy.configure(lm=lm)`.
3. Definisikan `dspy.Signature` (InputField/OutputField + docstring) dan modul (`dspy.Predict`, `dspy.ChainOfThought`).
4. Siapkan `devset` + metric Python yang mengembalikan bool/float.
5. Ukur baseline dengan `dspy.evaluate.Evaluate(...)`.
6. Optimasi: `dspy.BootstrapFewShot` atau `dspy.GEPA(metric=..., reflection_lm=..., auto="light")`, lalu eval ulang di devset yang sama.
7. Bandingkan skor sebelum/sesudah dan simpan program terkompilasi.

## Quick Start

### Basic Example: Question Answering

```python
import dspy

# Configure your language model (current API)
lm = dspy.LM("anthropic/claude-sonnet-4-5-20250929")
dspy.configure(lm=lm)

# Define a signature (input → output)
class QA(dspy.Signature):
    """Answer questions with short factual answers."""
    question = dspy.InputField()
    answer = dspy.OutputField(desc="often between 1 and 5 words")

# Create a module
qa = dspy.Predict(QA)

# Use it
response = qa(question="What is the capital of France?")
print(response.answer)  # "Paris"
```

### Chain of Thought Reasoning

```python
import dspy

lm = dspy.LM("anthropic/claude-sonnet-4-5-20250929")
dspy.configure(lm=lm)

# Use ChainOfThought for better reasoning
class MathProblem(dspy.Signature):
    """Solve math word problems."""
    problem = dspy.InputField()
    answer = dspy.OutputField(desc="numerical answer")

# ChainOfThought generates reasoning steps automatically
cot = dspy.ChainOfThought(MathProblem)

response = cot(problem="If John has 5 apples and gives 2 to Mary, how many does he have?")
print(response.rationale)  # Shows reasoning steps
print(response.answer)     # "3"
```

## LM Provider Configuration

### Anthropic Claude

```python
import dspy

lm = dspy.LM(
    model="anthropic/claude-sonnet-4-5-20250929",
    api_key="your-api-key",  # Or set ANTHROPIC_API_KEY env var
    max_tokens=1000,
    temperature=0.7,
)
dspy.configure(lm=lm)
```

### OpenAI

```python
lm = dspy.LM("openai/gpt-4o-mini", api_key="your-api-key", max_tokens=1000)
dspy.configure(lm=lm)
```

### Local Models (Ollama)

```python
lm = dspy.LM(
    "ollama_chat/llama3.1",
    api_base="http://localhost:11434",
)
dspy.configure(lm=lm)
```

### Multiple Models

```python
# Different models for different tasks
cheap_lm = dspy.LM("openai/gpt-4o-mini")
strong_lm = dspy.LM("anthropic/claude-sonnet-4-5-20250929")

# Use cheap model for retrieval, strong model for reasoning
with dspy.context(lm=cheap_lm):
    context = retriever(question)

with dspy.context(lm=strong_lm):
    answer = generator(context=context, question=question)
```

## Evaluation and Metrics

### Custom Metrics

```python
def exact_match(example, pred, trace=None):
    """Exact match metric."""
    return example.answer.lower() == pred.answer.lower()


def f1_score(example, pred, trace=None):
    """F1 score for text overlap."""
    pred_tokens = set(pred.answer.lower().split())
    gold_tokens = set(example.answer.lower().split())

    if not pred_tokens:
        return 0.0

    precision = len(pred_tokens & gold_tokens) / len(pred_tokens)
    recall = len(pred_tokens & gold_tokens) / len(gold_tokens)

    if precision + recall == 0:
        return 0.0

    return 2 * (precision * recall) / (precision + recall)
```

### Evaluation

```python
from dspy.evaluate import Evaluate

# Create evaluator
evaluator = Evaluate(
    devset=testset,
    metric=exact_match,
    num_threads=4,
    display_progress=True,
)

# Evaluate model
score = evaluator(qa)
print(f"Accuracy: {score}")

# Compare optimized vs unoptimized
score_before = evaluator(qa)
score_after = evaluator(optimized_qa)
print(f"Improvement: {score_after - score_before:.2%}")
```

### Optimizers (termasuk GEPA)

```python
# Few-shot klasik
fewshot = dspy.BootstrapFewShot(metric=exact_match, max_bootstrapped_demos=4)
compiled = fewshot.compile(qa)

# GEPA: optimizer reflektif (butuh reflection_lm)
optimizer = dspy.GEPA(
    metric=exact_match,
    reflection_lm=dspy.LM("openai/gpt-5.4"),
    auto="light",
    num_threads=2,
)
compiled_gepa = optimizer.compile(qa, trainset=trainset)
```

## Comparison to Other Approaches

| Feature | Manual Prompting | LangChain | DSPy |
|---------|-----------------|-----------|------|
| Prompt Engineering | Manual | Manual | Automatic |
| Optimization | Trial & error | None | Data-driven |
| Modularity | Low | Medium | High |
| Type Safety | No | Limited | Yes (Signatures) |
| Portability | Low | Medium | High |
| Learning Curve | Low | Medium | Medium-High |

**When to choose DSPy:**
- You have training data or can generate it
- You need systematic prompt improvement
- You're building complex multi-stage systems
- You want to optimize across different LMs

**When to choose alternatives:**
- Quick prototypes (manual prompting)
- Simple chains with existing tools (LangChain)
- Custom optimization logic needed

## Pitfalls

- **API lama `dspy.OpenAI`, `dspy.Claude`, `dspy.OllamaLocal`, `dspy.settings.configure`** sudah bukan jalur utama; gunakan `dspy.LM("<provider>/<model>")` + `dspy.configure(lm=...)`. Kode contoh lama akan error di 3.x.
- **Prefix provider menentukan auth**: `openai/…`, `anthropic/…`, `gemini/…`, `vertex:…`, `azure/<deployment>`; model tanpa prefix bisa salah rute.
- **GEPA butuh `reflection_lm` terpisah** dan `metric` yang bisa dipanggil pada example/pred; `auto="light"` mengorbankan kualitas untuk biaya.
- **Metric menerima (example, pred, trace=None)** — signature salah membuat evaluator error/lolos keliru.
- **Optimasi pada devset yang sama dengan evaluasi = bocor**; pakai trainset/devset/testset terpisah.
- **DSPy 3.x butuh Python 3.10+**; di 3.9 import gagal.
- **LiteLLM adalah extra opsional** (`dspy[litellm]`); tanpa itu hanya provider native yang jalan.
- **Biaya**: setiap compile/eval memanggil LM berkali-kali — catat jumlah panggilan sebelum menjalankan GEPA.

## Guardrail

- Jangan mengklaim peningkatan tanpa skor sebelum/sesudah pada devset yang sama.
- Jangan menaruh API key di kode; pakai env var (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`).
- Jangan mengoptimasi pada test set; sisihkan test set sejak awal.
- Simpan program hasil compile (pickle/JSON) beserta versi dspy dan nama model.

## Resources

- **Documentation**: https://dspy.ai
- **GitHub**: https://github.com/stanfordnlp/dspy
- **Discord**: https://discord.gg/XCGy2WDCQB
- **Paper**: "DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines"

## See Also

- `references/modules.md` - Detailed module guide (Predict, ChainOfThought, ReAct, ProgramOfThought)
- `references/optimizers.md` - Optimization algorithms (BootstrapFewShot, MIPRO, GEPA)
- `references/examples.md` - Real-world examples (RAG, agents, classifiers)
- `references/core-concepts.md` — Core Concepts
- `references/common-patterns.md` — Common Patterns
- `references/best-practices.md` — Best Practices

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Kriteria selesai

- [ ] `python -c "import dspy; print(dspy.__version__)"` mengeluarkan 3.5.x (atau versi yang dicatat).
- [ ] Satu Signature+modul berjalan dan mengembalikan field yang diminta.
- [ ] Skor baseline dan skor sesudah optimasi tercatat dengan devset yang sama.
- [ ] Program terkompilasi tersimpan; nama model + versi dspy tercatat.

## Sumber

- https://dspy.ai/current/getting-started/installation/ — `pip install dspy`, Python 3.10+, extra `dspy[litellm]`.
- https://raw.githubusercontent.com/stanfordnlp/dspy/main/docs/docs/learn/programming/language_models.md — `dspy.LM("openai/gpt-4o-mini")`, `dspy.configure(lm=lm)`, prefix provider.
- https://pypi.org/project/dspy — versi 3.5.1 (dicek 2026-12-21).
- https://dspy.ai/current/getting-started/gepa-optimization/ — `dspy.GEPA(metric=..., reflection_lm=..., auto="light", num_threads=2)`.
