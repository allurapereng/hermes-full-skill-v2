---
name: azure-ai-translation-text-py
description: 'Use when translating text with Azure AI Translator.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-ai-translation-text-py

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-python/skills/azure-ai-translation-text-py/SKILL.md` (sumber asli).

# Azure AI Text Translation SDK for Python

Client library for Azure AI Translator text translation service for real-time text translation, transliteration, and language operations.

## When to Use

- Menerjemahkan teks ke satu atau banyak bahasa, mendeteksi bahasa, atau transliterasi aksara dari Python.
- Butuh Entra ID (custom subdomain) atau key+region terhadap endpointglobal Translator.
- Bukan untuk: terjemahan dokumen batch (pakai `azure-ai-translation-document`), terjemahan speech, atau custom model training.

## Alur Kerja

1. Pilih auth: `DefaultAzureCredential` (wajib custom subdomain) atau key+region (endpoint global).
2. Buat `TextTranslationClient` dalam `with` (sync) atau `async with` (+ `azure.identity.aio` untuk async).
3. Panggil `translate(body=[...], to_language=[...])`; periksa `detected_language` dan `translations`.
4. Untuk aksara non-Latin gunakan `transliterate`; untuk daftar kode bahasa pakai `get_supported_languages()`.
5. Verifikasi output dengan teks pendek yang dikenal dan bandingkan 2×.

## Perintah Nyata

```bash
pip install azure-ai-translation-text azure-identity

az cognitiveservices account show -n "$TR_NAME" -g "$RG" --query properties.endpoint -o tsv
az cognitiveservices account keys list -n "$TR_NAME" -g "$RG" -o table

# cek cepat REST (key + region, endpoint global)
curl -s -X POST "https://api.cognitive.microsofttranslator.com/translate?api-version=3.0&to=es" \
  -H "Ocp-Apim-Subscription-Key: $AZURE_TRANSLATOR_KEY" \
  -H "Ocp-Apim-Subscription-Region: $AZURE_TRANSLATOR_REGION" \
  -H "Content-Type: application/json" \
  -d '[{"Text":"Hello, world!"}]' | head -c 500; echo
```

## Installation

```bash
pip install azure-ai-translation-text
```

## Environment Variables

```bash
AZURE_TRANSLATOR_ENDPOINT=https://<resource>.cognitiveservices.azure.com  # Required for Entra ID auth (must be a custom subdomain endpoint)
AZURE_TOKEN_CREDENTIALS=prod # Required only if DefaultAzureCredential is used in production
# Only required for the legacy API-key auth path below:
AZURE_TRANSLATOR_KEY=<your-api-key>
AZURE_TRANSLATOR_REGION=<your-region>  # e.g., eastus, westus2; required when authenticating with a key against the global endpoint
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
from azure.ai.translation.text import TextTranslationClient

# Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
credential = DefaultAzureCredential(require_envvar=True)
# Or use a specific credential directly in production:
# See https://learn.microsoft.com/python/api/overview/azure/identity-readme?view=azure-python#credential-classes
# credential = ManagedIdentityCredential()

with TextTranslationClient(
    endpoint=os.environ["AZURE_TRANSLATOR_ENDPOINT"],
    credential=credential,
) as client:
    result = client.translate(body=["Hello, world!"], to_language=["es"])
    print(result[0].translations[0].text)
```

### Legacy: API Key (existing keyed deployments)

New code should use `DefaultAzureCredential` above. The Translator service has two specifics that make API-key auth still common in existing deployments:

- **Token-credential auth requires a custom subdomain endpoint** (`https://<resource>.cognitiveservices.azure.com`). If you only have the global endpoint (`https://api.cognitive.microsofttranslator.com`), you must either provision a custom subdomain or stay on the key-based path until you do.
- **Key + region** is the canonical setup against the global endpoint. The region is sent as the `Ocp-Apim-Subscription-Region` header and is required whenever you use a multi-service or global Translator key.

