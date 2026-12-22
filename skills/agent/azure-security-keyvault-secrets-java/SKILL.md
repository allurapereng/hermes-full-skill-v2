---
name: azure-security-keyvault-secrets-java
description: 'Use when Java reads or writes Azure Key Vault secrets.'
vendor: impor-microsoft
version: 1.1.0
author: hermes
license: MIT
tags: [azure, keyvault, secrets, java, security, rotation]
triggers: [key vault secrets java, SecretClient java, simpan secret azure, rotasi secret keyvault]
dependencies: [azure-identity]
metadata:
  hermes:
    category: agent
    tags: [azure, keyvault, secrets, java, security, rotation]
    related_skills: [azure-security-keyvault-keys-java, azure-appconfiguration-java]
---

# azure-security-keyvault-secrets-java

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-java/skills/azure-security-keyvault-secrets-java/SKILL.md` (sumber asli).

# Azure Key Vault Secrets (Java)

Securely store and manage secrets like passwords, API keys, and connection strings.

## Installation

```xml
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-security-keyvault-secrets</artifactId>
    <version>4.9.0</version>
</dependency>
```

## Client Creation

```java
import com.azure.core.credential.TokenCredential;
import com.azure.identity.AzureIdentityEnvVars;
import com.azure.identity.DefaultAzureCredentialBuilder;
import com.azure.identity.ManagedIdentityCredentialBuilder;
import com.azure.security.keyvault.secrets.SecretClient;
import com.azure.security.keyvault.secrets.SecretClientBuilder;

// Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
TokenCredential credential = new DefaultAzureCredentialBuilder()
    .requireEnvVars(AzureIdentityEnvVars.AZURE_TOKEN_CREDENTIALS)
    .build();
// Or use a specific credential directly in production:
// See https://learn.microsoft.com/java/api/overview/azure/identity-readme?view=azure-java-stable#credential-classes
// TokenCredential credential = new ManagedIdentityCredentialBuilder().build();

// Sync client
SecretClient secretClient = new SecretClientBuilder()
    .vaultUrl("https://<vault-name>.vault.azure.net")
    .credential(credential)
    .buildClient();

// Async client
SecretAsyncClient secretAsyncClient = new SecretClientBuilder()
    .vaultUrl("https://<vault-name>.vault.azure.net")
    .credential(credential)
    .buildAsyncClient();
```

## Create/Set Secret

```java
import com.azure.security.keyvault.secrets.models.KeyVaultSecret;

// Simple secret
KeyVaultSecret secret = secretClient.setSecret("database-password", "P@ssw0rd123!");
System.out.println("Secret name: " + secret.getName());
System.out.println("Secret ID: " + secret.getId());

// Secret with options
KeyVaultSecret secretWithOptions = secretClient.setSecret(
    new KeyVaultSecret("api-key", "sk_live_abc123xyz")
        .setProperties(new SecretProperties()
            .setContentType("application/json")
            .setExpiresOn(OffsetDateTime.now().plusYears(1))
            .setNotBefore(OffsetDateTime.now())
            .setEnabled(true)
            .setTags(Map.of(
                "environment", "production",
                "service", "payment-api"
            ))
        )
);
```

## Get Secret

```java
// Get latest version
KeyVaultSecret secret = secretClient.getSecret("database-password");
String value = secret.getValue();
System.out.println("Secret value: " + value);

// Get specific version
KeyVaultSecret specificVersion = secretClient.getSecret("database-password", "<version-id>");

// Get only properties (no value)
SecretProperties props = secretClient.getSecret("database-password").getProperties();
System.out.println("Enabled: " + props.isEnabled());
System.out.println("Created: " + props.getCreatedOn());
```

## Update Secret Properties

```java
// Get secret
KeyVaultSecret secret = secretClient.getSecret("api-key");

// Update properties (cannot update value - create new version instead)
secret.getProperties()
    .setEnabled(false)
    .setExpiresOn(OffsetDateTime.now().plusMonths(6))
    .setTags(Map.of("status", "rotating"));

SecretProperties updated = secretClient.updateSecretProperties(secret.getProperties());
System.out.println("Updated: " + updated.getUpdatedOn());
```

## List Secrets

```java
import com.azure.core.util.paging.PagedIterable;
import com.azure.security.keyvault.secrets.models.SecretProperties;

