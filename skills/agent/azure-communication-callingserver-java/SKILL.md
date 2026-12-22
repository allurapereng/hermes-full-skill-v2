---
name: azure-communication-callingserver-java
description: "Use when maintaining legacy CallingServer Java code."
version: 1.1.0
author: hermes
license: MIT
vendor: impor-microsoft
tags: [azure, communication, callingserver, java, migration, deprecated]
triggers: ["callingserver legacy", "deprecated calling SDK", "azure-communication-callingserver", "migrate callingserver to callautomation"]
dependencies: ["Java/Maven proyek legacy", "com.azure:azure-communication-callingserver:1.0.0-beta.5", "akses connection string Azure Communication Services"]
metadata:
  hermes:
    category: agent
    related_skills: ["azure-communication-callautomation-java", "azure-communication-callingserver-java", "azure-communication-common-java"]
---

# azure-communication-callingserver-java

> Ditulis ulang dari `microsoft/skills` :: `.github/plugins/azure-sdk-java/skills/azure-communication-callingserver-java/SKILL.md` (sumber asli).

# Azure Communication CallingServer (Java) - DEPRECATED

> **⚠️ DEPRECATED**: This SDK has been renamed to **Call Automation**. For new projects, use `azure-communication-callautomation` instead. This skill is for maintaining legacy code only.

## When to use

- Proyek masih memakai dependency `com.azure:azure-communication-callingserver` (legacy, beta.5) dan perlu dipelihara atau dimigrasi.
- Kode memakai `CallingServerClient`, `CallingServerClientBuilder`, `ServerCall`, atau API recording legacy.
- Pengguna bertanya padanan kelas/API lama ke Call Automation sebelum mengganti dependency.
- **Bukan untuk:** proyek baru — langsung gunakan `azure-communication-callautomation-java`; fitur Call Automation terkini (outbound/inbound call, DTMF, TTS/STT, transfer) di luar migrasi legacy.

## Migration to Call Automation

```xml
<!-- OLD (deprecated) -->
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-communication-callingserver</artifactId>
    <version>1.0.0-beta.5</version>
</dependency>

<!-- NEW (use this instead) -->
<dependency>
    <groupId>com.azure</groupId>
    <artifactId>azure-communication-callautomation</artifactId>
    <version>1.6.0</version>
</dependency>
```

## Class Name Changes

| CallingServer (Old) | Call Automation (New) |
|---------------------|----------------------|
| `CallingServerClient` | `CallAutomationClient` |
| `CallingServerClientBuilder` | `CallAutomationClientBuilder` |
| `CallConnection` | `CallConnection` (same) |
| `ServerCall` | Removed - use `CallConnection` |

## Legacy Client Creation

```java
// OLD WAY (deprecated)
import com.azure.communication.callingserver.CallingServerClient;
import com.azure.communication.callingserver.CallingServerClientBuilder;

CallingServerClient client = new CallingServerClientBuilder()
    .connectionString("<connection-string>")
    .buildClient();

// NEW WAY
import com.azure.communication.callautomation.CallAutomationClient;
import com.azure.communication.callautomation.CallAutomationClientBuilder;

CallAutomationClient client = new CallAutomationClientBuilder()
    .connectionString("<connection-string>")
    .buildClient();
```

## Legacy Recording

```java
// OLD WAY
StartRecordingOptions options = new StartRecordingOptions(serverCallId)
    .setRecordingStateCallbackUri(callbackUri);

StartCallRecordingResult result = client.startRecording(options);
String recordingId = result.getRecordingId();

client.pauseRecording(recordingId);
client.resumeRecording(recordingId);
client.stopRecording(recordingId);

// NEW WAY - see azure-communication-callautomation skill
```

## For New Development

**Do not use this SDK for new projects.**

See the `azure-communication-callautomation-java` skill for:
- Making outbound calls
- Answering incoming calls
- Call recording
- DTMF recognition
- Text-to-speech / speech-to-text
- Adding/removing participants
- Call transfer

## Trigger Phrases

- "callingserver legacy", "deprecated calling SDK"
- "migrate callingserver to callautomation"

## Perintah nyata

```bash
# lihat dependency legacy yang benar-benar terbawa
mvn dependency:tree -Dincludes=com.azure:azure-communication-callingserver

# cari semua import/API legacy di source
grep -rn "com.azure.communication.callingserver\|CallingServerClient\|ServerCall" src/

# setelah ganti dependency, cek callautomation masuk dan kompilasi
mvn dependency:tree -Dincludes=com.azure:azure-communication-callautomation
mvn -q -DskipTests package
```

## Jebakan

- `1.0.0-beta.5` adalah versi legacy; jangan menaikkan ke versi beta lain sebagai "perbaikan" — migrasikan ke Call Automation.
- `ServerCall` dihapus di Call Automation; ganti dengan `CallConnection`, bukan membuat pembungkus palsu.
- Namespace berubah dari `com.azure.communication.callingserver` ke `com.azure.communication.callautomation`; import lama akan gagal kompilasi.
- Recording API lama tidak identik; jangan menyalin `startRecording` mentah tanpa memeriksa API Call Automation.
- Jangan membocorkan connection string di log atau jawaban.
- Untuk proyek baru, jangan menawarkan skill ini sebagai jalan utama.

## Verifikasi

- `mvn dependency:tree` tidak lagi memuat `azure-communication-callingserver` di goal akhir migrasi.
- `grep` tidak menemukan import legacy; `mvn package` lulus.
- Jalankan satu alur recording/call pada lingkungan uji dan periksa callback/recording ID nyata.
- Uji negatif: build dengan import legacy harus gagal, membuktikan penggantian benar-benar terjadi.

## Verifikasi skill

- Jalankan 2× perintah kunci; hasil harus stabil.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Sumber

- https://github.com/microsoft/skills/blob/main/.github/plugins/azure-sdk-java/skills/azure-communication-callingserver-java/SKILL.md — sumber asli skill.
- https://raw.githubusercontent.com/microsoft/skills/main/.github/plugins/azure-sdk-java/skills/azure-communication-callingserver-java/SKILL.md — versi mentah upstream.
- https://github.com/microsoft/skills/blob/main/.github/plugins/azure-sdk-java/skills/azure-communication-callingserver-java/references/examples.md — panduan migrasi contoh.
- https://central.sonatype.com/artifact/com.azure/azure-communication-callautomation — artifact Call Automation di Maven Central.
