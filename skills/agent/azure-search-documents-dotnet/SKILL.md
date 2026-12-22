---
name: azure-search-documents-dotnet
description: 'Use when building Azure AI Search indexes in .NET.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-search-documents-dotnet

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-dotnet/skills/azure-search-documents-dotnet/SKILL.md` (sumber asli).

# Azure.Search.Documents (.NET)

Build search applications with full-text, vector, semantic, and hybrid search capabilities.

## When to Use

- Membuat/mengelola index, field (termasuk vector), synonym map, atau indexer Azure AI Search dari C#.
- Mengunggah/menggabungkan/menghapus dokumen atau menjalankan query full-text/vector/semantic.
- Bukan untuk: membuat resource Search service (pakai `az search service create`/ARM), atau kosmetik UI hasil pencarian.

## Alur Kerja

1. Cek layanan & index yang ada (`az search service show`, `az search index list`? gunakan SDK `GetIndexesAsync`).
2. Definisikan model dengan atribut `SimpleField`/`SearchableField`/`VectorSearchField`, build dengan `FieldBuilder`.
3. Buat/perbarui index (`CreateOrUpdateIndexAsync`), pastikan vector profile + HNSW algorithm terpasang.
4. Upload/merge dokumen dengan `SearchClient` (batch ≤ ~1000 dokumen / 16 MB).
5. Query dan verifikasi skor/jumlah hasil; uji filter & vector query.

## Perintah Nyata

```bash
dotnet add package Azure.Search.Documents --version 11.7.0
dotnet add package Azure.Identity

az search service show -n "$SEARCH_SERVICE" -g "$RG" --query "{endpoint:endpoint,status:status}" -o json
az search admin-key show --service-name "$SEARCH_SERVICE" --resource-group "$RG" -o table
az search query-key list --service-name "$SEARCH_SERVICE" --resource-group "$RG" -o table
```

```bash
export SEARCH_ENDPOINT="https://$SEARCH_SERVICE.search.windows.net"
export SEARCH_INDEX_NAME="hotels"
export AZURE_TOKEN_CREDENTIALS=prod
```

## Installation

```bash
dotnet add package Azure.Search.Documents
dotnet add package Azure.Identity
```

**Current Versions**: Stable v11.7.0, Preview v11.8.0-beta.1

## Environment Variables

```bash
SEARCH_ENDPOINT=https://<search-service>.search.windows.net  # Required: search service endpoint
SEARCH_INDEX_NAME=<index-name>  # Required: search index name
AZURE_TOKEN_CREDENTIALS=prod  # Required only if DefaultAzureCredential is used in production
SEARCH_API_KEY=<api-key>  # Only required for AzureKeyCredential auth
```

## Authentication

**Microsoft Entra Token Credential**:
```csharp
using Azure.Identity;
using Azure.Search.Documents;

// Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
var credential = new DefaultAzureCredential(
    DefaultAzureCredential.DefaultEnvironmentVariableName
);
// Or use a specific credential directly in production:
// See https://learn.microsoft.com/dotnet/api/overview/azure/identity-readme?view=azure-dotnet#credential-classes
// var credential = new ManagedIdentityCredential();
var client = new SearchClient(
    new Uri(Environment.GetEnvironmentVariable("SEARCH_ENDPOINT")),
    Environment.GetEnvironmentVariable("SEARCH_INDEX_NAME"),
    credential);
```

**API Key**:
```csharp
using Azure;
using Azure.Search.Documents;

var credential = new AzureKeyCredential(
    Environment.GetEnvironmentVariable("SEARCH_API_KEY"));
var client = new SearchClient(
    new Uri(Environment.GetEnvironmentVariable("SEARCH_ENDPOINT")),
    Environment.GetEnvironmentVariable("SEARCH_INDEX_NAME"),
    credential);
```

## Client Selection

| Client | Purpose |
|--------|---------|
| `SearchClient` | Query indexes, upload/update/delete documents |
| `SearchIndexClient` | Create/manage indexes, synonym maps |
| `SearchIndexerClient` | Manage indexers, skillsets, data sources |

## Index Creation

### Using FieldBuilder (Recommended)

```csharp
using Azure.Search.Documents.Indexes;
using Azure.Search.Documents.Indexes.Models;

// Define model with attributes
public class Hotel
{
    [SimpleField(IsKey = true, IsFilterable = true)]
    public string HotelId { get; set; }

    [SearchableField(IsSortable = true)]
    public string HotelName { get; set; }

    [SearchableField(AnalyzerName = LexicalAnalyzerName.EnLucene)]
    public string Description { get; set; }

    [SimpleField(IsFilterable = true, IsSortable = true, IsFacetable = true)]
    public double? Rating { get; set; }

