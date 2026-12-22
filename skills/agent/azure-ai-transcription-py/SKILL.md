---
name: azure-ai-transcription-py
description: 'Use when transcribing speech with Azure AI in Python.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-ai-transcription-py

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-python/skills/azure-ai-transcription-py/SKILL.md` (sumber asli).

# Azure AI Transcription SDK for Python

Client library for Azure AI Transcription (speech-to-text) with real-time and batch transcription.

## When to Use

- Transcribe audio/video files or live speech to text with Azure AI in Python.
- Build batch transcription with diarization for meetings or long recordings in blob storage.
- Stream real-time transcription events (partial/final text) into an app or subtitle pipeline.
- Bukan untuk: mengubah teks ke suara (TTS), atau memakai SDK Speech lama
  `azure-cognitiveservices-speech` yang API-nya berbeda.

## Installation

```bash
pip install azure-ai-transcription
# verifikasi versi yang terpasang (PyPI: 1.0.0)
pip show azure-ai-transcription | sed -n '1,3p'
```

## Environment Variables

```bash
TRANSCRIPTION_ENDPOINT=https://<resource>.cognitiveservices.azure.com
TRANSCRIPTION_KEY=<your-key>  # For key auth; not needed when using DefaultAzureCredential/TokenCredential
```

## Authentication & Lifecycle

> **🔑 Two rules apply to every code sample below:**
>
> 1. **Two auth modes are supported:** `AzureKeyCredential(os.environ["TRANSCRIPTION_KEY"])` for key-based auth, or `DefaultAzureCredential()` / any `TokenCredential` for Entra ID. Prefer `DefaultAzureCredential` in production; never hardcode credentials in code.
> 2. **Wrap every client in a context manager** so HTTP transports and sockets are released deterministically:
>    - Sync: `with <Client>(...) as client:`
>    - Async: `async with <Client>(...) as client:`
>
> Snippets may abbreviate this setup, but production code should always follow both rules.

Use subscription key authentication:

```python
import os
from azure.core.credentials import AzureKeyCredential
from azure.ai.transcription import TranscriptionClient

with TranscriptionClient(
    endpoint=os.environ["TRANSCRIPTION_ENDPOINT"],
    credential=AzureKeyCredential(os.environ["TRANSCRIPTION_KEY"]),
) as client:
    transcriptions = list(client.list_transcriptions())
```

## Transcription (Batch)

```python
import os
from azure.core.credentials import AzureKeyCredential
from azure.ai.transcription import TranscriptionClient

with TranscriptionClient(
    endpoint=os.environ["TRANSCRIPTION_ENDPOINT"],
    credential=AzureKeyCredential(os.environ["TRANSCRIPTION_KEY"]),
) as client:
    job = client.begin_transcription(
        name="meeting-transcription",
        locale="en-US",
        content_urls=["https://<storage>/audio.wav"],
        diarization_enabled=True,
    )
    result = job.result()
    print(result.status)
```

## Transcription (Real-time)

```python
import os
from azure.core.credentials import AzureKeyCredential
from azure.ai.transcription import TranscriptionClient

with TranscriptionClient(
    endpoint=os.environ["TRANSCRIPTION_ENDPOINT"],
    credential=AzureKeyCredential(os.environ["TRANSCRIPTION_KEY"]),
) as client:
    stream = client.begin_stream_transcription(locale="en-US")
    stream.send_audio_file("audio.wav")
    for event in stream:
        print(event.text)
```

## Alur kerja

1. Pasang `azure-ai-transcription` dan set `TRANSCRIPTION_ENDPOINT` (+ key bila key auth).
2. Pilih mode: batch untuk berkas panjang di blob storage, real-time untuk streaming.
3. Bungkus client dengan context manager (sync/async, pilih salah satu per modul).
4. Jalankan job/stream; tangkap timestamp bila butuh subtitle.
5. Tutup sesi/stream; catat `result.status`.
6. Uji kasus negatif: endpoint/key salah harus melempar error auth, bukan sukses kosong.

## Best Practices

1. **Pick sync OR async and stay consistent.** Do not mix `azure.xxx` sync clients with `azure.xxx.aio` async clients in the same call path. Choose one mode per module.
2. **Always use context managers for clients and async credentials.** Wrap every client in `with Client(...) as client:` (sync) or `async with Client(...) as client:` (async). For async `DefaultAzureCredential` from `azure.identity.aio`, also use `async with credential:` so tokens and transports are cleaned up.
3. **Enable diarization** when multiple speakers are present
4. **Use batch transcription** for long files stored in blob storage
5. **Capture timestamps** for subtitle generation
6. **Specify language** to improve recognition accuracy
7. **Handle streaming backpressure** for real-time transcription
8. **Close transcription sessions** when complete

## Jebakan

- Mencampur client sync dan `.aio` dalam satu jalur panggilan → objek tidak kompatibel.
- Lupa context manager → transport/socket tidak dilepas deterministik.
- `TRANSCRIPTION_KEY` kosong saat memakai `DefaultAzureCredential` → jangan set dummy key.
- `content_urls` butuh URL yang bisa diakses layanan (SAS blob), bukan path lokal.
- Locale salah/absen menurunkan akurasi; set `locale="id-ID"` untuk audio Indonesia.
- Package `azure-ai-transcription` ada di PyPI (1.0.0, Microsoft) — jangan tertukar dengan
  SDK Speech lama (`azure-cognitiveservices-speech`) yang API-nya berbeda.

## Verifikasi

- `python3 -c "import azure.ai.transcription"` harus berhasil setelah instalasi.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil).
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda
  (mis. endpoint salah → error, bukan daftar kosong).
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Reference Files

| File | Contents |
|------|----------|
| [references/capabilities.md](references/capabilities.md) | Additional non-hero capabilities, operation-group coverage, and production checklists. |
| [references/non-hero-scenarios.md](references/non-hero-scenarios.md) | Dedicated non-hero examples for secondary/advanced scenarios. |

## Sumber

- https://pypi.org/project/azure-ai-transcription/
- https://github.com/Azure/azure-sdk-for-python
- https://github.com/microsoft/skills
- https://learn.microsoft.com/en-us/azure/ai-services/speech-service/batch-transcription

## Rujukan

- Sumber: `microsoft/skills` — `.github/plugins/azure-sdk-python/skills/azure-ai-transcription-py/SKILL.md`
