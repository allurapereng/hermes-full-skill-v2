---
name: instructor
description: 'Use when output LLM terstruktur divalidasi Pydantic.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [mlops, instructor, structured-output, pydantic, llm, validation]
triggers:
  - instructor response_model
  - from_provider openai
  - structured output Pydantic
  - retry validation LLM
  - Partial streaming
dependencies:
  - python>=3.10
  - instructor>=1.18
  - pydantic>=2
metadata:
  hermes:
    category: mlops
---

# Instructor: Structured LLM Outputs

`instructor` memaksa output LLM mengikuti model Pydantic, memvalidasi, dan me-retry otomatis dengan
umpan balik error. Versi PyPI saat run: **1.18.0** (butuh Python ≥3.10). Repo pindah ke `567-labs/instructor`.

## When to use

- Ekstraksi data terstruktur dari teks bebas (nama, tanggal, angka, daftar item) dengan skema Pydantic.
- Butuh validasi otomatis + retry ketika model mengembalikan JSON salah atau field melanggar batas.
- Ingin satu antarmuka untuk beberapa provider (`openai/...`, `anthropic/...`, `google/...`, `ollama/...`).
- Streaming objek parsial (`Partial[Model]`) untuk UI real-time, atau batch ekstraksi.

Bukan untuk: agen multi-tool dengan observability/trace (pakai PydanticAI/LangGraph), optimasi prompt
otomatis (pakai DSPy), atau tugas yang tidak butuh skema (cukup panggilan API biasa).

## Langkah kerja

1. Pasang: `pip install instructor` (plus extra provider, mis. `instructor[anthropic]`, `instructor[openai]`).
2. Definisikan model Pydantic v2 (`BaseModel`, `Field`, `field_validator`).
3. Buat client: `client = instructor.from_provider("openai/<model>")` atau
   `instructor.from_openai(OpenAI())` / `instructor.from_anthropic(Anthropic())`.
4. Panggil `client.chat.completions.create(response_model=Model, messages=[...], max_retries=3)`.
   Untuk Anthropic messages API: `client.messages.create(...)` bila memakai client asli.
5. Tangani `ValidationError` setelah retry habis; untuk streaming pakai `response_model=Partial[Model]`,
   `stream=True`.
6. Simpan/validasi hasil; jangan percaya field tanpa cek bisnis (mis. email, rentang umur).
7. Verifikasi dengan 3 input: 1 valid, 1 butuh retry, 1 tidak bisa diekstrak (harus error jelas).

## Contoh

```python
import instructor
from pydantic import BaseModel, Field, EmailStr

class User(BaseModel):
    name: str = Field(description="Full name")
    age: int = Field(ge=0, le=120)
    email: EmailStr

# Satu antarmuka untuk banyak provider (nama model mengikuti katalog provider)
client = instructor.from_provider("openai/<model>")   # atau anthropic/..., google/..., ollama/...

user = client.chat.completions.create(
    response_model=User,
    messages=[{"role": "user", "content": "John Doe is 30. Email john@example.com"}],
    max_retries=3,
)
print(user.name, user.age, user.email)

# Streaming objek parsial
from instructor import Partial
for partial in client.chat.completions.create(
    response_model=Partial[User], stream=True,
    messages=[{"role": "user", "content": "Alice, 25, alice@example.com"}],
):
    print(partial)
```

## Error Handling

```python
from pydantic import ValidationError

try:
    user = client.chat.completions.create(
        model="...", response_model=User, messages=[...], max_retries=3,
    )
except ValidationError as e:
    print(f"Gagal setelah retry: {e}")     # jangan diam-diam lanjut dengan data setengah jadi
except Exception as e:
    print(f"API error: {e}")
```

## Edge case

- **Model tidak mendukung JSON/function calling** → pilih provider/mode yang mendukung; `instructor`
  bisa memakai tool-calling atau JSON mode tergantung provider.
- **Retry tidak membantu** → error karena skema terlalu kompleks; sederhanakan model, pecah jadi 2 tahap,
  atau tambah deskripsi `Field` yang jelas.
- **Field kosong/None** → tandai `Optional` bila memang boleh; jangan andalkan model mengisi semua field.
- **Angka/format tanggal** → gunakan tipe `date`/`Decimal` + validator, bukan string bebas.
- **Streaming** → objek parsial punya field `None` sampai selesai; validasi final setelah stream habis.
- **Biaya/latensi retry** → `max_retries=3` berarti hingga 3 panggilan tambahan; batasi untuk batch besar.

## Guardrail

- Jangan `except Exception: pass`; kegagalan validasi harus terlihat dan dicatat.
- Jangan gunakan hasil tanpa validasi bisnis tambahan untuk data sensitif (usia, email, harga).
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Untuk batch, catat jumlah sukses/gagal dan periksa sampel hasil, bukan hanya exit code.

## Kriteria selesai

- Tiga kasus uji berjalan: valid → objek benar; invalid → retry terjadi dan berhasil/error jelas;
  mustahil → `ValidationError` tertangkap.
- Skema dan provider/model tercatat; output cocok dengan tipe Pydantic.
- Untuk streaming, objek final sama dengan hasil non-streaming pada input yang sama.

## Comparison to Alternatives

| Fitur | Instructor | Manual JSON | LangChain | DSPy |
|---|---|---|---|---|
| Type safety | Ya | Tidak | Sebagian | Ya |
| Validasi otomatis | Ya | Tidak | Tidak | Terbatas |
| Retry otomatis | Ya | Tidak | Tidak | Ya |
| Streaming | Ya | Tidak | Ya | Tidak |
| Multi-provider | Ya | Manual | Ya | Ya |

Pilih DSPy untuk optimasi prompt, LangChain/PydanticAI untuk alur agen kompleks, manual untuk ekstraksi sekali jalan.

## Resources

- Docs: https://python.useinstructor.com
- GitHub: https://github.com/567-labs/instructor (dulu `jxnl/instructor`)
- Cookbook: https://python.useinstructor.com/examples

## Detail references

- `references/validation.md`, `references/providers.md`, `references/examples.md`,
  `references/core-concepts.md`, `references/common-patterns.md`, `references/advanced-features.md`,
  `references/best-practices.md`, `references/provider-configuration.md`

## Sumber (dibuka saat run)

- https://pypi.org/pypi/instructor/json (1.18.0, Python ≥3.10)
- https://github.com/jxnl/instructor (README: `from_provider`, retry, Partial, repo 567-labs)
- https://python.useinstructor.com
- https://ai.pydantic.dev (perbandingan PydanticAI)

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