// List all secrets (properties only, no values)
for (SecretProperties secretProps : secretClient.listPropertiesOfSecrets()) {
    System.out.println("Secret: " + secretProps.getName());
    System.out.println("  Enabled: " + secretProps.isEnabled());
    System.out.println("  Created: " + secretProps.getCreatedOn());
    System.out.println("  Content-Type: " + secretProps.getContentType());
    
    // Get value if needed
    if (secretProps.isEnabled()) {
        KeyVaultSecret fullSecret = secretClient.getSecret(secretProps.getName());
        System.out.println("  Value: " + fullSecret.getValue().substring(0, 5) + "...");
    }
}

// List versions of a secret
for (SecretProperties version : secretClient.listPropertiesOfSecretVersion
```

## When to Use
- Membuat, mengambil, atau mengubah secret dari Java dengan `SecretClient`/`SecretAsyncClient`.
- Butuh `setSecret`, `getSecret(name, version)`, `listPropertiesOfSecrets`, atau update properties (enabled/expiry/tags).
- Rotasi secret: buat versi baru, bukan menimpa nilai.

Bukan untuk: Key Vault keys (`azure-security-keyvault-keys`), certificates (`azure-security-keyvault-certificates`), atau config non-rahasia (`azure-appconfiguration-java`).

## Alur kerja
1. Dependency `com.azure:azure-security-keyvault-secrets:4.9.0`.
2. Auth `DefaultAzureCredentialBuilder().requireEnvVars(AzureIdentityEnvVars.AZURE_TOKEN_CREDENTIALS)`; lokal `az login`.
3. `SecretClientBuilder().vaultUrl("https://<vault>.vault.azure.net").credential(cred).buildClient()`.
4. `setSecret(name, value)` → versi baru; `getSecret(name)` → versi terbaru; `getSecret(name, versionId)`.
5. Properties: `getProperties()`, `updateSecretProperties(...)`; list hanya properties (tanpa nilai).
6. Beri akses RBAC `Key Vault Secrets User` (baca) / `Key Vault Secrets Officer` (tulis).

## Perintah nyata
```bash
az keyvault secret set --vault-name <vault> --name db-password --value "$DB_PASS"
az keyvault secret show --vault-name <vault> --name db-password --query value -o tsv
az keyvault secret list --vault-name <vault> --query "[].name" -o tsv
az keyvault secret set --vault-name <vault> --name db-password --value "$NEW_PASS"  # versi baru
mvn -q -DskipTests package
```
```java
SecretClient client = new SecretClientBuilder()
    .vaultUrl("https://<vault>.vault.azure.net")
    .credential(new DefaultAzureCredentialBuilder().build())
    .buildClient();
KeyVaultSecret s = client.setSecret("api-key", "***");
System.out.println(s.getProperties().getVersion());
```

## Jebakan
- `updateSecretProperties` tidak bisa mengubah nilai; nilai baru = `setSecret` (versi baru).
- `listPropertiesOfSecrets` tidak mengembalikan nilai; harus `getSecret` per nama (biaya/rate).
- Soft-delete aktif: nama yang dihapus tidak langsung bisa dipakai ulang sampai purge/retensi selesai.
- Vault RBAC vs access policy: tanpa role assignment → 403 Forbidden.
- `getSecret` memanggil jaringan; jangan di loop panas — cache dengan TTL.
- Jangan log `secret.getValue()`; masking saja.
- Vault URL harus `https://<name>.vault.azure.net`, bukan `management.azure.com`.

## Verifikasi
- `az keyvault secret show` mengembalikan nilai setelah `setSecret`.
- `client.getSecret(name)` di Java mengembalikan nama/versi sama dengan CLI.
- `listPropertiesOfSecrets` memuat nama yang baru dibuat.
- Ulang 2× `getSecret` → nilai sama (versi sama).

## Sumber
- https://learn.microsoft.com/en-us/java/api/overview/azure/security-keyvault-secrets-readme
- https://learn.microsoft.com/en-us/azure/key-vault/secrets/about-secrets
- https://github.com/Azure/azure-sdk-for-java/tree/main/sdk/keyvault/azure-security-keyvault-secrets
