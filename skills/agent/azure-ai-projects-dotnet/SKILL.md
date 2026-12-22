---
name: azure-ai-projects-dotnet
description: 'Use when .NET works with Azure AI Foundry projects.'
vendor: impor-microsoft
version: 1.1.0
author: hermes
license: MIT
tags: [azure, ai-projects, dotnet, foundry, agents, csharp]
triggers: [azure ai projects dotnet, AIProjectClient C#, persistent agents dotnet, foundry project sdk]
dependencies: [Azure.Identity]
metadata:
  hermes:
    category: agent
    tags: [azure, ai-projects, dotnet, foundry, agents, csharp]
    related_skills: [azure-ai-agents-persistent-dotnet, azure-ai-openai-dotnet]
---

# azure-ai-projects-dotnet

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-dotnet/skills/azure-ai-projects-dotnet/SKILL.md` (sumber asli).

# Azure.AI.Projects (.NET)

High-level SDK for Azure AI Foundry project operations including agents, connections, datasets, deployments, evaluations, and indexes.

## Installation

```bash
dotnet add package Azure.AI.Projects
dotnet add package Azure.Identity

# Optional: For versioned agents with OpenAI extensions
dotnet add package Azure.AI.Projects.OpenAI --prerelease

# Optional: For low-level agent operations
dotnet add package Azure.AI.Agents.Persistent --prerelease
```

**Current Versions**: GA v1.1.0, Preview v1.2.0-beta.5

## Environment Variables

```bash
PROJECT_ENDPOINT=https://<resource>.services.ai.azure.com/api/projects/<project>  # Required: Azure AI project endpoint
MODEL_DEPLOYMENT_NAME=gpt-4o-mini  # Required: model deployment name
CONNECTION_NAME=<your-connection-name>  # Optional: project connection name
AI_SEARCH_CONNECTION_NAME=<ai-search-connection>  # Optional: Azure AI Search connection name
AZURE_TOKEN_CREDENTIALS=prod  # Required only if DefaultAzureCredential is used in production
```

## Authentication

```csharp
using Azure.Identity;
using Azure.AI.Projects;

var endpoint = Environment.GetEnvironmentVariable("PROJECT_ENDPOINT");
// Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
var credential = new DefaultAzureCredential(
    DefaultAzureCredential.DefaultEnvironmentVariableName
);
// Or use a specific credential directly in production:
// See https://learn.microsoft.com/dotnet/api/overview/azure/identity-readme?view=azure-dotnet#credential-classes
// var credential = new ManagedIdentityCredential();
AIProjectClient projectClient = new AIProjectClient(
    new Uri(endpoint), 
    credential);
```

## Client Hierarchy

```
AIProjectClient
├── Agents          → AIProjectAgentsOperations (versioned agents)
├── Connections     → ConnectionsClient
├── Datasets        → DatasetsClient
├── Deployments     → DeploymentsClient
├── Evaluations     → EvaluationsClient
├── Evaluators      → EvaluatorsClient
├── Indexes         → IndexesClient
├── Telemetry       → AIProjectTelemetry
├── OpenAI          → ProjectOpenAIClient (preview)
└── GetPersistentAgentsClient() → PersistentAgentsClient
```

## Core Workflows

### 1. Get Persistent Agents Client

```csharp
// Get low-level agents client from project client
PersistentAgentsClient agentsClient = projectClient.GetPersistentAgentsClient();

// Create agent
PersistentAgent agent = await agentsClient.Administration.CreateAgentAsync(
    model: "gpt-4o-mini",
    name: "Math Tutor",
    instructions: "You are a personal math tutor.");

// Create thread and run
PersistentAgentThread thread = await agentsClient.Threads.CreateThreadAsync();
await agentsClient.Messages.CreateMessageAsync(thread.Id, MessageRole.User, "Solve 3x + 11 = 14");
ThreadRun run = await agentsClient.Runs.CreateRunAsync(thread.Id, agent.Id);

// Poll for completion
do
{
    await Task.Delay(500);
    run = await agentsClient.Runs.GetRunAsync(thread.Id, run.Id);
}
while (run.Status == RunStatus.Queued || run.Status == RunStatus.InProgress);

// Get messages
await foreach (var msg in agentsClient.Messages.GetMessagesAsync(thread.Id))
{
    foreach (var content in msg.ContentItems)
    {
        if (content is MessageTextContent textContent)
            Console.WriteLine(textContent.Text);
    }
}

// Cleanup
await agentsClient.Threads.DeleteThreadAsync(thread.Id);
await agentsClient.Administration.DeleteAgentAsync(agent.Id);
```

### 2. Versioned Agents with Tools (Preview)

```csharp
using Azure.AI.Projects.OpenAI;

// Create agent with web search tool
PromptAgentDefinition agentDefinition = new(model: "gpt-4o-mini")
{
    Instructions = "You are a helpful assistant that can search the web",
    Tools = {
        ResponseTool.CreateWebSearchTool(
            userLocation: WebSearchToolLocation.CreateApproximateLocation(
                country: "US",
                city: "Seattle",
                region: "Washington"
            )
        ),
    }
};

AgentVersion agentVersion = await projectClient.Agents.CreateAgentVersionAsync(
    agentName: "myAgent",
    options: new(agentDefinition));

// Get response client
ProjectResponsesClient responseClient = projectClient.OpenAI.GetProjectResponsesClientForAgen
```

## When to Use
- Membuat klien `AIProjectClient` untuk Azure AI Foundry (agents, connections, datasets, deployments, evaluations, indexes).
- Menjalankan persistent agent (thread, message, run, polling) atau versioned agent preview dengan tools.
- Butuh hierarki client dan pembersihan thread/agent.

Bukan untuk: Azure OpenAI SDK langsung (`Azure.AI.OpenAI`), Semantic Kernel, atau REST mentah tanpa SDK.

## Alur kerja
1. `dotnet add package Azure.AI.Projects` + `Azure.Identity`; tambah `Azure.AI.Projects.OpenAI --prerelease` untuk versioned agent.
2. Set `PROJECT_ENDPOINT`, `MODEL_DEPLOYMENT_NAME`; `AZURE_TOKEN_CREDENTIALS=prod` di produksi.
3. `new AIProjectClient(new Uri(endpoint), new DefaultAzureCredential(DefaultAzureCredential.DefaultEnvironmentVariableName))`.
4. Persistent agent: `GetPersistentAgentsClient()` → CreateAgentAsync → CreateThreadAsync → CreateMessageAsync → CreateRunAsync → poll `GetRunAsync` sampai bukan Queued/InProgress.
5. Ambil `GetMessagesAsync`; cetak `MessageTextContent.Text`.
6. Bersihkan: DeleteThreadAsync, DeleteAgentAsync.

## Perintah nyata
```bash
dotnet add package Azure.AI.Projects
dotnet add package Azure.Identity
dotnet build -v q
dotnet run --project ./AgentDemo
az account show --query id -o tsv
export PROJECT_ENDPOINT="https://<res>.services.ai.azure.com/api/projects/<project>"
export MODEL_DEPLOYMENT_NAME="gpt-4o-mini"
```
```csharp
PersistentAgentsClient c = projectClient.GetPersistentAgentsClient();
var agent = await c.Administration.CreateAgentAsync(model: "gpt-4o-mini", name: "Math Tutor", instructions: "You are a personal math tutor.");
var thread = await c.Threads.CreateThreadAsync();
await c.Messages.CreateMessageAsync(thread.Id, MessageRole.User, "Solve 3x + 11 = 14");
var run = await c.Runs.CreateRunAsync(thread.Id, agent.Id);
do { await Task.Delay(500); run = await c.Runs.GetRunAsync(thread.Id, run.Id); }
while (run.Status == RunStatus.Queued || run.Status == RunStatus.InProgress);
```

## Jebakan
- `PROJECT_ENDPOINT` harus endpoint project (`.../api/projects/<project>`), bukan endpoint resource.
- Polling run tanpa batas → loop abadi; beri timeout dan tangani `Failed`/`Cancelled`.
- Versioned agents butuh paket prerelease; API bisa berubah antar versi.
- Lupa hapus thread/agent → resource menumpuk.
- `DefaultAzureCredential` produksi tanpa `AZURE_TOKEN_CREDENTIALS=prod` memakai kredensial dev.
- `MessageTextContent` hanya satu jenis content; content lain terlewat bila hanya cek itu.
- Jangan hardcode key; pakai identity.

## Verifikasi
- `dotnet build` sukses; `dotnet run` mencetak jawaban agen.
- Cek `run.Status` akhir `Completed` sebelum membaca pesan.
- Ulang 2× pertanyaan sama → ada jawaban; thread dan agent terhapus setelah run.
- `az account show` menunjukkan subscription yang benar.

## Sumber
- https://learn.microsoft.com/en-us/dotnet/api/overview/azure/ai.projects-readme
- https://github.com/Azure/azure-sdk-for-net/tree/main/sdk/ai/Azure.AI.Projects
- https://learn.microsoft.com/en-us/azure/ai-foundry/what-is-azure-ai-foundry
- https://www.nuget.org/packages/Azure.AI.Projects
