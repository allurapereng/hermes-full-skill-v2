# Communication Services — SMS & panggilan (java)

## SMS

```xml
<dependency><groupId>com.azure</groupId><artifactId>azure-communication-sms</artifactId>
  <version>1.2.0</version></dependency>
```
```java
SmsClient c = new SmsClientBuilder()
    .endpoint("https://<resource>.communication.azure.com")
    .credential(new DefaultAzureCredentialBuilder().build()).buildClient();  // rekomendasi
// connection string: .connectionString("<conn>"); kunci: .credential(new AzureKeyCredential(key))
SmsAsyncClient ac = new SmsClientBuilder().connectionString("<conn>").buildAsyncClient();
```
```java
SmsSendResult r = c.send("+142****0100", "+142****1234", "Kode verifikasi 123456");
System.out.println(r.isSuccessful() + " " + r.getHttpStatusCode() + " " + r.getErrorMessage());
```
Batch + opsi:
```java
SmsSendOptions opt = new SmsSendOptions().setDeliveryReportEnabled(true).setTag("order-12345");
for (SmsSendResult r : c.sendWithResponse(from, Arrays.asList(t1, t2), "Flash sale", opt, Context.NONE).getValue())
    if (!r.isSuccessful()) System.out.println(r.getTo() + " " + r.getErrorMessage());
```

- Nomor **wajib E.164** (`+<kode negara><nomor>`).
- Periksa `isSuccessful()` **per penerima**; 429 → retry backoff.
- Delivery report dikirim lewat Event Grid (`Microsoft.Communication.SMSDeliveryReportReceived`);
  korelasikan `messageId` + `tag` dari hasil kirim.
- Kirim massal: satu panggilan daftar penerima, bukan loop satu-satu.

## Call Automation (pengganti Calling Server)

`azure-communication-callingserver` **deprecated** (1.0.0-beta.5) → migrasi ke
`azure-communication-callautomation` 1.6.0.

```java
// LAMA
CallingServerClient legacy = new CallingServerClientBuilder().connectionString(cs).buildClient();
// BARU
CallAutomationClient client = new CallAutomationClientBuilder().connectionString(cs).buildClient();
```

Kelas lama → baru: `CallingServerClient`→`CallAutomationClient`,
`StartRecordingOptions`→`StartRecordingOptions` (paket callautomation), `serverCallId` tetap.
Rekaman lama:
```java
StartCallRecordingResult r = legacy.startRecording(new StartRecordingOptions(serverCallId)
    .setRecordingStateCallbackUri(callbackUri));
legacy.pauseRecording(r.getRecordingId()); legacy.resumeRecording(r.getRecordingId());
legacy.stopRecording(r.getRecordingId());
```
Cakupan sama di API baru: panggilan keluar, jawab masuk, rekam, DTMF, TTS/STT, tambah/hapus
peserta, transfer. Untuk kode baru selalu pakai Call Automation, bukan callingserver.
