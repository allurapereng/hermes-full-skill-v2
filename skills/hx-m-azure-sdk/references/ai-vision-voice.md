# Vision (analisa gambar) & Voice Live (percakapan suara) — java

## Image Analysis

```xml
<dependency><groupId>com.azure</groupId><artifactId>azure-ai-vision-imageanalysis</artifactId>
  <version>1.1.0-beta.1</version></dependency>
```
```java
ImageAnalysisClient client = new ImageAnalysisClientBuilder()
    .endpoint(System.getenv("VISION_ENDPOINT"))
    .credential(new KeyCredential(System.getenv("VISION_KEY"))).buildClient();
ImageAnalysisAsyncClient ac = new ImageAnalysisClientBuilder()      // async
    .endpoint(endpoint).credential(new KeyCredential(key)).buildAsyncClient();
```
Entra ID: `.credential(new DefaultAzureCredentialBuilder().build())`.

```java
ImageAnalysisResult r = client.analyze(
    BinaryData.fromFile(new File("image.jpg").toPath()),
    Arrays.asList(VisualFeatures.CAPTION),
    new ImageAnalysisOptions().setGenderNeutralCaption(true));
System.out.println(r.getCaption().getText() + " " + r.getCaption().getConfidence());

client.analyzeFromUrl(url, Arrays.asList(VisualFeatures.OBJECTS), null);   // dari URL
```

Fitur: `CAPTION`, `DENSE_CAPTIONS`, `READ` (OCR), `OBJECTS`, `TAGS`, `PEOPLE`, `SMARTCROPS`.
OCR membongkar `getRead().getBlocks() → getLines() → getWords()` (teks + polygon + confidence).
Error: periksa `getResponse().getStatusCode()`; pesan di `getMessage()`.

Batas citra: JPEG/PNG/GIF/BMP/WEBP/ICO/TIFF/MPO, < 20 MB, 50×50 – 16000×16000 px.

## Voice Live (real-time, bidirectional)

```xml
<dependency><groupId>com.azure</groupId><artifactId>azure-ai-voicelive</artifactId>
  <version>1.0.0-beta.2</version></dependency>
```
```java
VoiceLiveAsyncClient client = new VoiceLiveClientBuilder()
    .endpoint(System.getenv("AZURE_VOICELIVE_ENDPOINT"))
    .credential(new AzureKeyCredential(System.getenv("AZURE_VOICELIVE_API_KEY"))).buildAsyncClient();
```

Wajib pola reaktif (`Mono`/`Flux`). Urutan: `startSession("gpt-4o-realtime-preview")` →
`session.receiveEvents().subscribe(...)` → kirim `ClientEventSessionUpdate(options)` →
`session.sendInputAudio(BinaryData.fromBytes(chunk))` → tutup sesi saat selesai.

`VoiceLiveSessionOptions`: `setInstructions`, `setVoice(new OpenAIVoice(OpenAIVoiceName.ALLOY))`
atau suara Azure, `setModalities(TEXT, AUDIO)`, `setInputAudioFormat(PCM16)`,
`setOutputAudioFormat(PCM16)`, `setInputAudioSamplingRate(24000)`,
`setInputAudioNoiseReduction(NEAR_FIELD)`, `setInputAudioEchoCancellation()`,
`setInputAudioTranscription(WHISPER_1)`.

Turn detection `ServerVadTurnDetection`: `setThreshold(0.5)`, `setPrefixPaddingMs(300)`,
`setSilenceDurationMs(500)`, `setInterruptResponse(true)` (izinkan interupsi),
`setAutoTruncate(true)`, `setCreateResponse(true)`.

Audio input: PCM16, 24 kHz, mono, little-endian. Event penting: `SESSION_CREATED`,
`INPUT_AUDIO_BUFFER_SPEECH_STARTED/STOPPED`, delta transkrip, error. Tangani interupsi dan tutup
sesi dengan benar; function calling tersedia lewat event tool.
