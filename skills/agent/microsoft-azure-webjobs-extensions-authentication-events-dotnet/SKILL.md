---
name: microsoft-azure-webjobs-extensions-authentication-events-dotnet
description: "Use when Entra custom auth events run in .NET."
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# microsoft-azure-webjobs-extensions-authentication-events-dotnet

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-dotnet/skills/microsoft-azure-webjobs-extensions-authentication-events-dotnet/SKILL.md` (sumber asli).

# Microsoft.Azure.WebJobs.Extensions.AuthenticationEvents (.NET)

Azure Functions extension for handling Microsoft Entra ID custom authentication events.

## Installation

```bash
dotnet add package Microsoft.Azure.WebJobs.Extensions.AuthenticationEvents
```

**Current Version**: v1.1.0 (stable)

## Supported Events

| Event | Purpose |
|-------|---------|
| `OnTokenIssuanceStart` | Add custom claims to tokens during issuance |
| `OnAttributeCollectionStart` | Customize attribute collection UI before display |
| `OnAttributeCollectionSubmit` | Validate/modify attributes after user submission |
| `OnOtpSend` | Custom OTP delivery (SMS, email, etc.) |

## Core Workflows

### 1. Token Enrichment (Add Custom Claims)

Add custom claims to access or ID tokens during sign-in.

```csharp
using Microsoft.Azure.WebJobs;
using Microsoft.Azure.WebJobs.Extensions.AuthenticationEvents;
using Microsoft.Azure.WebJobs.Extensions.AuthenticationEvents.TokenIssuanceStart;
using Microsoft.Extensions.Logging;

public static class TokenEnrichmentFunction
{
    [FunctionName("OnTokenIssuanceStart")]
    public static WebJobsAuthenticationEventResponse Run(
        [WebJobsAuthenticationEventsTrigger] WebJobsTokenIssuanceStartRequest request,
        ILogger log)
    {
        log.LogInformation("Token issuance event for user: {UserId}", 
            request.Data?.AuthenticationContext?.User?.Id);

        // Create response with custom claims
        var response = new WebJobsTokenIssuanceStartResponse();
        
        // Add claims to the token
        response.Actions.Add(new WebJobsProvideClaimsForToken
        {
            Claims = new Dictionary<string, string>
            {
                { "customClaim1", "customValue1" },
                { "department", "Engineering" },
                { "costCenter", "CC-12345" },
                { "apiVersion", "v2" }
            }
        });

        return response;
    }
}
```

### 2. Token Enrichment with External Data

Fetch claims from external systems (databases, APIs).

```csharp
using Microsoft.Azure.WebJobs;
using Microsoft.Azure.WebJobs.Extensions.AuthenticationEvents;
using Microsoft.Azure.WebJobs.Extensions.AuthenticationEvents.TokenIssuanceStart;
using Microsoft.Extensions.Logging;
using System.Net.Http;
using System.Text.Json;

public static class TokenEnrichmentWithExternalData
{
    private static readonly HttpClient _httpClient = new();

    [FunctionName("OnTokenIssuanceStartExternal")]
    public static async Task<WebJobsAuthenticationEventResponse> Run(
        [WebJobsAuthenticationEventsTrigger] WebJobsTokenIssuanceStartRequest request,
        ILogger log)
    {
        string? userId = request.Data?.AuthenticationContext?.User?.Id;
        
        if (string.IsNullOrEmpty(userId))
        {
            log.LogWarning("No user ID in request");
            return new WebJobsTokenIssuanceStartResponse();
        }

        // Fetch user data from external API
        var userProfile = await GetUserProfileAsync(userId);
        
        var response = new WebJobsTokenIssuanceStartResponse();
        response.Actions.Add(new WebJobsProvideClaimsForToken
        {
            Claims = new Dictionary<string, string>
            {
                { "employeeId", userProfile.EmployeeId },
                { "department", userProfile.Department },
                { "roles", string.Join(",", userProfile.Roles) }
            }
        });

        return response;
    }

    private static async Task<UserProfile> GetUserProfileAsync(string userId)
    {
        var response = await _httpClient.GetAsync($"https://api.example.com/users/{userId}");
        response.EnsureSuccessStatusCode();
        var json = await response.Content.ReadAsStringAsync();
        return JsonSerializer.Deserialize<UserProfile>(json)!;
    }
}

