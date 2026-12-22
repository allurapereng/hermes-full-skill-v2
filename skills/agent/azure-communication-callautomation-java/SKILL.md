---
name: azure-communication-callautomation-java
description: "Use when building ACS IVR and call flows in Java."
vendor: impor-microsoft
version: 1.1.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-communication-callautomation-java

> Isi teknis diambil ulang utuh dari `microsoft/skills :: .github/plugins/azure-sdk-java/skills/azure-communication-callautomation-java/SKILL.md` (sumber asli).
> Bagian pemicu, alur kerja, perintah, jebakan, verifikasi, dan sumber ditambahkan untuk Hermes.

Build server-side call automation workflows including IVR systems, call routing, recording, and AI-powered interactions.

## When to Use

- Membuat panggilan keluar PSTN/ACS, menjawab panggilan masuk dari event Event Grid, atau mengalihkan panggilan.
- Membangun IVR: play TTS/file audio, recognize DTMF atau speech, rekam panggilan.
- Menangani callback `CallConnected`, `RecognizeCompleted`, `PlayCompleted` di webhook.

- **Bukan untuk:** mengirim SMS (pakai `azure-communication-sms-java`) atau panggilan dari browser/WebRTC (pakai ACS Calling SDK di klien).


## Alur Kerja

1. Tambahkan dependency `azure-communication-callautomation` (1.8.2 per Des 2026).
2. Buat `CallAutomationClient` dengan connection string atau `DefaultAzureCredential`.
3. Sediakan endpoint webhook HTTPS publik; daftarkan URL itu sebagai `callbackUrl`.
4. Untuk panggilan masuk: parse event Event Grid dengan `CallAutomationEventParser`, ambil `incomingCallContext`, lalu `answerCall`.
5. Untuk panggilan keluar: susun `CreateCallOptions` (source user ACS + target + caller id PSTN).
6. Kendalikan media lewat `CallConnection.getCallMedia()`: `play(...)`, `startRecognizing(...)`.
7. Tutup alur: `terminate()` dan hentikan rekaman; log `callConnectionId` untuk korelasi.

## Perintah

```bash
mvn -q dependency:get -Dartifact=com.azure:azure-communication-callautomation:1.8.2
mvn -q -DskipTests package
java -version
printenv | grep -E "COMMUNICATION_SERVICES|AZURE_TOKEN_CREDENTIALS"
curl -sS -o /dev/null -w "%{http_code}\n" https://<app-anda>/api/callbacks   # harus 200/405, bukan 404
```

## Jebakan

- `callbackUrl` harus HTTPS yang bisa dijangkau Azure; `localhost` tidak akan pernah menerima event.
- Event Event Grid datang sebagai `EventGridEvent`; ambil `data.incomingCallContext`, bukan field di root.
- `DefaultAzureCredentialBuilder().requireEnvVars(AZURE_TOKEN_CREDENTIALS)` melempar error bila env tidak diset di produksi.
- `CreateCallOptions` source untuk panggilan ACS harus `CommunicationUserIdentifier`; `sourceCallerId` hanya untuk PSTN.
- Hasil recognition tidak dikembalikan oleh `startRecognizing`; tunggu event `RecognizeCompleted` di webhook.
- Versi di Maven Search kadang basi (1.4.0); `maven-metadata.xml` repo1 menunjukkan 1.8.2.
- Webhook harus idempoten: event bisa dikirim ulang, jadi simpan `callConnectionId` + event id.

---

## Installation

```xml
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-communication-callautomation</artifactId>
    <version>1.6.0</version>
</dependency>
```

## Client Creation

```java
import com.azure.communication.callautomation.CallAutomationClient;
import com.azure.communication.callautomation.CallAutomationClientBuilder;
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

// With DefaultAzureCredential
CallAutomationClient client = new CallAutomationClientBuilder()
    .endpoint("https://<resource>.communication.azure.com")
    .credential(credential)
    .buildClient();

// With connection string
CallAutomationClient client = new CallAutomationClientBuilder()
    .connectionString("<connection-string>")
    .buildClient();
```

## Key Concepts

