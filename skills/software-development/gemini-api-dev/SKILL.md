---
name: gemini-api-dev
description: "Build apps on the Gemini API with SDKs."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [gemini, google-genai, llm, function-calling, api]
triggers:
  - memanggil model Gemini lewat google-genai (Python/JS/Go/Java) atau REST
  - butuh streaming, structured output, function calling, atau vision pada Gemini API
  - memilih model Gemini/Gemma dan mendiagnosis error kuota atau respons kosong
dependencies:
  - GEMINI_API_KEY dari Google AI Studio di environment
  - google-genai (Python/JS/Go/Java) versi terbaru
  - Untuk model preview: akses yang sesuai di akun Google
metadata:
  hermes:
    category: software-development
    tags: [gemini, google-genai, llm]
    related_skills: [claude-api, documentation-lookup]
---

# Gemini API Dev — SDK google-genai dan REST

SDK resmi saat ini: Python `google-genai`, JS/TS `@google/genai`, Go
`google.golang.org/genai`, Java `com.google.genai:google-genai`. Kunci disimpan
di `GEMINI_API_KEY`; client akan membacanya otomatis.

## When to use

- Membangun aplikasi yang memanggil model Gemini: teks, multimodal (gambar/audio/PDF), atau tool/function calling.
- Butuh streaming, JSON terstruktur (`response_schema`), system instruction, atau pengaturan thinking budget.
- Mendaftar model yang tersedia atau memindahkan kode antar-SDK (Python ↔ TS ↔ Go ↔ Java).
- Mendiagnosis kegagalan API: 429 kuota, safety block, model tidak ditemukan, atau API key tidak valid.

**Bukan untuk:** model lokal/Ollama (pakai `local-llm-provider-setup`); model Claude (pakai `claude-api`);
prompt engineering umum tanpa panggilan API; mengakses API dengan kunci yang bukan milikmu.

## Alur kerja

1. Pasang SDK dan set `GEMINI_API_KEY` (jangan hardcode).
2. Daftar model untuk memastikan ID valid: `client.models.list()` atau REST `GET /v1beta/models`.
3. Panggil `client.models.generate_content(model=..., contents=...)`; baca `response.text`.
4. Naikkan fitur sesuai kebutuhan: `config={"system_instruction": ..., "temperature": ...}`, streaming `generate_content_stream`, `response_mime_type="application/json"` + `response_schema`.
5. Multimodal: unggah file dengan Files API (`client.files.upload`) atau kirim `types.Part.from_bytes`.
6. Periksa `response` — bila diblokir, `text` bisa kosong dan ada `prompt_feedback`; tangani tanpa crash.
7. Untuk latensi/kuota: cache, batasi output token, retry 429 dengan backoff.

## Contoh SDK

```python
# Python — google-genai
from google import genai
from google.genai import types

client = genai.Client()                     # membaca GEMINI_API_KEY
resp = client.models.generate_content(
    model="gemini-3.5-flash",
    contents="Jelaskan komputasi kuantum dalam 3 poin",
    config=types.GenerateContentConfig(
        system_instruction="Jawab ringkas, bahasa Indonesia.",
        temperature=0.7,
        max_output_tokens=512,
    ),
)
print(resp.text)
```

```python
# Streaming + JSON terstruktur
stream = client.models.generate_content_stream(
    model="gemini-3.5-flash", contents="Tulis ringkasan bertahap"
)
for chunk in stream:
    print(chunk.text, end="")

resp = client.models.generate_content(
    model="gemini-3.5-flash",
    contents="Klasifikasikan sentimen: 'produk ini bagus'",
    config={
        "response_mime_type": "application/json",
        "response_schema": {"type": "object",
                             "properties": {"sentimen": {"type": "string", "enum": ["positif", "negatif", "netral"]}},
                             "required": ["sentimen"]},
    },
)
print(resp.parsed)   # dict sesuai schema (bila SDK mendukung)
```

```python
# Function calling (deklarasi tool)
from google.genai import types

def get_weather(city: str) -> str:
    return f"28C di {city}"

resp = client.models.generate_content(
    model="gemini-3.5-flash",
    contents="Cuaca di Bandung?",
    config=types.GenerateContentConfig(
        tools=[types.Tool(function_declarations=[types.FunctionDeclaration(
            name="get_weather", description="Cuaca saat ini",
            parameters={"type": "object", "properties": {"city": {"type": "string"}},
                        "required": ["city"]},
        )])]
    ),
)
print(resp.function_calls)
```

