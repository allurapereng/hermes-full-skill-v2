# Operasi: Batch, Container Registry, Monitor OTEL, Playwright Testing

## Batch (java) — kerja paralel besar

```xml
<dependency><groupId>com.azure</groupId><artifactId>azure-compute-batch</artifactId>
  <version>1.0.0-beta.5</version></dependency>
```
```java
BatchClient batch = new BatchClientBuilder()
    .credential(new DefaultAzureCredentialBuilder().build())
    .endpoint(System.getenv("AZURE_BATCH_ENDPOINT")).buildClient();
batch.createPool(new BatchPoolCreateParameters("myPoolId", "STANDARD_DC2s_V2")
    .setVirtualMachineConfiguration(new VirtualMachineConfiguration(new BatchVmImageReference()
        .setPublisher("Canonical").setOffer("UbuntuServer").setSku("22_04-lts").setVersion("latest"),
        "batch.node.ubuntu 22.04"))
    .setTargetDedicatedNodes(2).setTargetLowPriorityNodes(0), null);
batch.createJob(new BatchJobCreateParameters("myJobId", new BatchPoolInfo().setPoolId("myPoolId"))
    .setPriority(100).setConstraints(new BatchJobConstraints()
        .setMaxWallClockTime(Duration.ofHours(24)).setMaxTaskRetryCount(3)), null);
batch.createTaskCollection("myJobId", new BatchTaskGroup(tasks));   // maks 100 per panggilan
batch.getJobTaskCounts("myJobId");                                  // pantau progres
```

- Entra ID lebih dipilih daripada shared key; SDK mgmt `azure-resourcemanager-batch` untuk pool +
  managed identity.
- Pool resize/delete/terminate = LRO (`beginResizePool`, `beginDeletePool`, `beginTerminateJob`).
- `maxWallClockTime` + `maxTaskRetryCount` selalu diset; node low-priority untuk beban tahan gagal.
- Autoscale pool (`enablePoolAutoScale`) untuk ukuran dinamis; `getJob`, `listJobs`, `listPools` untuk
  audit. Async client untuk konkurensi.

## Container Registry (py) — artefak OCI

```bash
pip install azure-containerregistry
```
```python
from azure.containerregistry import ContainerRegistryClient, ArtifactManifestOrder
from azure.identity import DefaultAzureCredential
c = ContainerRegistryClient(endpoint=os.environ["AZURE_CONTAINERREGISTRY_ENDPOINT"],
                            credential=DefaultAzureCredential())
c.list_repository_names(); c.get_repository_properties("my-image")
c.list_manifest_properties("my-image", order_by=ArtifactManifestOrder.LAST_UPDATED_ON_DESCENDING)
m = c.get_manifest_properties("my-image", "latest")     # .digest/.tags/.architecture
c.delete_manifest("my-image", "sha256:...")             # hapus per DIGEST, bukan tag
c.update_manifest_properties("my-image", "latest", properties=ArtifactManifestProperties(
    can_delete=False, can_write=False))                 # kunci image produksi
```
Registry publik boleh anonim (`anonymous_access=True`); produksi pakai Entra ID. Cek
`manifest.tags` sebelum hapus agar tidak membuang image bertag; bersihkan manifest tanpa tag
berkala. `list_tag_properties`/`delete_tag`/`download_manifest`/`download_blob` untuk tag & isi.

## Monitor + OpenTelemetry (py)

```bash
pip install azure-monitor-opentelemetry
```
```python
from azure.monitor.opentelemetry import configure_azure_monitor
configure_azure_monitor()                 # baca APPLICATIONINSIGHTS_CONNECTION_STRING dari env
# eksplisit: configure_azure_monitor(connection_string="InstrumentationKey=...;IngestionEndpoint=...")
```
Panggil **paling awal**, sebelum import library yang diinstrumentasi (Flask/Django/FastAPI didukung).
`set_cloud_role_name` untuk aplikasi multi-layanan, sampling untuk trafik tinggi, log terstruktur,
atribut kustom di span, dan AAD untuk produksi (`credential=...`). Live metrics & daftar
instrumentasi bisa diatur; redaksi data sensitif sebelum kirim.

## Playwright Testing (ts)

```bash
npm init @azure/playwright@latest     # atau: npm i -D @azure/playwright @playwright/test@^1.47 @azure/identity
az login                              # auth lokal; CI pakai federated/Entra
```
```typescript
// playwright.service.config.ts
export default defineConfig(config, createAzurePlaywrightConfig(config, {
  os: ServiceOS.LINUX, connectTimeout: 30000, credential: new DefaultAzureCredential() }));
```
```bash
npx playwright test --config=playwright.service.config.ts --workers=20
```
- `PLAYWRIGHT_SERVICE_URL=wss://<region>.api.playwright.microsoft.com/playwrightworkspaces/<id>/browsers`.
- Reporter: daftar `["html"]` **sebelum** `["@azure/playwright/reporter"]`.
- Artefak: `trace: "on-first-retry"`, `video: "retain-on-failure"`.
- Butuh Playwright ≥1.47 (fitur reporter Azure ≥1.57); zona sedekat target uji.
- Koneksi manual: `getConnectOptions()` lalu `browserType.connect(...)`. Workflow CI: `actions/checkout`
  → login Azure → `npm ci` → `npx playwright test` (Azure Pipelines: `AzureCLI@2`).
