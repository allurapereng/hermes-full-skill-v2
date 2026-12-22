---
name: azure-ai-voicelive-java
description: 'Use when Azure VoiceLive bidirectional voice needs Java.'
vendor: impor-microsoft
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# azure-ai-voicelive-java

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-java/skills/azure-ai-voicelive-java/SKILL.md` (sumber asli).

# Azure AI VoiceLive SDK for Java

Real-time, bidirectional voice conversations with AI assistants using WebSocket technology.

## Installation

```xml
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-ai-voicelive</artifactId>
    <version>1.0.0-beta.2</version>
</dependency>
```

## Environment Variables

```bash
AZURE_VOICELIVE_ENDPOINT=https://<resource>.openai.azure.com/ # Required for all auth methods
AZURE_VOICELIVE_API_KEY=<your-api-key> # Only required for AzureKeyCredential auth
AZURE_TOKEN_CREDENTIALS=prod  # Required only if DefaultAzureCredential is used in production
```

## Authentication

### API Key

```java
import com.azure.ai.voicelive.VoiceLiveAsyncClient;
import com.azure.ai.voicelive.VoiceLiveClientBuilder;
import com.azure.core.credential.AzureKeyCredential;

VoiceLiveAsyncClient client = new VoiceLiveClientBuilder()
    .endpoint(System.getenv("AZURE_VOICELIVE_ENDPOINT"))
    .credential(new AzureKeyCredential(System.getenv("AZURE_VOICELIVE_API_KEY")))
    .buildAsyncClient();
```

### DefaultAzureCredential (Recommended)

```java
import com.azure.core.credential.TokenCredential;
import com.azure.identity.AzureIdentityEnvVars;
import com.azure.identity.DefaultAzureCredentialBuilder;
import com.azure.identity.ManagedIdentityCredentialBuilder;

TokenCredential credential = new DefaultAzureCredentialBuilder()
    .requireEnvVars(AzureIdentityEnvVars.AZURE_TOKEN_CREDENTIALS)
    .build();
// Or use a specific credential directly in production:
// See https://learn.microsoft.com/java/api/overview/azure/identity-readme?view=azure-java-stable#credential-classes
// TokenCredential credential = new ManagedIdentityCredentialBuilder().build();

VoiceLiveAsyncClient client = new VoiceLiveClientBuilder()
    .endpoint(System.getenv("AZURE_VOICELIVE_ENDPOINT"))
    .credential(credential)
    .buildAsyncClient();
```

## Key Concepts

| Concept | Description |
|---------|-------------|
| `VoiceLiveAsyncClient` | Main entry point for voice sessions |
| `VoiceLiveSessionAsyncClient` | Active WebSocket connection for streaming |
| `VoiceLiveSessionOptions` | Configuration for session behavior |

### Audio Requirements

- **Sample Rate**: 24kHz (24000 Hz)
- **Bit Depth**: 16-bit PCM
- **Channels**: Mono (1 channel)
- **Format**: Signed PCM, little-endian

## Core Workflow

### 1. Start Session

```java
import reactor.core.publisher.Mono;

client.startSession("gpt-4o-realtime-preview")
    .flatMap(session -> {
        System.out.println("Session started");
        
        // Subscribe to events
        session.receiveEvents()
            .subscribe(
                event -> System.out.println("Event: " + event.getType()),
                error -> System.err.println("Error: " + error.getMessage())
            );
        
        return Mono.just(session);
    })
    .block();
```

### 2. Configure Session Options

```java
import com.azure.ai.voicelive.models.*;
import java.util.Arrays;

ServerVadTurnDetection turnDetection = new ServerVadTurnDetection()
    .setThreshold(0.5)                    // Sensitivity (0.0-1.0)
    .setPrefixPaddingMs(300)              // Audio before speech
    .setSilenceDurationMs(500)            // Silence to end turn
    .setInterruptResponse(true)           // Allow interruptions
    .setAutoTruncate(true)
    .setCreateResponse(true);