public record UserProfile(string EmployeeId, string Department, string[] Roles);
```

### 3. Attribute Collection - Customize UI (Start Event)

Customize the attribute collection page before it's displayed.

```csharp
using Microsoft.Azure.WebJobs;
using Microsoft.Azure.WebJobs.Extensions.AuthenticationEvents;
using Microsoft.Azure.WebJobs.Extensions.AuthenticationEvents.Framework;
using Microsoft.Extensions.Logging;

public static class AttributeCollectionStartFunc

## Pemicu

- Menambah custom claim ke token lewat event `OnTokenIssuanceStart` di Azure Functions .NET.
- Mengkustomisasi/validasi atribut pendaftaran (`OnAttributeCollectionStart`/`Submit`) atau OTP sendiri (`OnOtpSend`).
- Event Entra memanggil fungsi tapi claim tidak muncul, respons 500, atau `UserId` null di log.

**Bukan untuk:** aplikasi .NET yang hanya memakai Microsoft Graph / Identity client (`azure-identity-dotnet`); bahasa selain .NET; mengatur user flow Entra tanpa kode.

## When to Use

- mengerjakan microsoft azure webjobs extensions authentication events dotnet
- butuh prosedur cepat yang sudah terbukti


## Alur kerja

1. Tambah paket `Microsoft.Azure.WebJobs.Extensions.AuthenticationEvents` (1.1.x stable).
2. Pilih event dan tulis function dengan `[WebJobsAuthenticationEventsTrigger]`.
3. Token issuance: kembalikan `WebJobsTokenIssuanceStartResponse` berisi `WebJobsProvideClaimsForToken` (Claims = `Dictionary<string,string>`).
4. Set app settings `AuthenticationEvents__AudienceAppId` dan `AuthenticationEvents__AuthorityUrl` (workforce: `login.microsoftonline.com/<tenant>`; external: `<domain>.ciamlogin.com/<tenant>`).
5. Daftarkan custom authentication extension di Entra (Enterprise applications → Custom authentication extensions) dengan event yang sama.
6. Jalankan lokal, minta token baru, decode JWT, pastikan claim muncul; cek log function untuk payload masuk.
7. Ulangi dengan user/klaim kosong untuk memastikan jalur gagal tidak melempar exception.

## Perintah nyata

```bash
dotnet add package Microsoft.Azure.WebJobs.Extensions.AuthenticationEvents --version 1.1.0
dotnet build
func start --port 7071
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:7071/api/OnTokenIssuanceStart
python3 -c "import base64,json,sys; p=sys.argv[1].split('.')[1]; print(json.loads(base64.urlsafe_b64decode(p+'='*(-len(p)%4))))" "$ID_TOKEN"
az functionapp config appsettings list -g <rg> -n <fn> \
  --query "[?contains(name,'AuthenticationEvents')].{name:name,value:value}" -o table
```

## Jebakan

- Authority URL beda untuk workforce vs external tenant; salah domain = extension tidak pernah terpanggil.
- `request.Data?.AuthenticationContext?.User?.Id` bisa null → kembalikan respons kosong, jangan `throw`.
- `Claims` bertipe string→string; nilai non-string harus dikonversi dulu.
- Event attribute collection berjalan di tengah alur login: jangan panggil API lambat, timeout membatalkan pendaftaran.
- Endpoint harus bisa dijangkau Entra (publik), bukan localhost.
- Respons harus tipe yang sama dengan event; tipe salah → 500 tanpa petunjuk jelas.
- Paket 1.1.0 stable; jangan campur dengan SDK beta tanpa pin versi.

## Verifikasi
- Jalankan 2× perintah kunci; hasil harus stabil.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Rujukan
- Sumber: `microsoft/skills` — `.github/plugins/azure-sdk-dotnet/skills/microsoft-azure-webjobs-extensions-authentication-events-dotnet/SKILL.md`

## Sumber

- https://learn.microsoft.com/en-us/entra/identity-platform/custom-extension-overview — daftar event dan matriks tenant
- https://learn.microsoft.com/en-us/entra/identity-platform/custom-extension-tokenissuancestart-setup — app settings dan contoh function
- https://www.nuget.org/packages/Microsoft.Azure.WebJobs.Extensions.AuthenticationEvents — versi paket NuGet
- https://github.com/Azure/azure-sdk-for-net/tree/main/sdk/entra/Microsoft.Azure.WebJobs.Extensions.AuthenticationEvents — sumber SDK dan sampel
