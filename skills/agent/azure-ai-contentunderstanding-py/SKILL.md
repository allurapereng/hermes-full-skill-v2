---
name: azure-ai-contentunderstanding-py
description: 'Use when Azure Content Understanding extracts content.'
vendor: impor-microsoft
version: 1.1.0
author: hermes
license: MIT
tags: [azure, contentunderstanding, python, rag, documents, video]
triggers: [content understanding python, analyzer dokumen azure, begin_analyze, video audio rag]
dependencies: [azure-identity]
metadata:
  hermes:
    category: agent
    tags: [azure, contentunderstanding, python, rag, documents, video]
    related_skills: [azure-ai-vision-imageanalysis-py, azure-ai-document-intelligence-dotnet]
---

# azure-ai-contentunderstanding-py

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-python/skills/azure-ai-contentunderstanding-py/SKILL.md` (sumber asli).

# Azure AI Content Understanding SDK for Python

Multimodal AI service that extracts semantic content from documents, video, audio, and image files for RAG and automated workflows.

## Installation

```bash
pip install azure-ai-contentunderstanding
```

## Environment Variables

```bash
CONTENTUNDERSTANDING_ENDPOINT=https://<resource>.cognitiveservices.azure.com/  # Required for all auth methods
AZURE_TOKEN_CREDENTIALS=prod # Required only if DefaultAzureCredential is used in production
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
from azure.ai.contentunderstanding import ContentUnderstandingClient
from azure.identity import DefaultAzureCredential, ManagedIdentityCredential

endpoint = os.environ["CONTENTUNDERSTANDING_ENDPOINT"]
# Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
credential = DefaultAzureCredential(require_envvar=True)
# Or use a specific credential directly in production:
# See https://learn.microsoft.com/python/api/overview/azure/identity-readme?view=azure-python#credential-classes
# credential = ManagedIdentityCredential()
with ContentUnderstandingClient(endpoint=endpoint, credential=credential) as client:
    analyzers = list(client.list_analyzers())
```

## Core Workflow

Content Understanding operations are asynchronous long-running operations:

1. **Begin Analysis** — Start the analysis operation with `begin_analyze()` (returns a poller)
2. **Poll for Results** — Poll until analysis completes (SDK handles this with `.result()`)
3. **Process Results** — Extract structured results from `AnalyzeResult.contents`

## Prebuilt Analyzers

| Analyzer | Content Type | Purpose |
|----------|--------------|---------|
| `prebuilt-documentSearch` | Documents | Extract markdown for RAG applications |
| `prebuilt-imageSearch` | Images | Extract content from images |
| `prebuilt-audioSearch` | Audio | Transcribe audio with timing |
| `prebuilt-videoSearch` | Video | Extract frames, transcripts, summaries |
| `prebuilt-invoice` | Documents | Extract invoice fields |

## Analyze Document

```python
import os
from azure.ai.contentunderstanding import ContentUnderstandingClient
from azure.ai.contentunderstanding.models import AnalyzeInput
from azure.identity import DefaultAzureCredential

endpoint = os.environ["CONTENTUNDERSTANDING_ENDPOINT"]
with ContentUnderstandingClient(
    endpoint=endpoint,
    credential=DefaultAzureCredential()
) as client:
    # Analyze document from URL
    poller = client.begin_analyze(
        analyzer_id="prebuilt-documentSearch",
        inputs=[AnalyzeInput(url="https://example.com/document.pdf")]
    )

    result = poller.result()

    # Access markdown content (contents is a list)
    content = result.contents[0]
    print(content.markdown)
```

## Access Document Content Details

```python
from azure.ai.contentunderstanding.models import MediaContentKind, DocumentContent

content = result.contents[0]
if content.kind == MediaContentKind.DOCUMENT:
    document_content: DocumentContent = content  # type: ignore
    print(document_content.start_page_number)
```

## Analyze Image

```python
from azure.ai.contentunderstanding.models import AnalyzeInput

poller = client.begin_analyze(
    analyzer_id="prebuilt-imageSearch",
    inputs=[AnalyzeInput(url="https://example.com/ima
```

## When to Use
- Mengekstrak konten semantik (markdown, transkrip, field) dari dokumen, gambar, audio, video untuk RAG.
- Butuh `ContentUnderstandingClient.begin_analyze` + poller `result()`, atau `list_analyzers()`.
- Ingin analyzer prebuilt: documentSearch/imageSearch/audioSearch/videoSearch/invoice.

Bukan untuk: OCR murni (`azure-ai-vision-imageanalysis`), Document Intelligence untuk form/tabel, atau klasifikasi teks (`azure-ai-textanalytics`).

## Alur kerja
1. `pip install azure-ai-contentunderstanding azure-identity`; set `CONTENTUNDERSTANDING_ENDPOINT`.
2. `az login` atau managed identity; `DefaultAzureCredential(require_envvar=True)` + `AZURE_TOKEN_CREDENTIALS=prod` di produksi.
3. `list_analyzers()` untuk memastikan `analyzer_id` ada.
4. `begin_analyze(analyzer_id=..., inputs=[AnalyzeInput(url=...)])` → simpan poller.
5. `poller.result()`; iterasi `result.contents`; cek `kind` sebelum cast ke `DocumentContent`/media.
6. Akses `content.markdown`, `start_page_number`, transkrip; tangani konten gabungan.

## Perintah nyata
```bash
pip install azure-ai-contentunderstanding azure-identity
export CONTENTUNDERSTANDING_ENDPOINT="https://<resource>.cognitiveservices.azure.com/"
python3 - <<'PY'
import os
from azure.identity import DefaultAzureCredential
from azure.ai.contentunderstanding import ContentUnderstandingClient
from azure.ai.contentunderstanding.models import AnalyzeInput
with ContentUnderstandingClient(endpoint=os.environ["CONTENTUNDERSTANDING_ENDPOINT"],
                                credential=DefaultAzureCredential(require_envvar=True)) as c:
    print([a.analyzer_id for a in c.list_analyzers()][:5])
    p = c.begin_analyze(analyzer_id="prebuilt-documentSearch",
                        inputs=[AnalyzeInput(url="https://example.com/doc.pdf")])
    print(p.result().contents[0].markdown[:500])
PY
```

## Jebakan
- Operasi selalu LRO; `result()` memblokir sampai selesai, jangan menganggap hasil langsung ada.
- `contents` bisa >1 item; index 0 belum tentu dokumen — cek `kind` (`MediaContentKind.DOCUMENT`).
- `analyzer_id` salah → 404; verifikasi lewat `list_analyzers()`.
- URL input harus dapat dijangkau layanan; blob butuh SAS valid.
- Endpoint harus `cognitiveservices.azure.com`, bukan endpoint AI Foundry project.
- Preview SDK: model class bisa berubah; kunci versi.
- Jangan cetak isi dokumen sensitif ke log.

## Verifikasi
- `list_analyzers()` mengembalikan minimal satu analyzer.
- Dokumen contoh → `contents[0].markdown` tidak kosong; `start_page_number` masuk akal.
- Ulang 2× dokumen sama → markdown sama (analyzer deterministik).
- Kasus salah: analyzer_id tidak ada → error tertangani, bukan crash.

## Sumber
- https://learn.microsoft.com/en-us/python/api/overview/azure/ai-contentunderstanding-readme
- https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/overview
- https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/contentunderstanding/azure-ai-contentunderstanding
- https://pypi.org/project/azure-ai-contentunderstanding/
