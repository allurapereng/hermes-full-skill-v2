---
name: azure-communication-sms-java
description: 'Use when sending SMS via Azure Communication Java.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-communication-sms-java

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-java/skills/azure-communication-sms-java/SKILL.md` (sumber asli).

# Azure Communication SMS (Java)

Send SMS messages to single or multiple recipients with delivery reporting.

## Installation

```xml
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-communication-sms</artifactId>
    <version>1.2.0</version>
</dependency>
```

## Client Creation

```java
import com.azure.communication.sms.SmsClient;
import com.azure.communication.sms.SmsClientBuilder;
import com.azure.core.credential.TokenCredential;
import com.azure.identity.AzureIdentityEnvVars;
import com.azure.identity.DefaultAzureCredentialBuilder;
import com.azure.identity.ManagedIdentityCredentialBuilder;

// Local dev: DefaultAzureCredential. Production: set AZURE_TOKEN_CREDENTIALS=prod or AZURE_TOKEN_CREDENTIALS=<specific_credential>
TokenCredential credential = new DefaultAzureCredentialBuilder()
    .requireEnvVars(AzureIdentityEnvVars.AZURE_TOKEN_CREDENTIALS)
    .build();
// Or use a specific credential directly in production:
// See https://learn.microsoft.com/java/api/overview/azure/identity-readme?view=azure-java-stable#credential-classes
// TokenCredential credential = new ManagedIdentityCredentialBuilder().build();

// With DefaultAzureCredential (recommended)
SmsClient smsClient = new SmsClientBuilder()
    .endpoint("https://<resource>.communication.azure.com")
    .credential(credential)
    .buildClient();

// With connection string
SmsClient smsClient = new SmsClientBuilder()
    .connectionString("<connection-string>")
    .buildClient();

// With AzureKeyCredential
import com.azure.core.credential.AzureKeyCredential;

SmsClient smsClient = new SmsClientBuilder()
    .endpoint("https://<resource>.communication.azure.com")
    .credential(new AzureKeyCredential("<access-key>"))
    .buildClient();

// Async client
SmsAsyncClient smsAsyncClient = new SmsClientBuilder()
    .connectionString("<connection-string>")
    .buildAsyncClient();
```

## Send SMS to Single Recipient

```java
import com.azure.communication.sms.models.SmsSendResult;

// Simple send
SmsSendResult result = smsClient.send(
    "+14255550100",      // From (your ACS phone number)
    "+14255551234",      // To
    "Your verification code is 123456");

System.out.println("Message ID: " + result.getMessageId());
System.out.println("To: " + result.getTo());
System.out.println("Success: " + result.isSuccessful());

if (!result.isSuccessful()) {
    System.out.println("Error: " + result.getErrorMessage());
    System.out.println("Status: " + result.getHttpStatusCode());
}
```

## Send SMS to Multiple Recipients

```java
import com.azure.communication.sms.models.SmsSendOptions;
import java.util.Arrays;
import java.util.List;

List<String> recipients = Arrays.asList(
    "+14255551111",
    "+14255552222",
    "+14255553333"
);

// With options
SmsSendOptions options = new SmsSendOptions()
    .setDeliveryReportEnabled(true)
    .setTag("marketing-campaign-001");

Iterable<SmsSendResult> results = smsClient.sendWithResponse(
    "+14255550100",      // From
    recipients,          // To list
    "Flash sale! 50% off today only.",
    options,
    Context.NONE
).getValue();

for (SmsSendResult result : results) {
    if (result.isSuccessful()) {
        System.out.println("Sent to " + result.getTo() + ": " + result.getMessageId());
    } else {
        System.out.println("Failed to " + result.getTo() + ": " + result.getErrorMessage());
    }
}
```

## Send Options

```java
SmsSendOptions options = new SmsSendOptions();

// Enable delivery reports (sent via Event Grid)
options.setDeliveryReportEnabled(true);