```javascript
// JavaScript/TypeScript — @google/genai
import { GoogleGenAI } from "@google/genai";
const ai = new GoogleGenAI({});             // membaca GEMINI_API_KEY
const response = await ai.models.generateContent({
  model: "gemini-3.5-flash",
  contents: "Explain quantum computing"
});
console.log(response.text);
```

```go
// Go — google.golang.org/genai
client, err := genai.NewClient(ctx, nil)
if err != nil { log.Fatal(err) }
resp, err := client.Models.GenerateContent(ctx, "gemini-3.5-flash", genai.Text("Explain quantum computing"), nil)
if err != nil { log.Fatal(err) }
fmt.Println(resp.Text)
```

## Perintah nyata

```bash
# Instalasi SDK
pip install google-genai
npm install @google/genai
# Java (Gradle): implementation("com.google.genai:google-genai:${LAST_VERSION}")
```

```bash
# REST: generateContent tanpa SDK
curl -s "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent?key=${GEMINI_API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{"contents":[{"parts":[{"text":"Halo, jawab satu kata."}]}]}' | jq -r '.candidates[0].content.parts[0].text'

# Daftar model yang tersedia di kunci ini
curl -s "https://generativelanguage.googleapis.com/v1beta/models?key=${GEMINI_API_KEY}" \
  | jq -r '.models[].name'
```

```python
# Daftar model dari SDK + hitung token
for m in client.models.list():
    print(m.name, m.supported_actions)
tok = client.models.count_tokens(model="gemini-3.5-flash", contents="hello world")
print(tok.total_tokens)
```

## Keluarga model (verifikasi sebelum memilih)

Contoh dari materi upstream (nama/versi bisa berubah — cek `models.list()`):
`gemini-3.5-flash` (1M token, serbaguna), `gemini-3.1-pro-preview` (reasoning/kompleks),
`gemini-3.1-flash-lite-preview` (murah/cepat), `gemini-3-pro-image-preview` & seri
Nano Banana untuk gambar, `gemini-2.5-pro`/`gemini-2.5-flash`, `gemma-4-31b-it`,
`gemma-4-26b-a4b-it`.

## Jebakan

- **`response.text` kosong**: bisa karena safety block (`prompt_feedback.block_reason`) atau `finish_reason`; periksa `resp.candidates[0]` sebelum menganggap model gagal.
- **Model preview berubah/terbatas**: ketersediaan dan nama model preview bisa berbeda per akun; `models.list()` adalah sumber kebenaran.
- **429 / RESOURCE_EXHAUSTED**: kuota per menit/hari (terutama free tier); retry dengan backoff + jitter, jangan loop ketat.
- **Data free tier dapat dipakai untuk melatih model**: jangan kirim data rahasia/pribadi tanpa kebijakan yang sesuai.
- **API key di kode**: selalu env; jangan commit `.env`.
- **`max_output_tokens` termasuk thinking tokens** pada model yang memakai thinking; output bisa terpotong bila anggaran kecil.
- **Prompt panjang**: hitung dengan `count_tokens`, dan ingat batas konteks beda per model.
- **`generate_content` vs `generate_content_stream`**: chunk streaming bisa kosong; jangan keliru menganggap selesai.
- **Multimodal**: untuk file >1MB gunakan Files API; pastikan MIME type dan status file `ACTIVE` sebelum dipakai.
- **Jangan mengutip hasil sebagai fakta tanpa verifikasi** untuk klaim yang bergantung waktu (harga, rilis, angka).

## Verifikasi

- Panggil `models.list()` dan catat ID model yang benar-benar dipakai.
- Jalankan prompt yang sama dua kali; catat model, temperature, token usage.
- Uji satu kasus sengaja salah (model tidak ada / key kosong) dan pastikan error tertangani, bukan sukses palsu.
- Untuk JSON terstruktur: validasi `resp.parsed` terhadap schema (jsonschema) sebelum diproses.

## Sumber

- https://ai.google.dev/gemini-api/docs
- https://ai.google.dev/gemini-api/docs/quickstart
- https://googleapis.github.io/python-genai/

## Referensi lokal

- `references/asli.md` — materi upstream lengkap (model, quick start, aturan)
