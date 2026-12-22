---
name: azure-ai-contentsafety-py
description: 'Use when screening images or text for harm in Python.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-ai-contentsafety-py

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-python/skills/azure-ai-contentsafety-py/SKILL.md` (sumber asli).

# Azure AI Content Safety SDK for Python

Detect harmful user-generated and AI-generated content in applications.

## Installation

```bash
pip install azure-ai-contentsafety
```

## Environment Variables

```bash
CONTENT_SAFETY_ENDPOINT=https://<resource>.cognitiveservices.azure.com  # Required for all auth methods
AZURE_TOKEN_CREDENTIALS=prod # Required only if DefaultAzureCredential is used in production
CONTENT_SAFETY_KEY=<your-api-key>  # Only required for the legacy API-key auth path below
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
from azure.identity import DefaultAzureCredential, ManagedIdentityCredential
from azure.ai.contentsafety import ContentSafetyClient
from azure.ai.contentsafety.models import AnalyzeTextOptions

# Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
credential = DefaultAzureCredential(require_envvar=True)
# Or use a specific credential directly in production:
# See https://learn.microsoft.com/python/api/overview/azure/identity-readme?view=azure-python#credential-classes
# credential = ManagedIdentityCredential()

with ContentSafetyClient(
    endpoint=os.environ["CONTENT_SAFETY_ENDPOINT"],
    credential=credential,
) as client:
    response = client.analyze_text(AnalyzeTextOptions(text="Hello, world!"))
```

### Legacy: API Key (existing keyed deployments)

New code should use `DefaultAzureCredential` above. Use `AzureKeyCredential` only if you have an existing keyed deployment that hasn't been migrated to Entra ID yet — for example, regulated environments still completing their Entra rollout.

```python
import os
from azure.core.credentials import AzureKeyCredential
from azure.ai.contentsafety import ContentSafetyClient
from azure.ai.contentsafety.models import AnalyzeTextOptions

with ContentSafetyClient(
    endpoint=os.environ["CONTENT_SAFETY_ENDPOINT"],
    credential=AzureKeyCredential(os.environ["CONTENT_SAFETY_KEY"]),
) as client:
    response = client.analyze_text(AnalyzeTextOptions(text="Hello, world!"))
```

The `BlocklistClient` accepts the same `AzureKeyCredential` if you also need to manage blocklists with a key.

## Analyze Text

```python
from azure.ai.contentsafety import ContentSafetyClient
from azure.ai.contentsafety.models import AnalyzeTextOptions, TextCategory
from azure.identity import DefaultAzureCredential

with ContentSafetyClient(endpoint, DefaultAzureCredential()) as client:
    request = AnalyzeTextOptions(text="Your text content to analyze")
    response = client.analyze_text(request)

    # Check each category
    for category in [TextCategory.HATE, TextCategory.SELF_HARM, 
                     TextCategory.SEXUAL, TextCategory.VIOLENCE]:
        result = next((r for r in response.categories_analysis 
                       if r.category == category), None)
        if result:
            print(f"{category}: severity {result.severity}")
```

## Analyze Image

```python
from azure.ai.contentsafety import ContentSafetyClient
from azure.ai.contentsafety.models import AnalyzeImageOptions, ImageData
from azure.identity import DefaultAzureCredential
import base64

with ContentSafetyClient(endpoint, DefaultAzureCredential()) as client:
    # From file
    # Analyze an image from bytes
    with open("image.jpg", "rb") as f:
        image_data = base64.b64encode(f.read()).decode("utf-8")
    result = client.analyze_image(AnalyzeImageOptions(image=ImageData(content=image_data)))
    for cat in result.categories_analysis:
        print(f"{cat.category}: severity={cat.severity}")
```

## When to Use

- Memoderasi teks/ gambar buatan pengguna (hate, violence, sexual, self-harm)
- Menetapkan ambang severity sendiri sebelum konten dipublikasikan
- Mengelola blocklist kustom (istilah terlarang) lewat SDK Python
- **Bukan untuk:** deteksi prompt injection/jailbreak, moderasi konten dari Azure OpenAI (`content_filter` bawaan), atau klien Java/.NET.

## Alur kerja

1. Buat resource Content Safety (bukan resource OpenAI) dan ambil endpoint + key, atau pakai managed identity.
2. `pip install azure-ai-contentsafety azure-identity`; buat `ContentSafetyClient(endpoint, credential)` sebagai context manager.
3. Teks: `analyze_text(AnalyzeTextOptions(text=...))`; gambar: base64 `ImageData` atau `ImageUrl`.
4. Baca `categories_analysis` — tiap kategori punya severity `0/2/4/6`; putuskan blokir dengan ambang sendiri.
5. Blocklist: `add_blocklist`, `add_blocklist_items`, lalu cek `text=...` ke analysis untuk tindak lanjut.
6. Simpan severity mentah ke log untuk tuning ambang; jangan buang.

## Perintah nyata

```bash
pip install azure-ai-contentsafety azure-identity
az cognitiveservices account show -n "$CS_ACCOUNT" -g "$RG" --query properties.endpoint -o tsv
az cognitiveservices account keys list -n "$CS_ACCOUNT" -g "$RG" -o table
python3 -c "from azure.ai.contentsafety import ContentSafetyClient; print('ok')"
export CONTENT_SAFETY_ENDPOINT=$(az cognitiveservices account show -n "$CS_ACCOUNT" -g "$RG" --query properties.endpoint -o tsv)
```

## Jebakan

- Endpoint dan key milik resource **Content Safety**, bukan endpoint Azure OpenAI; mencampur keduanya = 404/401.
- Severity hanya 4 tingkat (`0,2,4,6`); tidak ada "1/3/5". Ambang harus ditetapkan di kode, API tidak memblokir.
- Teks per panggilan dibatasi (~10.000 karakter); gambar harus < 4 MB dan format JPEG/PNG/BMP/GIF/TIFF.
- Balasan bisa memuat kategori dengan severity 0 — tetap iterasi semua, jangan andalkan keberadaan key.
- 429 karena kuota per detik; batch besar perlu throttle.
- Blocklist butuh nama unik per resource dan teks yang cocok persis (case-insensitive) untuk memicu.

## Verifikasi

- Uji satu teks benign dan satu teks keras; severity keduanya harus berbeda dan masuk akal.
- Jalankan panggilan 2× pada input sama; severity harus stabil.
- Pastikan gambar dari URL dan dari bytes memberi hasil setara.

## Sumber

- https://learn.microsoft.com/python/api/overview/azure/ai-contentsafety-readme
- https://learn.microsoft.com/azure/ai-services/content-safety/overview
- https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/contentsafety/azure-ai-contentsafety
