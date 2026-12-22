---
name: azure-security-keyvault-keys-dotnet
description: 'Use when creating and rotating Key Vault keys in .NET.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-security-keyvault-keys-dotnet

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-dotnet/skills/azure-security-keyvault-keys-dotnet/SKILL.md` (sumber asli).

# Azure.Security.KeyVault.Keys (.NET)

Client library for managing cryptographic keys in Azure Key Vault and Managed HSM.

## Installation

```bash
dotnet add package Azure.Security.KeyVault.Keys
dotnet add package Azure.Identity
```

**Current Version**: 4.7.0 (stable)

## Environment Variables

```bash
KEY_VAULT_NAME=<your-key-vault-name>  # Required: Key Vault name
AZURE_KEYVAULT_URL=https://<vault-name>.vault.azure.net  # Optional: full Key Vault URL
AZURE_TOKEN_CREDENTIALS=prod  # Required only if DefaultAzureCredential is used in production
```

## Client Hierarchy

```
KeyClient (key management)
├── CreateKey / CreateRsaKey / CreateEcKey
├── GetKey / GetKeys
├── UpdateKeyProperties
├── DeleteKey / PurgeDeletedKey
├── BackupKey / RestoreKey
└── GetCryptographyClient() → CryptographyClient

CryptographyClient (cryptographic operations)
├── Encrypt / Decrypt
├── WrapKey / UnwrapKey
├── Sign / Verify
└── SignData / VerifyData

KeyResolver (key resolution)
└── Resolve(keyId) → CryptographyClient
```

## Authentication

### Microsoft Entra Token Credential

```csharp
using Azure.Identity;
using Azure.Security.KeyVault.Keys;

var keyVaultName = Environment.GetEnvironmentVariable("KEY_VAULT_NAME");
var kvUri = $"https://{keyVaultName}.vault.azure.net";

// Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
var credential = new DefaultAzureCredential(
    DefaultAzureCredential.DefaultEnvironmentVariableName
);
// Or use a specific credential directly in production:
// See https://learn.microsoft.com/dotnet/api/overview/azure/identity-readme?view=azure-dotnet#credential-classes
// var credential = new ManagedIdentityCredential();
var client = new KeyClient(new Uri(kvUri), credential);
```

### Service Principal

```csharp
var credential = new ClientSecretCredential(
    tenantId: "<tenant-id>",
    clientId: "<client-id>",
    clientSecret: "<client-secret>");

var client = new KeyClient(new Uri(kvUri), credential);
```

## Key Management

### Create Keys

```csharp
// Create RSA key
KeyVaultKey rsaKey = await client.CreateKeyAsync("my-rsa-key", KeyType.Rsa);
Console.WriteLine($"Created key: {rsaKey.Name}, Type: {rsaKey.KeyType}");

// Create RSA key with options
var rsaOptions = new CreateRsaKeyOptions("my-rsa-key-2048")
{
    KeySize = 2048,
    HardwareProtected = false, // true for HSM-backed
    ExpiresOn = DateTimeOffset.UtcNow.AddYears(1),
    NotBefore = DateTimeOffset.UtcNow,
    Enabled = true
};
rsaOptions.KeyOperations.Add(KeyOperation.Encrypt);
rsaOptions.KeyOperations.Add(KeyOperation.Decrypt);

KeyVaultKey rsaKey2 = await client.CreateRsaKeyAsync(rsaOptions);

// Create EC key
var ecOptions = new CreateEcKeyOptions("my-ec-key")
{
    CurveName = KeyCurveName.P256,
    HardwareProtected = true // HSM-backed
};
KeyVaultKey ecKey = await client.CreateEcKeyAsync(ecOptions);

// Create Oct (symmetric) key for wrap/unwrap
var octOptions = new CreateOctKeyOptions("my-oct-key")
{
    KeySize = 256,
    HardwareProtected = true
};
KeyVaultKey octKey = await client.CreateOctKeyAsync(octOptions);
```

### Retrieve Keys

```csharp
// Get specific key (latest version)
KeyVaultKey key = await client.GetKeyAsync("my-rsa-key");
Console.WriteLine($"Key ID: {key.Id}");
Console.WriteLine($"Key Type: {key.KeyType}");
Console.WriteLine($"Version: {key.Properties.Version}");

// Get specific version
KeyVaultKey keyVersion = await client.GetKeyAsync("my-rsa-key", "version-id");

// List all keys
await foreach (KeyProperties keyProps in client.GetPropertiesOfKeysAsync())
{
    Console.WriteLine($"Key: {keyProps.Name}, Enabled: {keyProps.Enabled}");
}

