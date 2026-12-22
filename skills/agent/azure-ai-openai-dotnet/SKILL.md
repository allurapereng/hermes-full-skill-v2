---
name: azure-ai-openai-dotnet
description: 'Use when calling Azure OpenAI from .NET SDK.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-ai-openai-dotnet

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-dotnet/skills/azure-ai-openai-dotnet/SKILL.md` (sumber asli).

# Azure.AI.OpenAI (.NET)

Client library for Azure OpenAI Service providing access to OpenAI models including GPT-4, GPT-4o, embeddings, DALL-E, and Whisper.

## When to Use

- Menulis atau memigrasikan panggilan chat completion/embedding/audio Azure OpenAI dari C# / .NET.
- Butuh streaming (`CompleteChatStreamingAsync`), structured output, atau memilih antara `AzureOpenAIClient` dan `OpenAI` SDK dengan endpoint `/openai/v1`.
- Bukan untuk: memanggil api.openai.com dengan API key OpenAI murni tanpa Azure, atau hosting agent Foundry (pakai skill `azure-ai-agents-*` / `azure-ai-projects-*`).

## Alur Kerja

1. Pastikan resource dan nama **deployment** ada (bukan nama model).
2. Set env (`AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_DEPLOYMENT_NAME`); produksi pakai `DefaultAzureCredential`.
3. Pasang paket, buat `AzureOpenAIClient`, lalu ambil `ChatClient`/`EmbeddingClient`/`ImageClient`/`AudioClient` dengan nama deployment.
4. Panggil API, periksa `FinishReason` dan `Usage` (token), tangani 429 dengan backoff.
5. Verifikasi ulang 2× dengan perintah sama dan bandingkan output.

## Perintah Nyata

```bash
dotnet add package Azure.AI.OpenAI --version 2.1.0
dotnet add package Azure.Identity

# cek endpoint & daftar deployment yang benar-benar ada
az cognitiveservices account show -n "$AZURE_OPENAI_RESOURCE" -g "$RG" \
  --query properties.endpoint -o tsv
az cognitiveservices account deployment list -n "$AZURE_OPENAI_RESOURCE" -g "$RG" -o table

# role minimal untuk Entra ID (bukan Contributor)
az role assignment create --assignee "$PRINCIPAL_ID" \
  --role "Cognitive Services OpenAI User" --scope "$RESOURCE_ID"
```

```bash
export AZURE_OPENAI_ENDPOINT="https://<resource-name>.openai.azure.com"
export AZURE_OPENAI_DEPLOYMENT_NAME="gpt-4o-mini"
export AZURE_TOKEN_CREDENTIALS=prod   # hanya bila DefaultAzureCredential dipakai di produksi
```

## Installation

```bash
dotnet add package Azure.AI.OpenAI

# For OpenAI (non-Azure) compatibility
dotnet add package OpenAI
```

**Current Version**: 2.1.0 (stable)

## Environment Variables

```bash
AZURE_OPENAI_ENDPOINT=https://<resource-name>.openai.azure.com  # Required: Azure OpenAI endpoint
AZURE_OPENAI_API_KEY=<api-key>  # Only required for AzureKeyCredential auth
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o-mini  # Required: model deployment name
AZURE_TOKEN_CREDENTIALS=prod  # Required only if DefaultAzureCredential is used in production
```

## Client Hierarchy

```
AzureOpenAIClient (top-level)
├── GetChatClient(deploymentName)      → ChatClient
├── GetEmbeddingClient(deploymentName) → EmbeddingClient
├── GetImageClient(deploymentName)     → ImageClient
├── GetAudioClient(deploymentName)     → AudioClient
└── GetAssistantClient()               → AssistantClient
```

## Authentication

### API Key Authentication

```csharp
using Azure;
using Azure.AI.OpenAI;

AzureOpenAIClient client = new(
    new Uri(Environment.GetEnvironmentVariable("AZURE_OPENAI_ENDPOINT")!),
    new AzureKeyCredential(Environment.GetEnvironmentVariable("AZURE_OPENAI_API_KEY")!));
```

### Microsoft Entra Token Credential

```csharp
using Azure.Identity;
using Azure.AI.OpenAI;

// Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
var credential = new DefaultAzureCredential(
    DefaultAzureCredential.DefaultEnvironmentVariableName
);
// Or use a specific credential directly in production:
// See https://learn.microsoft.com/dotnet/api/overview/azure/identity-readme?view=azure-dotnet#credential-classes
// var credential = new ManagedIdentityCredential();
AzureOpenAIClient client = new(
    new Uri(Environment.GetEnvironmentVariable("AZURE_OPENAI_ENDPOINT")!),
    credential);
```

### Using OpenAI SDK Directly with Azure

```csharp
using Azure.Identity;
using OpenAI;
using OpenAI.Chat;
using System.ClientModel.Primitives;

#pragma warning disable OPENAI001

BearerTokenPolicy tokenPolicy = new(
    new DefaultAzureCredential(),
    "https://cognitiveservices.azure.com/.default");

ChatClient client = new(
    model: "gpt-4o-mini",
    authenticationPolicy: tokenPolicy,
    options: new OpenAIClientOptions()
    {
        Endpoint = new Uri("https://YOUR-RESOURCE.openai.azure.com/openai/v1")
    });
