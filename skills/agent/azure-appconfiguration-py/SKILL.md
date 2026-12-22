---
name: azure-appconfiguration-py
description: 'Use when pulling App Config values or flags in Python.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-appconfiguration-py

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-python/skills/azure-appconfiguration-py/SKILL.md` (sumber asli).

# Azure App Configuration SDK for Python

Centralized configuration management with feature flags and dynamic settings.

## Installation

```bash
pip install azure-appconfiguration
```

## Environment Variables

```bash
AZURE_APPCONFIGURATION_ENDPOINT=https://<name>.azconfig.io  # Required for Entra ID auth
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
from azure.appconfiguration import AzureAppConfigurationClient
from azure.identity import DefaultAzureCredential, ManagedIdentityCredential

# Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
credential = DefaultAzureCredential(require_envvar=True)
# Or use a specific credential directly in production:
# See https://learn.microsoft.com/python/api/overview/azure/identity-readme?view=azure-python#credential-classes
# credential = ManagedIdentityCredential()

with AzureAppConfigurationClient(
    base_url=os.environ["AZURE_APPCONFIGURATION_ENDPOINT"],
    credential=credential
) as client:
    # Use client here (see following sections for operations)
    ...
```

## Configuration Settings

### Get Setting

```python
setting = client.get_configuration_setting(key="app:settings:message")
print(f"{setting.key} = {setting.value}")
```

### Get with Label

```python
# Labels allow environment-specific values
setting = client.get_configuration_setting(
    key="app:settings:message",
    label="production"
)
```

### Set Setting

```python
from azure.appconfiguration import ConfigurationSetting

setting = ConfigurationSetting(
    key="app:settings:message",
    value="Hello, World!",
    label="development",
    content_type="text/plain",
    tags={"environment": "dev"}
)

client.set_configuration_setting(setting)
```

### Delete Setting

```python
client.delete_configuration_setting(
    key="app:settings:message",
    label="development"
)
```

## List Settings

### All Settings

```python
settings = client.list_configuration_settings()
for setting in settings:
    print(f"{setting.key} [{setting.label}] = {setting.value}")
```

### Filter by Key Prefix

```python
settings = client.list_configuration_settings(
    key_filter="app:settings:*"
)
```

### Filter by Label

```python
settings = client.list_configuration_settings(
    label_filter="production"
)
```

## Feature Flags

### Set Feature Flag

```python
from azure.appconfiguration import ConfigurationSetting
import json

feature_flag = ConfigurationSetting(
    key=".appconfig.featureflag/beta-feature",
    value=json.dumps({
        "id": "beta-feature",
        "enabled": True,
        "conditions": {
            "client_filters": []
        }
    }),
    content_type="application/vnd.microsoft.appconfig.ff+json;charset=utf-8"
)

client.set_configuration_setting(feature_flag)
```

### Get Feature Flag

```python
setting = client.get_configuration_setting(
    key=".appconfig.featureflag/beta-feature"
)
flag_data = json.loads(setting.value)
print(f"Feature enabled: {flag_data['enabled']}")
```

### List Feature Flags

```python
flags = client.list_configuration_settings(
    key_filter=".appconfig.featureflag/*"
)
for flag in flags:
    data = json.loads(flag.value)
    print(f"{data['id']}: {'enabled' if data['enabled'] else 'disabled'}")
```

## When to Use

- Membaca nilai konfigurasi ber-label (dev/staging/prod) dari App Configuration
- Mengelola/membaca feature flag (`content_type` `application/vnd.microsoft.appconfig.ff+json`)
- Mengambil Key Vault reference (`uri`) dan resolve di runtime
- **Bukan untuk:** menyimpan secret langsung (pakai Key Vault), mengubah app settings Function/App Service, atau klien .NET/Java — pakai SDK bahasa lain.

## Alur kerja

1. `pip install azure-appconfiguration azure-identity`; siapkan store App Configuration.
2. `AzureAppConfigurationClient.from_connection_string(...)` untuk cepat, atau `(endpoint, DefaultAzureCredential())` untuk produksi.
3. `get_configuration_setting(key=..., label=...)` → `value`; ingat key saja tidak cukup, label ikut unik.
4. List dengan `list_configuration_settings(key_filter=..., label_filter=...)`; feature flag pakai `key_filter=".appconfig.featureflag/*"`.
5. Nilai feature flag adalah JSON: parse `json.loads(setting.value)`, cek `enabled` dan `conditions.client_filters`.
6. Refresh: SDK tidak auto-reload; simpan cache sendiri dan panggil `refresh`/re-read sesuai TTL.

## Perintah nyata

```bash
pip install azure-appconfiguration azure-identity
az appconfig kv list --name "$APP_CONFIG_NAME" --label Production -o table
az appconfig kv list --name "$APP_CONFIG_NAME" --key ".appconfig.featureflag/*" -o table
az appconfig kv show --name "$APP_CONFIG_NAME" --key "Db:Host" --label Production
az appconfig kv set --name "$APP_CONFIG_NAME" --key "Db:Host" --value "db.internal" --label Production
az appconfig kv delete --name "$APP_CONFIG_NAME" --key "Db:Host" --label Production --yes
```

## Jebakan

- **Key + label** yang unik; `--label` kosong = label `null`, bukan "semua label".
- Feature flag disimpan sebagai JSON string; kalau `json.loads` gagal, kemungkinan itu key biasa.
- Key Vault reference hanya JSON `{"uri": "..."}` — nilainya tidak di-resolve oleh SDK.
- Butuh RBAC data plane (`App Configuration Data Reader`); role Reader di resource group tidak cukup.
- `key_filter` wildcard didukung (`*`), tapi `label_filter` hanya bila label ada.
- Nilai bisa `None` bila label salah → jangan dianggap string "None".
- Throttling 429 saat list ribuan key: pakai pagination (`results_per_page`).

## Verifikasi

- Ambil key yang sama dengan label berbeda → nilainya harus berbeda sesuai label.
- `az appconfig kv show` dan SDK harus mengembalikan value identik.
- Uji feature flag: parse JSON, pastikan `id`/`enabled` ada, dan bandingkan 2× pembacaan.

## Sumber

- https://learn.microsoft.com/python/api/overview/azure/appconfiguration-readme
- https://learn.microsoft.com/azure/azure-app-configuration/overview
- https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/appconfiguration/azure-appconfiguration