// Add custom tag for tracking
options.setTag("order-confirmation-12345");
```

## Response Handling

```java
import com.azure.core.http.rest.Response;

Response<Iterable<SmsSendResult>> response = smsClient.sendWithResponse(
    "+14255550100",
    Arrays.asList("+14255551234"),
    "Hello!",
    new SmsSendOptions().setDeliveryReportEnabled(true),
    Context.NONE
);

// Check HTTP response
System.out.println("Status code: " + response.getStatusCode());
System.out.println("Headers: " + response.getHeaders());

// Process results
for (SmsSendResult result : response.getValue()) {
    System.out.println("Message ID: " + result.getMessageId());
    System.out.println("Successful: " + result.isSuccessful());
    
    if (!result.isSuccessful()) {
        System.out.println("Error: " + result.getErrorMessage());
        System.out.println("Status: " + result.getHttpStatusCode());
    }
}
```

## When to Use

- Mengirim SMS satu atau banyak penerima dari layanan Java (OTP, notifikasi)
- Membaca status per penerima (`SmsSendResult`) dan menandai kampanye lewat tag
- Mendiagnosis pengiriman SMS gagal (HTTP status, error message, nomor pengirim)
- **Bukan untuk:** email, chat, atau WhatsApp (pakai SDK/komponen lain), provisioning nomor telepon, atau klien Python/.NET.

## Alur kerja

1. Siapkan resource Communication Services + nomor SMS-enabled; ambil connection string atau endpoint.
2. Pilih autentikasi: `DefaultAzureCredential`/managed identity untuk produksi, connection string untuk cepat.
3. Kirim satu penerima dengan `send(...)`, lalu periksa `isSuccessful()`, `getMessageId()`, `getHttpStatusCode()`.
4. Untuk broadcast pakai `sendWithResponse(from, recipients, message, options, Context.NONE)` dan iterasi hasil per penerima.
5. Aktifkan `setDeliveryReportEnabled(true)` + `setTag(...)`; laporan pengiriman datang lewat Event Grid (bukan polling).
6. Simpan `messageId` untuk korelasi laporan dan tiket dukungan.

## Perintah nyata

```bash
mvn -q dependency:tree -Dincludes=com.azure:azure-communication-sms
az communication sms send --sender "+14255550100" \
  --recipient "+14255550101" --message "Kode verifikasi: 123456" \
  --connection-string "$ACS_CONNECTION_STRING"
az communication phonenumber list --connection-string "$ACS_CONNECTION_STRING" -o table
mvn -q compile
```

## Jebakan

- Nomor pengirim harus **SMS-enabled** di resource ACS yang sama; toll-free perlu verifikasi, alphanumeric sender ID tidak berlaku di US/Kanada.
- `sendWithResponse` mengembalikan iterable; **satu penerima bisa gagal** tanpa exception — selalu cek `isSuccessful()` per hasil.
- Delivery report tidak bisa di-poll; hanya lewat Event Grid, dan hanya bila `setDeliveryReportEnabled(true)`.
- Pesan >160 karakter dipecah jadi beberapa segmen (biaya & urutan bisa berubah).
- 429 karena rate limit per nomor; retry dengan backoff, jangan loop tanpa jeda.
- `Context.NONE` sering terlupa di overload `sendWithResponse` — compile error membingungkan.

## Verifikasi

- Kirim ke nomor uji sendiri 2×, cetak `messageId` + `isSuccessful()`; keduanya harus sukses.
- Kirim ke format nomor salah → harus `isSuccessful()==false` dengan `httpStatusCode` 4xx, bukan exception.
- Cek Event Grid menerima delivery report bertag sama untuk pesan yang sukses.

## Sumber

- https://learn.microsoft.com/java/api/overview/azure/communication-sms-readme
- https://learn.microsoft.com/azure/communication-services/quickstarts/sms/send
- https://github.com/Azure/azure-sdk-for-java/tree/main/sdk/communication/azure-communication-sms