// List key versions
await foreach (KeyProperties version in client.GetPropertiesOfKeyVersionsAsync("my-rsa-key"))
{
    Console.WriteLine($"Version: {version.Version}, Created: {version.CreatedOn}");
}
```

### Update Key Properties

```csharp
KeyVaultKey key = await client.GetKeyAsync("my-rsa-key");

key.Properties.ExpiresOn = DateTimeOffset.UtcNow.AddYears(2);
key.Properties.Tags["environment"] = "production";

KeyVaultKey updatedKey = await client.UpdateKeyPropertiesAsync(key.Properties);
```

### Delete and Purge Keys

```csharp
// Start delete operation
DeleteKeyOperation operation = await client.StartDeleteKeyAsync("my-rsa-key");
await operation.WaitForCompletionAsync();

// Purge hanya bila soft-delete protection dimatikan
// await client.PurgeDeletedKeyAsync("my-rsa-key");
```

## When to Use — kapan dipakai

- Membuat, mengambil, mengubah, menghapus, atau mem-purge key RSA/EC/Oct di Azure Key Vault lewat .NET.
- Butuh wrap/unwrap, sign/verify, atau enkripsi dengan key yang tersimpan di vault (CryptographyClient).
- Merancang rotasi key dan perlu paham versi key, soft-delete, atau purge protection.
- Bukan untuk: menyimpan secret (`Azure.Security.KeyVault.Secrets`) atau sertifikat (`Azure.Security.KeyVault.Certificates`); bukan juga operasi data-plane non-kripto.

## Alur kerja

1. Tentukan vault URI (`https://<vault>.vault.azure.net`) dan credential; pastikan principal punya role RBAC yang tepat.
2. `dotnet add package Azure.Security.KeyVault.Keys` + `Azure.Identity`.
3. Buat `KeyClient(new Uri(kvUri), credential)`; untuk tipe spesifik pakai `CreateRsaKeyAsync`/`CreateEcKeyAsync`/`CreateOctKeyAsync` dengan `KeySize`, `CurveName`, `HardwareProtected`, `ExpiresOn`, `KeyOperations`.
4. Ambil key/versi lewat `GetKeyAsync(nama)` atau `GetKeyAsync(nama, versi)`; list dengan `GetPropertiesOfKeysAsync()`.
5. Operasi kripto (wrap/unwrap/sign/verify) lewat `CryptographyClient` dari `key.Id`, bukan KeyClient.
6. Rotasi: buat versi baru, lalu baru pindahkan pemakai; hapus = soft-delete, purge terpisah.

## Perintah

```bash
dotnet add package Azure.Security.KeyVault.Keys
dotnet add package Azure.Identity
az keyvault key list --vault-name "$KV_NAME" -o table
az keyvault key show --vault-name "$KV_NAME" --name "$KEY_NAME" --query kid -o tsv
az keyvault key create --vault-name "$KV_NAME" --name "$KEY_NAME" --kty RSA --size 2048
az keyvault key delete --vault-name "$KV_NAME" --name "$KEY_NAME"
az keyvault key purge --vault-name "$KV_NAME" --name "$KEY_NAME"
```

## Jebakan

- Soft-delete aktif secara default; setelah delete, nama key tertahan sampai di-purge.
- Purge protection membuat `PurgeDeletedKeyAsync` ditolak sampai retention period lewat — jangan retry buta.
- `HardwareProtected = true` butuh SKU Premium/Managed HSM; di Standard akan gagal.
- Key Oct (symmetric) hanya untuk wrap/unwrap; jangan harap bisa sign/verify seperti RSA/EC.
- KeyClient = control plane (buat/ambil/ubah). Operasi kripto ada di `CryptographyClient`.
- Data lama yang dienkripsi dengan versi N harus didekripsi dengan versi N; jangan selalu pakai key terbaru.
- Role `Key Vault Crypto Officer` untuk kelola key; `Key Vault Crypto User` untuk pakai — beda izin.
- Secret dan certificate paketnya beda; jangan paksa KeyClient untuk keduanya.

## Verifikasi

- `az keyvault key show` 2×: kid dan versi stabil; cocokkan dengan `key.Id` dari kode.
- Roundtrip wrap/unwrap atau sign/verify lewat CryptographyClient harus berhasil, dan verifikasi dengan public key.
- Uji purge saat purge protection aktif — harus ditolak dengan jelas.

## Sumber

- https://learn.microsoft.com/en-us/dotnet/api/overview/azure/security.keyvault.keys-readme
- https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide
- https://learn.microsoft.com/en-us/azure/key-vault/keys/about-keys
- https://github.com/Azure/azure-sdk-for-net/blob/main/sdk/keyvault/Azure.Security.KeyVault.Keys/README.md
