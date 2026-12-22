---
name: azure-containerregistry-py
description: 'Use when managing ACR repos/tags in Python SDK.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-containerregistry-py

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-python/skills/azure-containerregistry-py/SKILL.md` (sumber asli).

# Azure Container Registry SDK for Python

Manage container images, artifacts, and repositories in Azure Container Registry.

## When to Use

- Ingin list repository, tag, atau manifest ACR dari Python tanpa `docker` / `az acr`.
- Butuh hapus repository/manifest, membaca ukuran & digest, atau mengatur properti repository (write/delete lock).
- Bukan untuk: push/pull layer image (pakai `docker`/`oras`/`az acr`), atau provision registry (pakai `azure-mgmt-containerregistry`).

## Alur Kerja

1. Tentukan endpoint registry (`https://<name>.azurecr.io`) dan autentikasi (Entra ID dulu; key/anon hanya bila perlu).
2. Buat `ContainerRegistryClient` dalam `with` (sync) atau `async with` + `azure.identity.aio` (async).
3. Jelajahi: `list_repository_names` → `list_tag_properties` / `list_manifest_properties` → `get_manifest_properties`.
4. Operasi destruktif hanya setelah cek digest/tag dan izin (`AcrDelete`); konfirmasi target.
5. Verifikasi dengan `az acr repository show-tags` bahwa kondisi akhir sesuai.

## Perintah Nyata

```bash
pip install azure-containerregistry azure-identity

# cek registry & izin
az acr show -n "$ACR_NAME" --query loginServer -o tsv
az acr repository list -n "$ACR_NAME" -o table
az acr repository show-tags -n "$ACR_NAME" --repository my-image -o table

export AZURE_CONTAINERREGISTRY_ENDPOINT="https://$ACR_NAME.azurecr.io"
export AZURE_TOKEN_CREDENTIALS=prod   # produksi, DefaultAzureCredential
```

## Installation

```bash
pip install azure-containerregistry
```

## Environment Variables

```bash
AZURE_CONTAINERREGISTRY_ENDPOINT=https://<registry-name>.azurecr.io  # Required for all auth methods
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

### Entra ID (Recommended)

```python
import os
from azure.containerregistry import ContainerRegistryClient
from azure.identity import DefaultAzureCredential, ManagedIdentityCredential

# Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
credential = DefaultAzureCredential(require_envvar=True)
# Or use a specific credential directly in production:
# See https://learn.microsoft.com/python/api/overview/azure/identity-readme?view=azure-python#credential-classes
# credential = ManagedIdentityCredential()

with ContainerRegistryClient(
    endpoint=os.environ["AZURE_CONTAINERREGISTRY_ENDPOINT"],
    credential=credential
) as client:
    # Use client here (see following sections for operations)
    ...
```

### Anonymous Access (Public Registry)

```python
from azure.containerregistry import ContainerRegistryClient

with ContainerRegistryClient(
    endpoint="https://mcr.microsoft.com",
    credential=None,
    audience="https://mcr.microsoft.com"
) as client:
    # Use client here (see following sections for operations)
    ...
```

## List Repositories

```python
with ContainerRegistryClient(endpoint, DefaultAzureCredential()) as client:
    for repository in client.list_repository_names():
        print(repository)
```

## Repository Operations

### Get Repository Properties

```python
properties = client.get_repository_properties("my-image")
print(f"Created: {properties.created_on}")
print(f"Modified: {properties.last_updated_on}")
print(f"Manifests: {properties.manifest_count}")
print(f"Tags: {properties.tag_count}")
```

### Update Repository Properties

```python
from azure.containerregistry import RepositoryProperties

client.update_repository_properties(
    "my-image",
    properties=RepositoryProperties(
        can_delete=False,
        can_write=False
    )
)
```

### Delete Repository

```python
client.delete_repository("my-image")
```

### Delete a Manifest (by digest)

```python
manifest = client.get_manifest_properties("my-image", "latest")
client.delete_manifest("my-image", manifest.digest)   # tag tidak diterima; wajib digest
```

## List Tags

```python
for tag in client.list_tag_properties("my-image"):
    print(f"{tag.name}: {tag.created_on}")
```

### Filter by Order

```python
from azure.containerregistry import ArtifactTagOrder

# Most recent first
for tag in client.list_tag_properties(
    "my-image",
    order_by=ArtifactTagOrder.LAST_UPDATED_ON_DESCENDING
):
    print(f"{tag.name}: {tag.last_updated_on}")
```

## Manifest Operations

### List Manifests

```python
from azure.containerregistry import ArtifactManifestOrder

for manifest in client.list_manifest_properties(
    "my-image",
    order_by=ArtifactManifestOrder.LAST_UPDATED_ON_DESCENDING
):
    print(f"Digest: {manifest.digest}")
    print(f"Tags: {manifest.tags}")
    print(f"Size: {manifest.size_in_bytes}")
```

### Get Manifest Properties

```python
manifest = client.get_manifest_properties("my-image", "latest")
print(f"Digest: {manifest.digest}")
print(f"Architecture: {manifest.architecture}")
print(f"Created: {manifest.created_on}")
print(f"Size: {manifest.size_in_bytes}")
```

## Async Client

```python
import os
from azure.containerregistry.aio import ContainerRegistryClient
from azure.identity.aio import DefaultAzureCredential

async with DefaultAzureCredential() as credential:
    async with ContainerRegistryClient(
        endpoint=os.environ["AZURE_CONTAINERREGISTRY_ENDPOINT"],
        credential=credential
    ) as client:
        async for repo in client.list_repository_names():
            print(repo)
```

## Verifikasi

```bash
python - <<'EOF'
from azure.containerregistry import ContainerRegistryClient
from azure.identity import DefaultAzureCredential
import os
with ContainerRegistryClient(os.environ["AZURE_CONTAINERREGISTRY_ENDPOINT"],
                             DefaultAzureCredential()) as c:
    print(c.get_repository_properties("my-image").manifest_count)
EOF
az acr repository show-tags -n "$ACR_NAME" --repository my-image -o table
```

- Jalankan listing 2×; jumlah tag/manifest harus sama dengan `az acr`.
- Setelah delete, cek ulang: `RepositoryNotFound`/`ManifestNotFound` adalah bukti, bukan asumsi.

## Jebakan

- `endpoint` wajib `https://<name>.azurecr.io` (tanpa `/v2/`); untuk registry publik isi `audience` agar token scope benar.
- `delete_manifest` butuh **digest** (`sha256:...`), bukan nama tag; tag diterima hanya di `get_manifest_properties`.
- Role minimal: `AcrPull` untuk baca, `AcrDelete` untuk hapus. `Contributor` tidak otomatis memberi akses data-plane.
- `DefaultAzureCredential(require_envvar=True)` gagal keras bila `AZURE_TOKEN_CREDENTIALS` tidak diset — jangan tambahkan di skrip lokal yang belum siap.
- `RepositoryProperties(can_delete=...)` adalah pengaturan ACR, bukan pemberian izin RBAC.
- Client async harus memakai kredensial dari `azure.identity.aio`; mencampur sync credential menghasilkan error loop/transport.
- Jangan taruh API key/connection string di kode; audit Entra hilang dan rotasi manual.

## Sumber

- https://learn.microsoft.com/python/api/overview/azure/containerregistry-readme
- https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/containerregistry/azure-containerregistry
- https://learn.microsoft.com/azure/container-registry/
- https://learn.microsoft.com/python/api/overview/azure/identity-readme?view=azure-python
