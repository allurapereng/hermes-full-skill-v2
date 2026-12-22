---
name: azure-communication-common-java
description: 'Use when building ACS token credentials in Java.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-communication-common-java

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-java/skills/azure-communication-common-java/SKILL.md` (sumber asli).

# Azure Communication Common (Java)

Shared authentication utilities and data structures for Azure Communication Services.

## When to Use

- Membangun klien ACS (Chat/Calling/SMS) di Java yang butuh `CommunicationTokenCredential` untuk user access token.
- Butuh auto-refresh token (proactive) atau identitas komunikasi (`CommunicationUserIdentifier`, `PhoneNumberIdentifier`, `MicrosoftTeamsUserIdentifier`).
- Bukan untuk: membuat resource ACS/Telephony (pakai `az`/ARM), penerbitan token server (pakai `azure-communication-identity`), atau klien Chat/Calling spesifik.

## Alur Kerja

1. Siapkan resource ACS + user access token dari server identitas (TTL terbatas).
2. Pilih mode: token statis (klien pendek) atau `CommunicationTokenRefreshOptions` + callback refresh (klien panjang).
3. Buat `CommunicationTokenCredential` sekali, pakai ulang untuk semua klien Chat/Calling.
4. Buat identifier sesuai jenis peserta; jaga format raw id.
5. Verifikasi token belum kedaluwarsa dan kredensial me-refresh sebelum expiry.

## Perintah Nyata

```bash
mvn dependency:get -Dartifact=com.azure:azure-communication-common:1.4.0

# cek resource ACS yang ada (resource type ARM)
az resource list --resource-type Microsoft.Communication/communicationServices -o table

# inspect payload token (tanpa verifikasi signature) untuk cek exp
python3 - <<'EOF'
import base64, json, os
p = os.environ["ACS_USER_TOKEN"].split(".")[1]
p += "=" * (-len(p) % 4)
print(json.loads(base64.urlsafe_b64decode(p)))
EOF
```

## Installation

```xml
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-communication-common</artifactId>
    <version>1.4.0</version>
</dependency>
```

## Key Concepts

| Class | Purpose |
|-------|---------|
| `CommunicationTokenCredential` | Authenticate users with ACS services |
| `CommunicationTokenRefreshOptions` | Configure automatic token refresh |
| `CommunicationUserIdentifier` | Identify ACS users |
| `PhoneNumberIdentifier` | Identify PSTN phone numbers |
| `MicrosoftTeamsUserIdentifier` | Identify Teams users |
| `UnknownIdentifier` | Generic identifier for unknown types |

## CommunicationTokenCredential

### Static Token (Short-lived Clients)

```java
import com.azure.communication.common.CommunicationTokenCredential;

// Simple static token - no refresh
String userToken = "<user-access-token>";
CommunicationTokenCredential credential = new CommunicationTokenCredential(userToken);

// Use with Chat, Calling, etc.
ChatClient chatClient = new ChatClientBuilder()
    .endpoint("https://<resource>.communication.azure.com")
    .credential(credential)
    .buildClient();
```

### Proactive Token Refresh (Long-lived Clients)

```java
import com.azure.communication.common.CommunicationTokenRefreshOptions;
import java.util.concurrent.Callable;

// Token refresher callback - called when token is about to expire
Callable<String> tokenRefresher = () -> {
    // Call your server to get a fresh token
    return fetchNewTokenFromServer();
};

// With proactive refresh
CommunicationTokenRefreshOptions refreshOptions = new CommunicationTokenRefreshOptions(tokenRefresher)
    .setRefreshProactively(true)      // Refresh before expiry
    .setInitialToken(currentToken);    // Optional initial token

CommunicationTokenCredential credential = new CommunicationTokenCredential(refreshOptions);
```

### Async Token Refresh

```java
import java.util.concurrent.CompletableFuture;

// Async token fetcher
Callable<String> asyncRefresher = () -> {
    CompletableFuture<String> future = fetchTokenAsync();
    return future.get();  // Block until token is available
};

CommunicationTokenRefreshOptions options = new CommunicationTokenRefreshOptions(asyncRefresher)
    .setRefreshProactively(true);

