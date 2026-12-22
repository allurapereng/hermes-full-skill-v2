# Content Safety — moderasi teks & gambar (py / ts / java)

Kategori: `Hate`, `Sexual`, `Violence`, `SelfHarm`. Skala severity: 4 level `0,2,4,6` (default)
atau 8 level `0-7` (lebih halus). Ambang blokir lazim ≥ 4 untuk moderasi ketat.

## Pasang + klien

```bash
pip install azure-ai-contentsafety                    # python
npm install @azure-rest/ai-content-safety @azure/identity @azure/core-auth   # ts (REST client)
```
```xml
<dependency><groupId>com.azure</groupId><artifactId>azure-ai-contentsafety</artifactId>
  <version>1.1.0-beta.1</version></dependency>
```

```python
from azure.ai.contentsafety import ContentSafetyClient
from azure.core.credentials import AzureKeyCredential
client = ContentSafetyClient(endpoint=os.environ["CONTENT_SAFETY_ENDPOINT"],
                             credential=AzureKeyCredential(os.environ["CONTENT_SAFETY_KEY"]))
# Entra ID: credential=DefaultAzureCredential()  (butuh azure-identity)
```
```typescript
import ContentSafetyClient, { isUnexpected } from "@azure-rest/ai-content-safety";
import { AzureKeyCredential } from "@azure/core-auth";
const client = ContentSafetyClient(process.env.CONTENT_SAFETY_ENDPOINT!,
  new AzureKeyCredential(process.env.CONTENT_SAFETY_KEY!));
// Entra ID: new DefaultAzureCredential() dari @azure/identity
```
```java
ContentSafetyClient c = new ContentSafetyClientBuilder()
    .credential(new KeyCredential(key)).endpoint(endpoint).buildClient();
BlocklistClient b = new BlocklistClientBuilder()
    .credential(new KeyCredential(key)).endpoint(endpoint).buildClient();
```

## Analisa teks

Python 1.0.0: `analyze_text` **wajib** objek `AnalyzeTextOptions` (bukan `text=` kwarg).

```python
from azure.ai.contentsafety.models import AnalyzeTextOptions, TextCategory
r = client.analyze_text(AnalyzeTextOptions(text="isi", categories=[TextCategory.HATE]))
for c in r.categories_analysis: print(c.category, c.severity)
```
```typescript
const r = await client.path("/text:analyze").post({ body: {
  text: "isi", categories: ["Hate","Sexual","Violence","SelfHarm"],
  outputType: "FourSeverityLevels" } });          // atau "EightSeverityLevels"
if (isUnexpected(r)) throw r.body;                 // type guard wajib
for (const a of r.body.categoriesAnalysis) console.log(a.category, a.severity);
```
```java
AnalyzeTextResult r = c.analyzeText(new AnalyzeTextOptions("isi")
    .setCategories(Arrays.asList(TextCategory.HATE, TextCategory.VIOLENCE))
    .setOutputType(AnalyzeTextOutputType.EIGHT_SEVERITY_LEVELS));
```

## Analisa gambar

```python
from azure.ai.contentsafety.models import AnalyzeImageOptions, ImageData
r = client.analyze_image(AnalyzeImageOptions(image=ImageData(content=open("f.jpg","rb").read())))
# URL: ImageData(blob_url="https://.../f.jpg")
```
```typescript
const r = await client.path("/image:analyze").post({ body: {
  image: { content: readFileSync("./f.png").toString("base64") } } });  // atau { blobUrl }
```
Java: `c.analyzeImage(new AnalyzeImageOptions(new ImageData().setContent(bytes)))`.

## Blocklist

```typescript
await client.path("/text/blocklists/{n}", "my-blocklist")
  .patch({ contentType: "application/merge-patch+json", body: { description: "..." } });
```
Perubahan blocklist butuh ~5 menit berlaku. Pakai `halt_on_blocklist_hit=True` untuk tolak segera;
baca `blocklists_match` / `getBlocklistsMatch()` untuk tahu istilah yang kena. Java punya
`BlocklistClient` (create/add/remove item) — jangan campur dengan klien analisa.

## Jebakan

- Minta hanya kategori yang dipakai; setiap kategori menambah latensi.
- Hasil klasifikasi bisa meleset: severity 0 bukan jaminan aman — validasi ambang per bahasa/domain.
- Batasi byte input dan redaksi isi di log (teks dikirim ke layanan hosted).
- Batch/paralel untuk throughput; cache hasil blocklist.
- `isUnexpected()` di TS wajib sebelum membaca `body`.
