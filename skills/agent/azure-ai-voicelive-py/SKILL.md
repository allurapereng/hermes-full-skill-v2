---
name: azure-ai-voicelive-py
description: 'Use when Azure VoiceLive realtime voice needs Python SDK.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-ai-voicelive-py

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-python/skills/azure-ai-voicelive-py/SKILL.md` (sumber asli).

# Azure AI Voice Live SDK

Build real-time voice AI applications with bidirectional WebSocket communication.

## Installation

```bash
pip install azure-ai-voicelive aiohttp azure-identity
```

## Environment Variables

```bash
AZURE_COGNITIVE_SERVICES_ENDPOINT=https://<region>.api.cognitive.microsoft.com  # Required for all auth methods
AZURE_TOKEN_CREDENTIALS=prod # Required only if DefaultAzureCredential is used in production
AZURE_COGNITIVE_SERVICES_KEY=<api-key>  # Only required for the legacy API-key auth path below
```

## Authentication & Lifecycle

> **🔑 Two rules apply to every code sample below:**
>
> 1. **Prefer `DefaultAzureCredential`.** It works locally (Azure CLI / VS Code / Developer CLI) and in Azure (managed identity, workload identity) with no code change. Avoid connection strings, account/API keys — they bypass Entra audit and rotation.
>    - Local dev: `DefaultAzureCredential` works as-is.
>    - Production: set `AZURE_TOKEN_CREDENTIALS=prod` (or `AZURE_TOKEN_CREDENTIALS=<specific_credential>`) to constrain the credential chain to production-safe credentials.
> 2. **Wrap every client in a context manager** so HTTP transports, sockets, and token caches are released deterministically:
>    - Sync: `with <Client>(...) as client:`
>    - Async: `async with <Client>(...) as client:` **and** `async with DefaultAzureCredential() as credential:` (from `azure.identity.aio`)
>
> Snippets may abbreviate this setup, but production code should always follow both rules.

```python
import os
from azure.ai.voicelive.aio import connect
from azure.identity.aio import DefaultAzureCredential, ManagedIdentityCredential

# Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
# Or use a specific credential directly in production:
# See https://learn.microsoft.com/python/api/overview/azure/identity-readme?view=azure-python#credential-classes
# credential = ManagedIdentityCredential()

async with DefaultAzureCredential(require_envvar=True) as credential:
    async with connect(
        endpoint=os.environ["AZURE_COGNITIVE_SERVICES_ENDPOINT"],
        credential=credential,
        model="gpt-4o-realtime-preview",
        credential_scopes=["https://cognitiveservices.azure.com/.default"]
    ) as conn:
        ...
```

### Legacy: API Key (existing keyed deployments)

New code should use `DefaultAzureCredential` above. Use `AzureKeyCredential` only if you have an existing keyed deployment that hasn't been migrated to Entra ID yet — for example, regulated environments still completing their Entra rollout.

```python
import os
from azure.core.credentials import AzureKeyCredential
from azure.ai.voicelive.aio import connect

async with connect(
    endpoint=os.environ["AZURE_COGNITIVE_SERVICES_ENDPOINT"],
    credential=AzureKeyCredential(os.environ["AZURE_COGNITIVE_SERVICES_KEY"]),
    model="gpt-4o-realtime-preview",
) as conn:
    ...
```

## Quick Start

```python
import asyncio
import os
from azure.ai.voicelive.aio import connect
from azure.identity.aio import DefaultAzureCredential

async def main():
    async with connect(
        endpoint=os.environ["AZURE_COGNITIVE_SERVICES_ENDPOINT"],
        credential=DefaultAzureCredential(),
        model="gpt-4o-realtime-preview",
        credential_scopes=["https://cognitiveservices.azure.com/.default"]
    ) as conn:
        # Update session with instructions
        await conn.session.update(session={
            "instructions": "You are a helpful assistant.",
            "modalities": ["text", "audio"],
            "voice": "alloy"
        })
        
        # Listen for events
        async for event in conn:
            print(f"Event: {event.type}")
            if event.type == "response.audio_transcript.done":
                print(f"Transcript: {event.transcript}")
            elif event.type == "response.done":
                break

asyncio.run(main())
```

## Core Architecture

### Connection Resources

The `VoiceLiveConnection` exposes these resources:

| Resource | Purpose | Key Methods |
|----------|---------|-------------|
| `conn.session` | Session configuration | `update(session=...)` |
| `conn.response` | Model responses | `create()`, `cancel()` |
| `conn.input_audio_buffer` | Audio inp

## When to Use

- Voice AI real-time via `from azure.ai.voicelive.aio import connect` (Python async).
- Mengatur `session.update` (instructions, modalities, voice) dan membaca event `response.audio_transcript.done`.
- Memilih auth: `DefaultAzureCredential` (disarankan) atau API key untuk deployment keyed lama.

- Bukan untuk: TTS/STT batch (pakai Azure Speech/whisper) atau chat teks; untuk Java pakai `azure-ai-voicelive-java`.

## Alur kerja

1. `pip install azure-ai-voicelive aiohttp azure-identity`.
2. Set `AZURE_COGNITIVE_SERVICES_ENDPOINT=https://<region>.api.cognitive.microsoft.com`; produksi `AZURE_TOKEN_CREDENTIALS=prod`.
3. Buka koneksi di dalam `async with connect(endpoint=..., credential=DefaultAzureCredential(), model="gpt-4o-realtime-preview", credential_scopes=["https://cognitiveservices.azure.com/.default"])`.
4. Kirim `await conn.session.update(session={...})` dengan instructions, modalities, voice; untuk async credential pakai `azure.identity.aio.DefaultAzureCredential` dalam `async with`.
5. Iterasi `async for event in conn` sampai `response.done`; tangani transcript; keluar context manager agar transport tertutup.

## Perintah nyata

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install azure-ai-voicelive aiohttp azure-identity
python -c "import azure.ai.voicelive, aiohttp; print('ok')"
export AZURE_COGNITIVE_SERVICES_ENDPOINT="https://<region>.api.cognitive.microsoft.com"
export AZURE_TOKEN_CREDENTIALS=prod
```

## Jebakan

- Lupa `async with` pada client/credential: socket dan token cache tidak dilepas; proses menggantung.
- Variabel env Python adalah `AZURE_COGNITIVE_SERVICES_ENDPOINT`, bukan `AZURE_VOICELIVE_ENDPOINT` seperti di Java.
- Jalur API key hanya untuk deployment keyed yang sudah ada; jangan campur dengan `AZURE_TOKEN_CREDENTIALS`.
- Model harus model realtime yang tersedia di region; nama model salah = error koneksi, bukan error bahasa.

## Verifikasi

- Import test mencetak `ok` tanpa error.
- Jalankan satu sesi: event `response.audio_transcript.done` atau `response.done` muncul, lalu proses selesai bersih.
- Ulangi 2x; tidak ada warning `Unclosed client session`/`Unclosed connector`.

## Sumber

Sumber asli: `microsoft/skills` — `.github/plugins/azure-sdk-python/skills/azure-ai-voicelive-py/SKILL.md`

- https://learn.microsoft.com/python/api/overview/azure/ai-voicelive-readme
- https://learn.microsoft.com/azure/ai-services/openai/realtime-audio
- https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/ai/azure-ai-voicelive
- https://github.com/microsoft/skills
