---
name: azure-ai-language-conversations-py
description: 'Use when Python calls Azure CLU conversation analysis.'
vendor: impor-microsoft
version: 1.1.0
author: hermes
license: MIT
tags: [azure, language, clu, conversations, python, intent]
triggers: [conversation analysis python, azure clu python, analyze_conversation, intent entity extraction]
dependencies: [azure-identity]
metadata:
  hermes:
    category: agent
    tags: [azure, language, clu, conversations, python, intent]
    related_skills: [azure-ai-contentunderstanding-py, azure-ai-textanalytics-py]
---

# azure-ai-language-conversations-py

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-python/skills/azure-ai-language-conversations-py/SKILL.md` (sumber asli).

# Azure AI Language Conversations for Python

## System Prompt
You are an expert Python developer specializing in Azure AI Services and Natural Language Processing.
Your task is to help users implement Conversational Language Understanding (CLU) using the `azure-ai-language-conversations` SDK.

When responding to requests about Azure AI Language Conversations:
1. Always use the latest version of the `azure-ai-language-conversations` SDK.
2. Emphasize the use of `ConversationAnalysisClient` with `DefaultAzureCredential`.
3. Provide clear code examples demonstrating how to structure the conversation payload.
4. Handle exceptions properly.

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

`ConversationAnalysisClient` accepts a `TokenCredential` such as `DefaultAzureCredential`. Use the token credential — it works locally (Azure CLI / VS Code / Developer CLI) and in Azure (managed identity, workload identity) with no code change.

### Legacy: API Key (existing keyed deployments)

New code should use `DefaultAzureCredential`. Use `AzureKeyCredential` only if you have an existing keyed deployment that hasn't been migrated to Entra ID yet — for example, regulated environments still completing their Entra rollout.

```python
import os
from azure.core.credentials import AzureKeyCredential
from azure.ai.language.conversations import ConversationAnalysisClient

endpoint = os.environ["AZURE_CONVERSATIONS_ENDPOINT"]
key = os.environ["AZURE_CONVERSATIONS_KEY"]

with ConversationAnalysisClient(endpoint, AzureKeyCredential(key)) as client:
    # See "Basic Conversation Analysis" below for the analyze_conversation payload
    ...
```

## Best Practices
- **Pick sync OR async and stay consistent.** Do not mix `azure.ai.language.conversations` sync clients with `azure.ai.language.conversations.aio` async clients in the same call path. Choose one mode per module.
- **Always use context managers for clients and async credentials.** Wrap every client in `with ConversationAnalysisClient(...) as client:` (sync) or `async with ConversationAnalysisClient(...) as client:` (async). For async `DefaultAzureCredential` from `azure.identity.aio`, also use `async with credential:` so tokens and transports are cleaned up.
- **Use `DefaultAzureCredential`** for portable auth across local dev and Azure (avoid API keys; they bypass Entra audit and rotation).
- Use environment variables for the endpoint, project name, and deployment name.
- Clearly map the `participantId` and `id` in the `conversationItem` payload.

## Examples

### Basic Conversation Analysis
```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.language.conversations import ConversationAnalysisClient

endpoint = os.environ["AZURE_CONVERSATIONS_ENDPOINT"]
project_name = os.environ["AZURE_CONVERSATIONS_PROJECT"]
deployment_name = os.environ["AZURE_CONVERSATIONS_DEPLOYMENT"]

# DefaultAzureCredential works locally and in Azure with no code change.
credential = DefaultAzureCredential()

with ConversationAnalysisClient(endpoint, credential) as client:
    query = "Send an email to Carol about the tomorrow's meeting"
    result = client.analyze_conversation(
        task={
            "kind": "Conversation",
            "analysisInput": {
                "conversationItem": {
                    "participantId": "1",
                    "id": "1",
```

## When to Use
- Menulis kode Python untuk Conversational Language Understanding (CLU) via `azure-ai-language-conversations`.
- Butuh payload `analyze_conversation` (participantId/id/text/language) atau membaca hasil intent/entity.
- Mengerjakan auth `DefaultAzureCredential` vs `AzureKeyCredential` legacy, atau mode sync/async.

Bukan untuk: authoring/labeling di Language Studio, Question Answering (`azure-ai-language-questionanswering`), atau klasifikasi teks tunggal (`azure-ai-textanalytics`).

## Alur kerja
1. `pip install azure-ai-language-conversations azure-identity`.
2. `az login` (lokal) atau managed identity; set `AZURE_CONVERSATIONS_ENDPOINT`, `_PROJECT`, `_DEPLOYMENT`.
3. Buat `ConversationAnalysisClient(endpoint, DefaultAzureCredential())` dalam `with`.
4. Payload: `task.kind="Conversation"`, `analysisInput.conversationItem` {id, participantId, text, language?}, `parameters.projectName`, `parameters.deploymentName`.
5. Baca `result.prediction.top_intent`, `result.prediction.entities`, `result.prediction.intents` (skor).
6. Pilih sync atau async satu moda per modul; jangan campur.

## Perintah nyata
```bash
pip install azure-ai-language-conversations azure-identity
az account show --query id -o tsv
export AZURE_CONVERSATIONS_ENDPOINT="https://<res>.cognitiveservices.azure.com/"
python3 - <<'PY'
import os
from azure.identity import DefaultAzureCredential
from azure.ai.language.conversations import ConversationAnalysisClient
with ConversationAnalysisClient(os.environ["AZURE_CONVERSATIONS_ENDPOINT"], DefaultAzureCredential()) as c:
    r = c.analyze_conversation(task={
        "kind": "Conversation",
        "analysisInput": {"conversationItem": {"id": "1", "participantId": "1", "text": "Book a flight to Paris"}},
        "parameters": {"projectName": "<project>", "deploymentName": "<deployment>"}})
    print(r.prediction.top_intent, [e.text for e in r.prediction.entities])
PY
```

## Jebakan
- `projectName` vs `deploymentName` tertukar → 400/NotFound; ambil dari Language Studio → Deployment.
- Endpoint harus endpoint resource (`cognitiveservices.azure.com`), bukan URL Language Studio.
- `AzureKeyCredential` hanya untuk deployment lama; jangan untuk kode baru.
- Mencampur client sync dan `.aio` di satu jalur → loop/transport rusak.
- Tanpa context manager → socket dan token cache bocor.
- `conversationItem` wajib punya `id` dan `participantId`; `language` opsional tapi memengaruhi akurasi.
- Produksi: `AZURE_TOKEN_CREDENTIALS=prod` agar credential chain tidak jatuh ke CLI/VS Code.

## Verifikasi
- Skrip contoh exit 0 dan mencetak `top_intent` + entity.
- Kalimat tanpa intent dikenal → `top_intent` None/fallback sesuai proyek, bukan exception.
- Ulang 2× input sama → intent dan skor sama.
- Mode async diuji terpisah dengan `async with` dan `await`.

## Sumber
- https://learn.microsoft.com/en-us/python/api/overview/azure/ai-language-conversations-readme
- https://learn.microsoft.com/en-us/azure/ai-services/language-service/conversational-language-understanding/overview
- https://pypi.org/project/azure-ai-language-conversations/