```python
import os
from azure.core.credentials import AzureKeyCredential
from azure.ai.translation.text import TextTranslationClient

# Key + region against the global endpoint (most common keyed setup)
with TextTranslationClient(
    credential=AzureKeyCredential(os.environ["AZURE_TRANSLATOR_KEY"]),
    region=os.environ["AZURE_TRANSLATOR_REGION"],
) as client:
    result = client.translate(body=["Hello, world!"], to_language=["es"])
    print(result[0].translations[0].text)

# Key against a custom subdomain endpoint (no region required)
with TextTranslationClient(
    endpoint=os.environ["AZURE_TRANSLATOR_ENDPOINT"],
    credential=AzureKeyCredential(os.environ["AZURE_TRANSLATOR_KEY"]),
) as client:
    result = client.translate(body=["Hello, world!"], to_language=["es"])
    print(result[0].translations[0].text)
```

## Basic Translation

```python
# Translate to a single language
result = client.translate(
    body=["Hello, how are you?", "Welcome to Azure!"],
    to_language=["es"]
)

for item in result:
    print(f"Detected: {item.detected_language.language} ({item.detected_language.score:.2f})")
    for translation in item.translations:
        print(f"Translated: {translation.text}")
        print(f"Target language: {translation.to}")
```

## Translate to Multiple Languages

```python
result = client.translate(
    body=["Good morning"],
    to_language=["fr", "de", "id"]
)
for translation in result[0].translations:
    print(translation.to, translation.text)
```

## Transliterate and List Languages

```python
resp = client.transliterate(
    body=["这是个测试。"],
    language="zh-Hans",
    from_script="Hans",
    to_script="Latn",
)
print(resp[0].script, resp[0].text)

langs = client.get_supported_languages()
print(len(langs.translation), len(langs.transliteration))
```

> Catatan versi: SDK terbaru memakai `to_language=[...]`; contoh lama di sebagian dokumen memakai `to=[...]`. Pakai nama parameter sesuai versi yang terpasang (`pip show azure-ai-translation-text`).

## Verifikasi

```bash
python - <<'EOF'
from azure.ai.translation.text import TextTranslationClient
from azure.identity import DefaultAzureCredential
import os
with TextTranslationClient(endpoint=os.environ["AZURE_TRANSLATOR_ENDPOINT"],
                           credential=DefaultAzureCredential()) as c:
    r = c.translate(body=["Hello"], to_language=["es"])
    print(r[0].detected_language.language, r[0].translations[0].text)
EOF
```

- Jalankan 2×; kode bahasa terdeteksi dan terjemahan harus konsisten.
- Uji bahasa yang tidak didukung → error jelas, bukan hasil kosong.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Jebakan

- Entra ID **wajib** endpoint custom subdomain (`*.cognitiveservices.azure.com`); endpoint global hanya untuk key+region.
- Key terhadap endpoint global tanpa `region` → 401 (`Ocp-Apim-Subscription-Region` hilang).
- Kode bahasa: pakai `zh-Hans`/`zh-Hant`, `pt-BR`/`pt-PT` bila perlu; `zh` saja ditolak.
- `body` bisa list; hasil sejajar indeks dengan input — jangan asumsikan urutan berbeda.
- Ada batas ukuran request (sekitar 50.000 karakter total); pecah dokumen besar jadi batch.
- Mode HTML butuh markup valid; jangan gabung teks biasa dengan `text_type=html`.
- Auto-detect berjalan bila `from_language` tidak diisi; mengisi `from_language` mematikan deteksi.
- Jangan log key/token; `DefaultAzureCredential(require_envvar=True)` gagal bila `AZURE_TOKEN_CREDENTIALS` tidak diset.

## Sumber

- https://learn.microsoft.com/python/api/overview/azure/ai-translation-text-readme?view=azure-python
- https://learn.microsoft.com/azure/ai-services/translator/
- https://learn.microsoft.com/azure/ai-services/translator/language-support
- https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/translation/azure-ai-translation-text
