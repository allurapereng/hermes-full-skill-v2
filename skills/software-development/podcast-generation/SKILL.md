---
name: podcast-generation
description: Use when generating podcast audio via Azure Realtime API.
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [podcast, azure-openai, realtime, websocket, audio, pcm, wav]
triggers:
  - "generate podcast or audio narrative from a text prompt"
  - "stream PCM audio from Azure OpenAI Realtime API and convert it to WAV/base64"
  - "play returned base64 WAV in the browser"
dependencies: [python3, openai, websockets]
metadata:
  hermes:
    category: software-development
    tags: [audio, podcast, azure-openai]
    related_skills: [tts, audio-transcriber]
---

# Podcast generation

Text prompt → Azure OpenAI Realtime API (WebSocket) → PCM 24 kHz/16-bit/mono →
WAV base64 untuk diputar di frontend.

## When to use

- Request **podcast / audio narrative** dari teks (ringkasan, riset, script) lewat Azure Realtime API.
- Perlu **stream audio events** (`response.output_audio.delta`) + transkrip (`response.output_audio_transcript.delta`).
- Ingin mengembalikan **base64 WAV** ke frontend dan memutarnya di browser.
- Debug alur: env var Realtime, format PCM, durasi, atau event `response.done`/`error`.

Bukan untuk: TTS biasa satu-shot tanpa realtime (pakai `tts`); transkripsi audio jadi teks (pakai `audio-transcriber`); music generation (pakai `audiocraft-audio-generation`).

## Alur

1. **Configure env** Realtime API (`AZURE_OPENAI_AUDIO_*`) — lihat blok di bawah.
2. **Connect via WebSocket** ke `wss://<endpoint>/openai/v1` dengan `AsyncOpenAI(websocket_base_url=..., api_key=...)`.
3. **`session.update`**: set `type: realtime`, `audio.output.voice`, `audio.output.format = {"type":"audio/pcm","rate":24000}`, `output_modalities: ["audio"]`, `instructions`.
4. **Kirim prompt**: `conversation.item.create` (`role: user`, `input_text`) lalu `response.create`.
5. **Kumpulkan event**: `response.output_audio.delta` (base64 PCM) dan `response.output_audio_transcript.delta` (teks).
6. **Tunggu `response.done`**; bila `response.status != "completed"` → gagal, jangan potong diam-diam.
7. **Convert PCM → WAV** dengan `scripts/pcm_to_wav.py`, lalu base64 untuk frontend.
8. **Frontend play**: base64 → Blob → `URL.createObjectURL` → `Audio.play()` (harus dari user gesture) dan `revokeObjectURL` di `onended`/`onerror`.

Event yang harus ditangani:

- `response.output_audio.delta` - Base64 audio chunk
- `response.output_audio_transcript.delta` - Transcript text
- `response.done` - Generation complete (cek `event.response.status == "completed"`)
- `error` - Handle with `event.error.message`

Spec audio:

- **Input**: Text prompt
- **Output**: PCM audio (24kHz, 16-bit, mono)
- **Storage**: Base64-encoded WAV → durasi = `len(pcm) // (24000 * 2)` detik
- **Full architecture**: references/architecture.md
- **Code examples**: references/code-examples.md
- **PCM conversion**: `scripts/pcm_to_wav.py` (maks 32 MiB, mono/stereo 16-bit)

## Perintah kunci

```bash
export AZURE_OPENAI_AUDIO_API_KEY=your_realtime_api_key
export AZURE_OPENAI_AUDIO_ENDPOINT=https://your-resource.cognitiveservices.azure.com
export AZURE_OPENAI_AUDIO_DEPLOYMENT=gpt-realtime-mini
```