| Class | Purpose |
|-------|---------|
| `CallAutomationClient` | Make calls, answer/reject incoming calls, redirect calls |
| `CallConnection` | Actions in established calls (add participants, terminate) |
| `CallMedia` | Media operations (play audio, recognize DTMF/speech) |
| `CallRecording` | Start/stop/pause recording |
| `CallAutomationEventParser` | Parse webhook events from ACS |

## Create Outbound Call

```java
import com.azure.communication.callautomation.models.*;
import com.azure.communication.common.CommunicationUserIdentifier;
import com.azure.communication.common.PhoneNumberIdentifier;

// Call to PSTN number
PhoneNumberIdentifier target = new PhoneNumberIdentifier("+14255551234");
PhoneNumberIdentifier caller = new PhoneNumberIdentifier("+14255550100");

CreateCallOptions options = new CreateCallOptions(
    new CommunicationUserIdentifier("<user-id>"),  // Source
    List.of(target))                                // Targets
    .setSourceCallerId(caller)
    .setCallbackUrl("https://your-app.com/api/callbacks");

CreateCallResult result = client.createCall(options);
String callConnectionId = result.getCallConnectionProperties().getCallConnectionId();
```

## Answer Incoming Call

```java
// From Event Grid webhook - IncomingCall event
String incomingCallContext = "<incoming-call-context-from-event>";

AnswerCallOptions options = new AnswerCallOptions(
    incomingCallContext,
    "https://your-app.com/api/callbacks");

AnswerCallResult result = client.answerCall(options);
CallConnection callConnection = result.getCallConnection();
```

## Play Audio (Text-to-Speech)

```java
CallConnection callConnection = client.getCallConnection(callConnectionId);
CallMedia callMedia = callConnection.getCallMedia();

// Play text-to-speech
TextSource textSource = new TextSource()
    .setText("Welcome to Contoso. Press 1 for sales, 2 for support.")
    .setVoiceName("en-US-JennyNeural");

PlayOptions playOptions = new PlayOptions(
    List.of(textSource),
    List.of(new CommunicationUserIdentifier("<target-user>")));

callMedia.play(playOptions);

// Play audio file
FileSource fileSource = new FileSource()
    .setUrl("https://storage.blob.core.windows.net/audio/greeting.wav");

callMedia.play(new PlayOptions(List.of(fileSource), List.of(target)));
```

## Recognize DTMF Input

```java
// Recognize DTMF tones
DtmfTone stopTones = DtmfTone.POUND;

CallMediaRecognizeDtmfOptions recognizeOptions = new CallMediaRecognizeDtmfOptions(
    new CommunicationUserIdentifier("<target-user>"),
    5)  // Max tones to collect
    .setInterToneTimeout(Duration.ofSeconds(5))
    .setStopTones(List.of(stopTones))
    .setInitialSilenceTimeout(Duration.ofSeconds(15))
    .setPlayPrompt(new TextSource().setText("Enter your account number followed by pound."));

callMedia.startRecognizing(recognizeOptions);
```

## Recognize Speech

```java
// Speech recognition with AI
CallMediaRecognizeSpeechOptions speechOptions = new CallMediaRecognizeSpeechOptions(
    new CommunicationUserIdentifier("<target-user>"))
    .setEndSilenceTimeout(Duration.ofSeconds(2))
    .setSpeechLanguage("en-US")
    .setPlayPrompt(new TextSource().setText("How can I help you today?"));

callMedia.startRecognizing(speechOptions);
```

## Call Recording

```java
CallRecording callRecording = client.getCallRecording();

// Start recording
StartRecordingOptions recordingOptions = new StartRecordingOptions(
    new ServerCallLocator("<server-call-id>"))
    .setRecordingChannel(RecordingChannel.MIXED)
    .setRecordingContent(RecordingContent.AUDIO_VIDEO)
    .setRecordingFormat(RecordingFormat.MP4);

RecordingStateResult recordingResult = callRecording.start(recordingOptions);
String recordingId = recordingResult.getRecordingId();

// Pause/resume/stop
callRecording.pause(recordingId);
callRecording.resume(recordingId);
callRecording.stop(recordingId);

// Download recording (after RecordingFileStatusUpdated event)
callRecording.downloadTo(recordingUrl, Paths.get("recording.mp4"));
```