AudioInputTranscriptionOptions transcription = new AudioInputTranscriptionOptions(
    AudioInputTranscriptionOptionsModel.WHISPER_1);

VoiceLiveSessionOptions options = new VoiceLiveSessionOptions()
    .setInstructions("You are a helpful AI voice assistant.")
    .setVoice(BinaryData.fromObject(new OpenAIVoice(OpenAIVoiceName.ALLOY)))
    .setModalities(Arrays.asList(InteractionModality.TEXT, InteractionModality.AUDIO))
    .setInputAudioFormat(InputAudioFormat.PCM16)
    .setOutputAudioFormat(OutputAudioFormat.PCM16)
    .setInputAudioSamplingRate(24000)
    .setInputAudioNoiseReduction(new AudioNoiseReduction(AudioNoiseReductionType.NEAR_FIELD))
    .setInputAudioEchoCancellation(new AudioEchoCancellation())
    .setInputAudioTranscription(transcription)
    .setTurnDetection(turnDetection);

// Send configuration
ClientEventSessionUpdate updateEvent = new ClientEventSessionUpdate(options);
session.sendEvent(updateEvent).subscribe

## When to Use

- Percakapan suara real-time dua arah via WebSocket dengan `VoiceLiveAsyncClient` (Java).
- Mengatur session: model, voice, `ServerVadTurnDetection`, instructions, format audio.
- Auth `AzureKeyCredential` (API key) atau `DefaultAzureCredential` untuk VoiceLive.

- Bukan untuk: TTS/STT one-shot (pakai Azure Speech) atau chat teks biasa; untuk Python pakai `azure-ai-voicelive-py`.

## Alur kerja

1. Tambahkan `com.azure:azure-ai-voicelive:1.0.0-beta.2`.
2. Set `AZURE_VOICELIVE_ENDPOINT=https://<resource>.openai.azure.com/` dan (opsional) `AZURE_VOICELIVE_API_KEY`; produksi `AZURE_TOKEN_CREDENTIALS=prod`.
3. Builder → `VoiceLiveAsyncClient`; buka session WebSocket (lihat `## Core Workflow` → Start Session).
4. Kirim `session.update` dengan `VoiceLiveSessionOptions`: model, voice, `ServerVadTurnDetection`, instructions; audio wajib 24 kHz, 16-bit PCM, mono, little-endian.
5. Stream frame audio, tangani event, tutup session dan lepaskan socket di akhir.

## Perintah nyata

```bash
az cognitiveservices account list --query "[?kind=='OpenAI'].{name:name,loc:location}" -o table
mvn -q -DskipTests compile
curl -sI "$AZURE_VOICELIVE_ENDPOINT" | head -5
```

## Jebakan

- Endpoint VoiceLive memakai `openai.azure.com`, bukan `api.cognitive.microsoft.com` (beda dengan SDK Python).
- Format audio salah (sample rate/channel) membuat server menolak atau transkrip kacau: 24 kHz/16-bit/mono.
- `AzureKeyCredential` adalah jalur legacy; produksi pakai `DefaultAzureCredential` + `AZURE_TOKEN_CREDENTIALS`.
- Session WebSocket yang tidak ditutup membocorkan koneksi; selalu `close()` dan timeout.

## Verifikasi

- `mvn -q -DskipTests compile` bersih.
- Jalankan satu sesi pendek; log harus menunjukkan event sesi terbuka dan session options terkirim, lalu exit 0 setelah close.
- Ulangi 2x; tidak ada socket/thread tersisa (`jps`/log tidak menggantung).

## Sumber

Sumber asli: `microsoft/skills` — `.github/plugins/azure-sdk-java/skills/azure-ai-voicelive-java/SKILL.md`

- https://learn.microsoft.com/java/api/overview/azure/ai-voicelive-readme
- https://learn.microsoft.com/azure/ai-services/openai/realtime-audio
- https://github.com/Azure/azure-sdk-for-java/tree/main/sdk/ai/azure-ai-voicelive
- https://github.com/microsoft/skills