```python
import base64, os
from openai import AsyncOpenAI
import sys; sys.path.insert(0, "scripts")
from pcm_to_wav import pcm_to_wav

endpoint = os.environ["AZURE_OPENAI_AUDIO_ENDPOINT"].rstrip("/")
ws_url = endpoint.replace("https://", "wss://", 1) + "/openai/v1"
client = AsyncOpenAI(websocket_base_url=ws_url,
                     api_key=os.environ["AZURE_OPENAI_AUDIO_API_KEY"])

audio, transcript = [], []
async with client.realtime.connect(model=os.environ["AZURE_OPENAI_AUDIO_DEPLOYMENT"]) as conn:
    await conn.session.update(session={
        "type": "realtime",
        "audio": {"output": {"voice": "alloy", "format": {"type": "audio/pcm", "rate": 24000}}},
        "output_modalities": ["audio"],
        "instructions": "Narrator creating a podcast. Speak naturally, don't ask questions.",
    })
    await conn.conversation.item.create(item={
        "type": "message", "role": "user",
        "content": [{"type": "input_text", "text": "Episode 1: ..."}],
    })
    await conn.response.create()
    async for event in conn:
        if event.type == "response.output_audio.delta":
            audio.append(base64.b64decode(event.delta))
        elif event.type == "response.output_audio_transcript.delta":
            transcript.append(event.delta)
        elif event.type == "response.done":
            if event.response.status != "completed":
                raise RuntimeError("Incomplete audio response")
            break
        elif event.type == "error":
            raise RuntimeError(f"realtime: {event.error.message}")

wav = pcm_to_wav(b"".join(audio), sample_rate=24000)
print(len(wav), len("".join(transcript)))
```

```javascript
// Convert base64 WAV to playable blob
const base64ToBlob = (base64, mimeType) => {
  const bytes = atob(base64);
  const arr = new Uint8Array(bytes.length);
  for (let i = 0; i < bytes.length; i++) arr[i] = bytes.charCodeAt(i);
  return new Blob([arr], { type: mimeType });
};

const audioBlob = base64ToBlob(response.audio_data, 'audio/wav');
const audioUrl = URL.createObjectURL(audioBlob);
const player = new Audio(audioUrl);
player.onended = () => URL.revokeObjectURL(audioUrl);
player.onerror = () => URL.revokeObjectURL(audioUrl);
// Invoke from a user gesture and handle autoplay rejection/teardown.
player.play().catch(() => URL.revokeObjectURL(audioUrl));
```

## Jebakan

- **Endpoint `https://` dipakai mentah** → koneksi gagal; ganti skema ke `wss://` dan tambah `/openai/v1`.
- **Deployment name = model name**? Tidak selalu; `model=` harus nama deployment di resource Azure, nama model saja bisa 404.
- **Format salah** (mis. tidak set `audio/pcm` 24000) → `pcm_to_wav` menghasilkan WAV rusak/pitch salah; cek `rate` di session, bukan asumsi.
- **`response.done` dengan status non-completed** dianggap sukses → audio terpotong tanpa error.
- **`len(pcm) % (channels*2) != 0`** → helper melempar "Incomplete PCM frame"; jangan buang byte sisa diam-diam.
- **Autoplay diblokir** browser tanpa user gesture → `player.play()` reject; tangani dan revoke URL.
- **Voice name** contoh historis bisa tak tersedia di deployment baru — verifikasi dukungan sebelum menjanjikan suara tertentu.
- **Blob URL tidak di-revoke** → memori bocor di sesi panjang.
- API key hanya dari env; jangan pernah masuk prompt atau log.

## Rujukan

- references/architecture.md — desain stack lengkap
- references/asli.md — ringkasan alur + event
- references/code-examples.md — integrasi backend/frontend (AsyncOpenAI realtime)
- scripts/pcm_to_wav.py — PCM → WAV (batas & validasi input)

## Guardrail

- Jangan menuliskan API key ke kode, prompt, atau output; hanya dari env.
- Jangan mengklaim audio valid tanpa memeriksa panjang WAV/durasi dan status `completed`.
- Tidak ada retry loop tak terbatas ke endpoint berbayar; batasi percobaan dan catat biaya.
- Keluaran bukan pengganti review manusia untuk konten yang dipublikasikan.

## Kriteria selesai

- [ ] Ketiga env var terisi dan `ws_url` berawalan `wss://` + `/openai/v1`.
- [ ] `session.update` memakai `audio/pcm` rate 24000, `output_modalities: ["audio"]`.
- [ ] Event `delta`/`done`/`error` ditangani; status non-completed melempar error.
- [ ] `pcm_to_wav` exit sukses, durasi = `len(pcm) // 48000` detik.
- [ ] Frontend memutar dari user gesture dan me-revoke object URL.

## Verifikasi

- Jalankan `scripts/pcm_to_wav.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Uji satu kasus sah dan satu kasus salah (PCM ganjil) — harus beda status.

## Sumber

- https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/realtime-audio-websockets
- https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/realtime-audio-session-configuration
- https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/realtime-audio