## Add Participant to Call

```java
CallConnection callConnection = client.getCallConnection(callConnectionId);

CommunicationUserIdentifier participant = new CommunicationUserIdentifier("<user-id>");
AddParticipantOptions addOptions = new AddParticipantOptions(participant)
    .setInvitationTimeout(Duration.ofSeconds(30));

AddParticipantResult result = callConnection.addParticipant(addOptions);
```

## Transfer Call

```java
// Blind transfer
PhoneNumberIdentifier transferTarget = new PhoneNumberIdentifier("+14255559999");
TransferCallToParticipantResult result = callConnection.transferCallToParticipant(transferTarget);
```

## Handle Events (Webhook)

```java
import com.azure.communication.callautomation.CallAutomationEventParser;
import com.azure.communication.callautomation.models.events.*;

// In your webhook endpoint
public void handleCallback(String requestBody) {
    List<CallAutomationEventBase> events = CallAutomationEventParser.parseEvents(requestBody);
    
    for (CallAutomationEventBase event : events) {
        if (event instanceof CallConnected) {
            CallConnected connected = (CallConnected) event;
            System.out.println("Call connected: " + connected.getCallConnectionId());
        } else if (event instanceof RecognizeCompleted) {
            RecognizeCompleted recognized = (RecognizeCompleted) event;
            // Handle DTMF or speech recognition result
            DtmfResult dtmfResult = (DtmfResult) recognized.getRecognizeResult();
            String tones = dtmfResult.getTones().stream()
                .map(DtmfTone::toString)
                .collect(Collectors.joining());
            System.out.println("DTMF received: " + tones);
        } else if (event instanceof PlayCompleted) {
            System.out.println("Audio playback completed");
        } else if (event instanceof CallDisconnected) {
            System.out.println("Call ended");
        }
    }
}
```

## Hang Up Call

```java
// Hang up for all participants
callConnection.hangUp(true);

// Hang up only this leg
callConnection.hangUp(false);
```

## Error Handling

```java
import com.azure.core.exception.HttpResponseException;

try {
    client.answerCall(options);
} catch (HttpResponseException e) {
    if (e.getResponse().getStatusCode() == 404) {
        System.out.println("Call not found or already ended");
    } else if (e.getResponse().getStatusCode() == 400) {
        System.out.println("Invalid request: " + e.getMessage());
    }
}
```

## Environment Variables

```bash
AZURE_COMMUNICATION_ENDPOINT=https://<resource>.communication.azure.com  # Required for all auth methods
AZURE_COMMUNICATION_CONNECTION_STRING=endpoint=https://...;accesskey=...  # Alternative to Entra ID auth
CALLBACK_BASE_URL=https://your-app.com/api/callbacks  # Required for webhook callbacks
AZURE_TOKEN_CREDENTIALS=prod  # Required only if DefaultAzureCredential is used in production
```

## Trigger Phrases

- "call automation Java", "IVR Java", "interactive voice response"
- "call recording Java", "DTMF recognition Java"
- "text to speech call", "speech recognition call"
- "answer incoming call", "transfer call Java"
- "Azure Communication Services call automation"

## Verifikasi

- Log `CallConnectionId` dari respons `createCall` dan pastikan event `CallConnected` masuk ke webhook.
- Uji DTMF dengan menekan angka; event `RecognizeCompleted` harus memuat digit yang sama.
- `mvn -q -DskipTests package` lolos dan aplikasi menerima POST callback (bukan 404).

## Sumber

- https://learn.microsoft.com/en-us/azure/communication-services/concepts/call-automation/call-automation
- https://github.com/Azure/azure-sdk-for-java/tree/main/sdk/communication/azure-communication-callautomation
- https://central.sonatype.com/artifact/com.azure/azure-communication-callautomation
- https://learn.microsoft.com/en-us/java/api/com.azure.communication.callautomation.callautomationclient?view=azure-java-stable