```

## Chat Completions

### Basic Chat

```csharp
using Azure.AI.OpenAI;
using OpenAI.Chat;

AzureOpenAIClient azureClient = new(
    new Uri(endpoint),
    new DefaultAzureCredential());

ChatClient chatClient = azureClient.GetChatClient("gpt-4o-mini");

ChatCompletion completion = chatClient.CompleteChat(
[
    new SystemChatMessage("You are a helpful assistant."),
    new UserChatMessage("What is Azure OpenAI?")
]);

Console.WriteLine(completion.Content[0].Text);
```

### Async Chat

```csharp
ChatCompletion completion = await chatClient.CompleteChatAsync(
[
    new SystemChatMessage("You are a helpful assistant."),
    new UserChatMessage("Explain cloud computing in simple terms.")
]);

Console.WriteLine($"Response: {completion.Content[0].Text}");
Console.WriteLine($"Tokens used: {completion.Usage.TotalTokenCount}");
```

### Streaming Chat

```csharp
await foreach (StreamingChatCompletionUpdate update
    in chatClient.CompleteChatStreamingAsync(messages))
{
    if (update.ContentUpdate.Count > 0)
    {
        Console.Write(update.ContentUpdate[0].Text);
    }
}
```

### Chat with Options

```csharp
ChatCompletionOptions options = new()
{
    MaxOutputTokenCount = 1000,
    Temperature = 0.7f,
    TopP = 0.95f,
    FrequencyPenalty = 0,
    PresencePenalty = 0
};

ChatCompletion completion = await chatClient.CompleteChatAsync(messages, options);
```

### Multi-turn Conversation

```csharp
List<ChatMessage> messages = new()
{
    new SystemChatMessage("You are a helpful assistant."),
    new UserChatMessage("Hi, can you help me?"),
    new AssistantChatMessage("Of course! What do you need help with?"),
    new UserChatMessage("What's the capital of France?")
};

ChatCompletion completion = await chatClient.CompleteChatAsync(messages);
Console.WriteLine(completion.Content[0].Text);
Console.WriteLine($"Finish: {completion.FinishReason}");
```

### Structured Output (JSON)

```csharp
ChatCompletionOptions jsonOptions = new()
{
    ResponseFormat = ChatResponseFormat.CreateJsonObjectFormat()
};
ChatCompletion json = await chatClient.CompleteChatAsync(
    [new UserChatMessage("Return {\"city\":\"...\"} for Paris.")], jsonOptions);
```

## Embeddings

```csharp
EmbeddingClient embeddingClient = azureClient.GetEmbeddingClient("text-embedding-3-small");
EmbeddingCollection embeddings = await embeddingClient.GenerateEmbeddingsAsync(
    ["first chunk", "second chunk"]);
ReadOnlyMemory<float> vector = embeddings[0].ToFloats();
```

## Images and Audio

```csharp
ImageClient imageClient = azureClient.GetImageClient("dall-e-3");
GeneratedImage image = await imageClient.GenerateImageAsync(
    "A clean architecture diagram",
    new ImageGenerationOptions { Size = GeneratedImageSize.W1024xH1024 });
Console.WriteLine(image.ImageUri);

AudioClient audioClient = azureClient.GetAudioClient("whisper");
AudioTranscriptionOptions audioOptions = new() { ResponseFormat = AudioTranscriptionFormat.Text };
AudioTranscription transcription = await audioClient.TranscribeAudioAsync(
    "recording.mp3", audioOptions);
Console.WriteLine(transcription.Text);
```

## Verifikasi

```bash
dotnet build
dotnet run --project .
```

- Jalankan 2×; `Usage` dan `FinishReason` harus masuk akal dan stabil untuk input deterministik.
- Uji dengan nama deployment yang sengaja salah: harus 404 `DeploymentNotFound`, bukan diam-diam jatuh ke model lain.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Jebakan

- `GetChatClient("...")` menerima **nama deployment**, bukan nama model (`gpt-4o`). Deployment default di portal sering bernama lain.
- Untuk `OpenAI` SDK langsung ke Azure, endpoint harus berakhiran `/openai/v1` dan token scope `https://cognitiveservices.azure.com/.default`.
- `AZURE_TOKEN_CREDENTIALS=prod` membatasi rantai kredensial; tanpa role `Cognitive Services OpenAI User` hasilnya 401/403.
- Model penalaran (o-series) menolak `Temperature`/`TopP`; jangan kirim opsi itu.
- Streaming: `ContentUpdate` bisa kosong pada update tool-call; jangan indeks `[0]` tanpa cek `Count`.
- 429/`TooManyRequests` → hormati `Retry-After`; jangan retry ketat tanpa backoff.
- API key di env lokal saja; jangan commit. Produksi pakai Entra ID.

## Sumber

- https://learn.microsoft.com/dotnet/api/overview/azure/ai.openai-readme
- https://learn.microsoft.com/azure/ai-services/openai/
- https://github.com/Azure/azure-sdk-for-net/tree/main/sdk/openai/Azure.AI.OpenAI
- https://www.nuget.org/packages/Azure.AI.OpenAI
