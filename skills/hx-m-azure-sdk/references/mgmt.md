# Azure Resource Manager (mgmt) — API Center, Bot Service, Fabric (py)

Semua klien mgmt menerima `DefaultAzureCredential` + `subscription_id`; operasi tulis memakai
`begin_*` (LRO) dan `.result()` untuk menunggu. Jangan anggap LRO selesai seketika.

```python
from azure.identity import DefaultAzureCredential
# ApiCenterMgmtClient / AzureBotService / FabricMgmtClient semuanya:
client = Klien(credential=DefaultAzureCredential(), subscription_id=os.environ["AZURE_SUBSCRIPTION_ID"])
```

## API Center — inventaris & tata kelola API

```bash
pip install azure-mgmt-apicenter azure-identity
```
- `client.services.create_or_update(rg, service_name, Service(location="eastus", tags={...}))`
- `client.apis.create_or_update(..., workspace_name="default", api_name=..., parameters=Api(kind=ApiKind.REST,
  lifecycle_stage=LifecycleStage.DESIGN, title=...))`
- `client.api_definitions.import_specification(..., body=ApiSpecImportRequest(
  format=ApiSpecImportSourceFormat.INLINE, value='{"openapi": "3.0.0", ...}'))`
- `client.environments.create_or_update(...)`, `client.deployments.create_or_update(...)`
  (deployment = API berjalan di environment), metadata schema kustom untuk konsistensi,
  kontak untuk kepemilikan.
- Workspace memisahkan API per tim/domain; `apis.list(...)` untuk inventaris.
- Spesifikasi yang diimpor memungkinkan analisis/linting — impor hanya spec yang disetujui.

## Bot Service

```bash
pip install azure-mgmt-botservice azure-identity
```
```python
bot = client.bots.create(resource_group_name=rg, resource_name="my-chat-bot",
    parameters=Bot(location="global", sku=Sku(name="F0"), kind="azurebot",
        properties=BotProperties(display_name="My Bot", endpoint="https://my-bot.example/api/messages",
                                 msa_app_id=app_id)))
```
- F0 untuk dev, S1 untuk produksi. Simpan MSA App ID/secret di Key Vault; rotasi kunci Direct Line
  berkala. Pakai managed identity bila bisa.
- Kanal: `client.channels.create(..., channel_name="DirectLineChannel",
  parameters=BotChannel(properties=DirectLineChannel(properties=DirectLineChannelProperties(
  sites=[DirectLineSite(site_name="Default Site", is_enabled=True, is_v3_enabled=True)]))))`.
  Teams/WebChat serupa lewat `channel_name`; aktifkan hanya kanal yang dipakai.
- Kunci kanal: `client.channels.list_with_keys(...)`; CORS Web Chat dikonfigurasi eksplisit.
- Operasi lain: `bots.get/list_by_resource_group/list/update/delete`, `channels.get/list`.

## Fabric — kapasitas

```bash
pip install azure-mgmt-fabric azure-identity
```
```python
cap = client.fabric_capacities.begin_create_or_update(resource_group_name=rg,
    capacity_name="myfabriccapacity",
    resource=FabricCapacity(location="eastus", sku=CapacitySku(name="F2", tier="Fabric"),
        properties=FabricCapacityProperties(
            administration=FabricCapacityAdministration(members=["admin@example.com"])))).result()
```
- `begin_suspend` / `begin_resume` / `begin_update` / `begin_delete` — semua LRO, tunggu `.result()`.
  Suspend hanya setelah menilai beban aktif; jangan janjikan semua tagihan berhenti.
- `check_name_availability(...)` sebelum buat; `list_skus()` untuk SKU yang tersedia.
- Mulai SKU kecil, skalakan sesuai kebutuhan; tag untuk pelacakan biaya.
- Pantau pemakaian lewat metrik Azure Monitor; admin kapasitas menentukan siapa yang boleh mengelola
  workspace.
