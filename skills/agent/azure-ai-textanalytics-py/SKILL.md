---
name: azure-ai-textanalytics-py
description: 'Use when extracting sentiment, entities or PII in Python.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-ai-textanalytics-py

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-python/skills/azure-ai-textanalytics-py/SKILL.md` (sumber asli).

# Azure AI Text Analytics SDK for Python

Client library for Azure AI Language service NLP capabilities including sentiment, entities, key phrases, and more.

## Installation

```bash
pip install azure-ai-textanalytics
```

## Environment Variables

```bash
AZURE_LANGUAGE_ENDPOINT=https://<resource>.cognitiveservices.azure.com  # Required for all auth methods
AZURE_TOKEN_CREDENTIALS=prod # Required only if DefaultAzureCredential is used in production
AZURE_LANGUAGE_KEY=<your-api-key>  # Only required for the legacy API-key auth path below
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
from azure.ai.textanalytics import TextAnalyticsClient

# Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
credential = DefaultAzureCredential(require_envvar=True)
# Or use a specific credential directly in production:
# See https://learn.microsoft.com/python/api/overview/azure/identity-readme?view=azure-python#credential-classes
# credential = ManagedIdentityCredential()

with TextAnalyticsClient(
    endpoint=os.environ["AZURE_LANGUAGE_ENDPOINT"],
    credential=credential,
) as client:
    languages = client.detect_language(["Hello, world!"])
```

### Legacy: API Key (existing keyed deployments)

New code should use `DefaultAzureCredential` above. Use `AzureKeyCredential` only if you have an existing keyed deployment that hasn't been migrated to Entra ID yet — for example, regulated environments still completing their Entra rollout.

```python
import os
from azure.core.credentials import AzureKeyCredential
from azure.ai.textanalytics import TextAnalyticsClient

with TextAnalyticsClient(
    endpoint=os.environ["AZURE_LANGUAGE_ENDPOINT"],
    credential=AzureKeyCredential(os.environ["AZURE_LANGUAGE_KEY"]),
) as client:
    languages = client.detect_language(["Hello, world!"])
```

## Sentiment Analysis

```python
documents = [
    "I had a wonderful trip to Seattle last week!",
    "The food was terrible and the service was slow."
]

result = client.analyze_sentiment(documents, show_opinion_mining=True)

for doc in result:
    if not doc.is_error:
        print(f"Sentiment: {doc.sentiment}")
        print(f"Scores: pos={doc.confidence_scores.positive:.2f}, "
              f"neg={doc.confidence_scores.negative:.2f}, "
              f"neu={doc.confidence_scores.neutral:.2f}")
        
        # Opinion mining (aspect-based sentiment)
        for sentence in doc.sentences:
            for opinion in sentence.mined_opinions:
                target = opinion.target
                print(f"  Target: '{target.text}' - {target.sentiment}")
                for assessment in opinion.assessments:
                    print(f"    Assessment: '{assessment.text}' - {assessment.sentiment}")
```

## Entity Recognition

```python
documents = ["Microsoft was founded by Bill Gates and Paul Allen in Albuquerque."]

result = client.recognize_entities(documents)

for doc in result:
    if not doc.is_error:
        for entity in doc.entities:
            print(f"Entity: {entity.text}")
            print(f"  Category: {entity.category}")
            print(f"  Subcategory: {entity.subcategory}")
            print(f"  Confidence: {entity.confidence_score:.2f}")
```

## PII Detect and Redact

```python
from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential

client = TextAnalyticsClient(endpoint, AzureKeyCredential(key))
docs = ["Nama saya Budi, email budi@example.com, NIK 3171234567890001."]

result = client.recognize_pii_entities(docs, language="id")
for doc in result:
    if not doc.is_error:
        for e in doc.entities:
            print(e.text, e.category, round(e.confidence_score, 2))
        print("REDACTED:", doc.redacted_text)
```

## When to Use

- Sentiment, key phrase, entity recognition, language detection untuk teks Indonesia/Inggris
- Deteksi & redaksi PII sebelum log/prompt dikirim ke luar
- Batch klasifikasi teks dengan `TextAnalyticsClient` (sync atau async)
- **Bukan untuk:** summarization/QA generatif (pakai LLM), terjemahan (Translator), ekstraksi formulir (Document Intelligence), atau klien Java.

## Alur kerja

1. `pip install azure-ai-textanalytics azure-identity`; siapkan resource Language Service.
2. Buat `TextAnalyticsClient(endpoint, credential)`; untuk async pakai `TextAnalyticsClient` + `asyncio`.
3. Kirim `documents` sebagai list of dict `{"id","language","text"}` bila butuh bahasa eksplisit.
4. Panggil `analyze_sentiment`, `recognize_entities`, `recognize_pii_entities`, `extract_key_phrases`, atau `detect_language`.
5. Periksa `doc.is_error` per dokumen; error tidak melempar exception.
6. Untuk PII: pakai `doc.redacted_text` dan simpan `confidence_score` sebelum memutuskan redaksi.

## Perintah nyata

```bash
pip install azure-ai-textanalytics azure-identity
export TA_ENDPOINT=$(az cognitiveservices account show -n "$TA_ACCOUNT" -g "$RG" --query properties.endpoint -o tsv)
az cognitiveservices account keys list -n "$TA_ACCOUNT" -g "$RG" -o table
python3 -c "from azure.ai.textanalytics import TextAnalyticsClient; print('ok')"
python3 - <<'PY'
from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential
import os
c = TextAnalyticsClient(os.environ["TA_ENDPOINT"], AzureKeyCredential(os.environ["TA_KEY"]))
print(c.detect_language(["Halo dunia"])[0].primary_language.name)
PY
```

## Jebakan

- Batas per dokumen ~5.120 karakter; per request maks ~10 dokumen (sync) — pecah dan gabungkan hasil.
- `language` wajib untuk sentiment/entity/pii pada teks pendek; tanpa itu bisa `LanguageDetectionError`.
- Hasil per dokumen bisa error (`doc.is_error`), tidak melempar exception — loop harus memeriksa.
- Tier gratis punya kuota bulanan; 429 = throttle, beri jeda antar batch.
- `confidence_score` bukan probabilitas kalibrasi — jangan dipakai sebagai ambang tanpa validasi.
- PII categories berubah antar versi API; pin versi package untuk pipeline stabil.

## Verifikasi

- Uji satu dokumen sehat dan satu dokumen kosong → hanya yang kosong error.
- Jalankan 2× pada input sama; label & confidence harus stabil (atau catat variasi).
- Untuk PII, pastikan `redacted_text` benar-benar menghapus nilai asli, bukan hanya menandai.

## Sumber

- https://learn.microsoft.com/python/api/overview/azure/ai-textanalytics-readme
- https://learn.microsoft.com/azure/ai-services/language-service/overview
- https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/textanalytics/azure-ai-textanalytics
