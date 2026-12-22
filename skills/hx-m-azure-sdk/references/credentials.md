# Kredensial & otorisasi — satu blok

Semua prasyarat env di klaster ini, dikumpulkan. Isi hanya yang dipakai; `<...>` = placeholder.

```bash
# --- identitas bersama (dipakai DefaultAzureCredential) ---
AZURE_SUBSCRIPTION_ID=<subscription-id>          # klien mgmt (apicenter/botservice/fabric)
AZURE_RESOURCE_GROUP=<resource-group>            # klien mgmt
AZURE_TENANT_ID=<tenant-id>                      # service principal
AZURE_CLIENT_ID=<app-id>
AZURE_CLIENT_SECRET=<secret>

# --- AI: content safety / vision / voice live ---
CONTENT_SAFETY_ENDPOINT=https://<resource>.cognitiveservices.azure.com
CONTENT_SAFETY_KEY=<api-key>
VISION_ENDPOINT=https://<resource>.cognitiveservices.azure.com
VISION_KEY=<api-key>
AZURE_VOICELIVE_ENDPOINT=https://<resource>.openai.azure.com/
AZURE_VOICELIVE_API_KEY=<api-key>

# --- AI: translator teks & dokumen ---
AZURE_TRANSLATOR_KEY=<api-key>
AZURE_TRANSLATOR_REGION=eastus                   # wajib saat pakai kunci
AZURE_TRANSLATOR_ENDPOINT=https://<resource>.cognitiveservices.azure.com
AZURE_DOCUMENT_TRANSLATION_ENDPOINT=https://<resource>.cognitiveservices.azure.com
AZURE_DOCUMENT_TRANSLATION_KEY=<api-key>
AZURE_SOURCE_CONTAINER_URL=https://<storage>.blob.core.windows.net/<c>?<sas-read-list>
AZURE_TARGET_CONTAINER_URL=https://<storage>.blob.core.windows.net/<c>?<sas-write-list>

# --- AI Foundry ---
AZURE_AI_PROJECT_ENDPOINT=https://<resource>.services.ai.azure.com/api/projects/<project>
AZURE_AI_MODEL_DEPLOYMENT_NAME=<deployment-name>

# --- data: Cosmos DB ---
COSMOS_ENDPOINT=https://<account>.documents.azure.com:443/
COSMOS_DATABASE_NAME=<db>        # varian pendek: COSMOS_DATABASE
COSMOS_CONTAINER_ID=<container>  # varian pendek: COSMOS_CONTAINER
COSMOS_KEY=<primary-key>         # hanya emulator/lokal

# --- messaging ---
EVENT_HUB_FULLY_QUALIFIED_NAMESPACE=<ns>.servicebus.windows.net
EVENT_HUB_NAME=<hub>
STORAGE_ACCOUNT_URL=https://<account>.blob.core.windows.net
CHECKPOINT_CONTAINER=checkpoints
SERVICEBUS_FULLY_QUALIFIED_NAMESPACE=<ns>.servicebus.windows.net
SERVICEBUS_QUEUE_NAME=<queue>
SERVICEBUS_TOPIC_NAME=<topic>
SERVICEBUS_SUBSCRIPTION_NAME=<subscription>
AZURE_SERVICEBUS_FULLY_QUALIFIED_NAMESPACE=<ns>.servicebus.windows.net
AZURE_SERVICEBUS_CONNECTION_STRING=Endpoint=sb://...

# --- compute / registry / storage / comms ---
AZURE_BATCH_ENDPOINT=https://<account>.<region>.batch.azure.com
AZURE_BATCH_ACCOUNT=<account>
AZURE_BATCH_ACCESS_KEY=<key>
AZURE_CONTAINERREGISTRY_ENDPOINT=https://<registry>.azurecr.io
AZURE_STORAGE_QUEUE_ENDPOINT=https://<account>.queue.core.windows.net/
AZURE_COMMUNICATION_CONNECTION_STRING=endpoint=https://<resource>.communication.azure.com/;accesskey=...

# --- observability / test ---
APPLICATIONINSIGHTS_CONNECTION_STRING=InstrumentationKey=<k>;IngestionEndpoint=https://<r>.in.applicationinsights.azure.com/
PLAYWRIGHT_SERVICE_URL=wss://<region>.api.playwright.microsoft.com/playwrightworkspaces/<id>/browsers
```

## Pilih mode auth

| Mode | Pakai saat | Bahasa |
|---|---|---|
| `DefaultAzureCredential` / `DeveloperToolsCredential` (rust) | default produksi; tanpa secret di kode | semua |
| `AzureKeyCredential` / `KeyCredential` | cepat, dev, atau bila RBAC belum siap | py/ts/java |
| connection string | warisan; hindari bila managed identity tersedia | java/dotnet |
| anonim | registry publik | py |

`DefaultAzureCredential` mencoba env (`AZURE_CLIENT_ID/TENANT_ID/CLIENT_SECRET`), `az login`,
managed identity, lalu gagal. Rust: `DeveloperToolsCredential` (dev) → `ManagedIdentityCredential`
(produksi).

## Role RBAC minimum

| Layanan | Role |
|---|---|
| Cosmos DB | *Cosmos DB Built-in Data Contributor* |
| Event Hubs | *Event Hubs Data Sender* / *Data Receiver* |
| Service Bus | *Service Bus Data Sender* / *Data Receiver* |
| Queue Storage | *Storage Queue Data Contributor* / *Message Processor* |
| Container Registry | *AcrPull* (tarik) / *AcrPush* (dorong) |
| Content Safety / Vision / Translator / OpenAI | *Cognitive Services User* |
| Batch | *Azure Batch Contributor* pada akun |
| Fabric / Bot / API Center | *Contributor* pada resource group terkait |

## Aturan

- Secret **tidak** masuk kode atau log; endpoint + kunci dari env.
- SAS dokumen: hak minimum (sumber `Read,List`, target `Write,List`), umur pendek.
- Kunci emulator Cosmos jangan dipakai di produksi.
- Setiap kegagalan auth yang benar akan muncul sebagai `ClientAuthenticationError` dengan status 401
  atau `CredentialUnavailableError` — bukan pesan "not found".