    [VectorSearchField(VectorSearchDimensions = 1536, VectorSearchProfileName = "vector-profile")]
    public ReadOnlyMemory<float>? DescriptionVector { get; set; }
}

// Create index
var indexClient = new SearchIndexClient(endpoint, credential);
var fieldBuilder = new FieldBuilder();
var fields = fieldBuilder.Build(typeof(Hotel));

var index = new SearchIndex("hotels")
{
    Fields = fields,
    VectorSearch = new VectorSearch
    {
        Profiles = { new VectorSearchProfile("vector-profile", "hnsw-algo") },
        Algorithms = { new HnswAlgorithmConfiguration("hnsw-algo") }
    }
};

await indexClient.CreateOrUpdateIndexAsync(index);
```

### Manual Field Definition

```csharp
var index = new SearchIndex("hotels")
{
    Fields =
    {
        new SimpleField("hotelId", SearchFieldDataType.String) { IsKey = true, IsFilterable = true },
        new SearchableField("hotelName") { IsSortable = true },
        new SearchableField("description") { AnalyzerName = LexicalAnalyzerName.EnLucene },
        new SimpleField("rating", SearchFieldDataType.Double) { IsFilterable = true, IsSortable = true },
        new SearchField("descriptionVector", SearchFieldDataType.Collection(SearchFieldDataType.Single))
        {
            VectorSearchDimensions = 1536,
            VectorSearchProfileName = "vector-profile"
        }
    }
};
```

## Document Operations

```csharp
var searchClient = new SearchClient(endpoint, indexName, credential);

// Upload (add new)
var hotels = new[] { new Hotel { HotelId = "1", HotelName = "Hotel A" } };
await searchClient.UploadDocumentsAsync(hotels);

// Merge (update existing)
await searchClient.MergeDocumentsAsync(hotels);

// Merge or upload (upsert)
await searchClient.MergeOrUploadDocumentsAsync(hotels);

// Delete by key
await searchClient.DeleteDocumentsAsync(new[] { "1" });
```

## Querying

```csharp
// Full-text search + filter + select
var options = new SearchOptions
{
    Filter = "rating ge 4",
    Select = { "hotelId", "hotelName", "rating" },
    Size = 10,
    IncludeTotalCount = true
};
SearchResults<Hotel> results = await searchClient.SearchAsync<Hotel>("beach", options);
await foreach (var r in results.GetResultsAsync())
{
    Console.WriteLine($"{r.Document.HotelName} score={r.Score}");
}
Console.WriteLine($"Total: {results.TotalCount}");

// Vector / hybrid search (preview SDK for vector property)
var vectorOptions = new SearchOptions
{
    VectorSearch = new()
    {
        Queries = { new VectorizedQuery(new ReadOnlyMemory<float>(embedding)) { KNearestNeighborsCount = 5, Fields = { "descriptionVector" } } }
    }
};
await foreach (var r in (await searchClient.SearchAsync<Hotel>("beach", vectorOptions)).GetResultsAsync())
{
    Console.WriteLine(r.Document.HotelName);
}
```

## Verifikasi

```bash
dotnet build
dotnet run --project .
```

- Jalankan query 2×; `TotalCount` dan top result stabil untuk data yang sama.
- Uji upload lalu `GetDocumentAsync` untuk memastikan field vector/teks tersimpan.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Jebakan

- Field key wajib `string` dengan `IsKey = true`; tipe key tidak bisa diubah setelah index dibuat.
- Mengubah tipe/atribut field yang tidak compatible di index lama gagal; buat index baru + reindex, bukan memaksa update.
- `VectorSearchProfileName` harus menunjuk profile yang ada di `VectorSearch.Profiles`, dan algorithm-nya harus didefinisikan.
- `SearchClient` terikat ke satu index; jangan memakai ulang untuk index lain.
- Upload batch: batas sekitar 1.000 dokumen / 16 MB per request; pecah batch dan tangani 207/partial error.
- `MergeDocumentsAsync` gagal bila dokumen belum ada (404 per dokumen); pakai `MergeOrUploadDocumentsAsync` untuk upsert.
- Indexer/skillset butuh data source + index + skillset lengkap; preview SDK untuk fitur preview (vector query property bisa berubah).
- API key admin penuh; untuk aplikasi pakai query key + filter, atau Entra ID (`Search Index Data Reader`).
- Jangan query field yang tidak `Searchable`/`Filterable`; hasilnya error atau kosong.

## Sumber

- https://learn.microsoft.com/dotnet/api/overview/azure/search.documents-readme
- https://learn.microsoft.com/azure/search/
- https://learn.microsoft.com/azure/search/vector-search-overview
- https://www.nuget.org/packages/Azure.Search.Documents