CommunicationTokenCredential credential = new CommunicationTokenCredential(options);
```

## Entra ID (Azure AD) Authentication

```java
import com.azure.identity.InteractiveBrowserCredentialBuilder;
import com.azure.communication.common.EntraCommunicationTokenCredentialOptions;
import java.util.Arrays;
import java.util.List;

// For Teams Phone Extensibility
InteractiveBrowserCredential entraCredential = new InteractiveBrowserCredentialBuilder()
    .clientId("<your-client-id>")
    .tenantId("<your-tenant-id>")
    .redirectUrl("<your-redirect-uri>")
    .build();

String resourceEndpoint = "https://<resource>.communication.azure.com";
List<String> scopes = Arrays.asList(
    "https://auth.msft.communication.azure.com/TeamsExtension.ManageCalls"
);

EntraCommunicationTokenCredentialOptions entraOptions =
    new EntraCommunicationTokenCredentialOptions(entraCredential, resourceEndpoint)
        .setScopes(scopes);

CommunicationTokenCredential credential = new CommunicationTokenCredential(entraOptions);
```

## Communication Identifiers

### CommunicationUserIdentifier

```java
import com.azure.communication.common.CommunicationUserIdentifier;

// Create identifier for ACS user
CommunicationUserIdentifier user = new CommunicationUserIdentifier("8:acs:resource-id_user-id");

// Get raw ID
String rawId = user.getId();
```

### PhoneNumberIdentifier

```java
import com.azure.communication.common.PhoneNumberIdentifier;

// E.164 format phone number
PhoneNumberIdentifier phone = new PhoneNumberIdentifier("+142****1234");

String phoneNumber = phone.getPhoneNumber();  // "+142****1234"
String rawId = phone.getRawId();              // "4:+142****1234"
```

### MicrosoftTeamsUserIdentifier

```java
import com.azure.communication.common.MicrosoftTeamsUserIdentifier;
import com.azure.communication.common.CommunicationCloudEnvironment;

// Teams user identifier
MicrosoftTeamsUserIdentifier teamsUser = new MicrosoftTeamsUserIdentifier("<teams-user-id>")
    .setCloudEnvironment(CommunicationCloudEnvironment.PUBLIC);
// PUBLIC | DOD | GCC_HIGH
```

### Equality and parsing

```java
import com.azure.communication.common.CommunicationIdentifier;

CommunicationIdentifier a = new CommunicationUserIdentifier("8:acs:...");
CommunicationIdentifier b = new CommunicationUserIdentifier("8:acs:...");
System.out.println(a.equals(b));   // true: bandingkan identifier, bukan referensi objek
```

## Verifikasi

```bash
mvn -q compile
mvn -q test -Dtest=CredentialTest
```

- Jalankan 2×; `equals`/`getId()` harus deterministik.
- Uji token kedaluwarsa: callback refresh harus dipanggil dan token baru dipakai.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Jebakan

- Token ACS punya masa berlaku terbatas (default 1 jam, maksimum 24 jam); token statis gagal setelah expiry.
- `setRefreshProactively(true)` butuh `initialToken` atau callback yang benar-benar mengembalikan token baru; callback yang melempar exception memutus klien.
- `CommunicationTokenCredential` aman dipakai ulang/thread-safe; jangan membuat kredensial baru per request.
- Raw ID punya prefix berbeda: `8:acs:` (ACS user), `4:+628...` (phone), `8:orgid:` (Teams); jangan potong prefix.
- `PhoneNumberIdentifier` harus E.164 (`+` + kode negara); format lokal ditolak.
- `MicrosoftTeamsUserIdentifier` default cloud environment bisa salah untuk tenant GCC/DOD; set eksplisit.
- Entra path untuk Teams Phone Extensibility butuh scope tertentu; `InteractiveBrowserCredential` tidak cocok untuk server daemon.
- Jangan log token/kredensial; jangan kirim ke endpoint selain ACS.

## Sumber

- https://learn.microsoft.com/java/api/overview/azure/communication-common-readme
- https://learn.microsoft.com/azure/communication-services/
- https://github.com/Azure/azure-sdk-for-java/tree/main/sdk/communication/azure-communication-common
- https://learn.microsoft.com/azure/communication-services/concepts/authentication
