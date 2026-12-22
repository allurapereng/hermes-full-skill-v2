---
name: pipecat-friday-agent
description: "Use when wiring a Pipecat local voice agent loop."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Pipecat F.R.I.D.A.Y. (local voice agent)

Blueprint voice agent real-time bergaya F.R.I.D.A.Y.: Pipecat pipeline dengan
**STT OpenAI** (`whisper-1` / `gpt-4o-transcribe`), **LLM Google Gemini 2.5 Flash**
(lewat shim format pesan), **TTS OpenAI** (`gpt-4o-mini-tts`, voice `nova`), dan
**transport audio lokal** (mic + speaker). Semua jalan di satu mesin.

## When to Use

- Membangun voice assistant real-time yang mendengar mic dan menjawab lewat speaker lokal.
- Merangkai STT + LLM + TTS dari provider berbeda dalam satu pipeline Pipecat (OpenAI + Google).
- Debug audio choppy/latensi, VAD, sample rate, atau error format pesan Gemini pada loop suara.
- Bukan untuk: bot telepon/WebRTC produksi (pakai transport Twilio/WebRTC Pipecat); bukan untuk text-only chatbot; bukan untuk fine-tuning model suara.

## Alur kerja

1. **Install.** `pip install pipecat-ai[openai,google,silero] python-dotenv` (+ dependensi audio lokal OS).
2. **Env.** `.env` berisi `OPENAI_API_KEY` dan `GOOGLE_API_KEY`; script keluar dengan exit 1 bila salah satu kosong.
3. **Cari device index speaker.** Jalankan probe kecil (mis. `test_audio_output.py` atau skrip
   `sounddevice` 10 baris) yang mencetak daftar device; set `OUTPUT_DEVICE` di bagian atas
   `scripts/friday_agent.py` (contoh default: `6`).
4. **Konfigurasi.** `WHISPER_MODEL` (`whisper-1` atau `gpt-4o-transcribe`), `TTS_VOICE`
   (`nova` tenang, `shimmer` hangat, `onyx` dalam), `audio_in_sample_rate=16000`,
   `audio_out_sample_rate=24000` (wajib cocok dengan TTS).
5. **Pipeline.** `LocalAudioTransport` (VAD Silero aktif, passthrough) → `OpenAISTTService` →
   `LLMUserContextAggregator` → `GoogleLLMService("gemini-2.5-flash")` → `LLMAssistantContextAggregator`
   → `OpenAITTSService(voice=TTS_VOICE, model="gpt-4o-mini-tts", sample_rate=24000)` → output transport.
6. **Jalankan.** `python scripts/friday_agent.py`, lalu uji satu perintah pendek; interrupt dengan Ctrl-C.

## Perintah nyata

```bash
python -m venv .venv && . .venv/bin/activate
pip install pipecat-ai[openai,google,silero] python-dotenv
cat > .env <<'EOF'
OPENAI_API_KEY=your_openai_key
GOOGLE_API_KEY=your_google_key
EOF
python scripts/friday_agent.py
```

Kerangka pipeline (sesuai `scripts/friday_agent.py`):

```python
transport = LocalAudioTransport(
    params=LocalAudioTransportParams(
        audio_in_enabled=True,
        audio_out_enabled=True,
        audio_in_sample_rate=16000,
        audio_out_sample_rate=24000,
        output_device_index=OUTPUT_DEVICE,
        vad_enabled=True,
        vad_analyzer=SileroVADAnalyzer(),
        vad_audio_passthrough=True,
    )
)
stt = OpenAISTTService(api_key=openai_key, model=WHISPER_MODEL)
llm = GoogleLLMService(api_key=google_key, model="gemini-2.5-flash")
tts = OpenAITTSService(api_key=openai_key, voice=TTS_VOICE,
                       model="gpt-4o-mini-tts", sample_rate=24000)
```

## Shim format pesan Google

Context aggregator Pipecat memakai dict gaya OpenAI `{role, content}`, sedangkan `GoogleLLMService`
mengharapkan `{role, parts:[{text}]}`. `GoogleSafeMessage` / `GoogleSafeContext` di script
mengonversi `to_json_dict()` → `{"role": ..., "parts": [{"text": ...}]}` dan menyediakan
`add_message`, `get_messages`, `clear`. Bila muncul `Validation error` untuk message format,
periksa shim ini dulu sebelum menuduh SDK.

## Jebakan

- **Sample rate TTS**: OpenAI TTS mengeluarkan 24 kHz PCM; `audio_out_sample_rate` harus 24000, kalau tidak suara jadi tinggi/lambat.
- **Device index salah** → audio terputus/terdiam; cek `OUTPUT_DEVICE` dengan probe device.
- **Whisper menunggu utterance penuh** (VAD mendeteksi silence) — bukan streaming; jangan harap transkrip parsial.
- **Tanpa VAD Silero**: noise latar memicu LLM terus-menerus; VAD + `vad_audio_passthrough` wajib.
- **Prompt taktis**: balasan pendek dan padat ("Systems nominal. Ready for commands."), bukan filler "Hello, how can I help you today?" — filler menambah latensi.
- **Versi pipecat**: import path (`pipecat.services.openai.stt`, `pipecat.audio.vad.silero`, `pipecat.transports.local.audio`) berubah antar rilis; samakan dengan versi terpasang sebelum mengutip modul.
- **Device hanya-tunggal**: mic/speaker eksklusif pada sebagian OS; jangan jalankan dua instance bersamaan.
- Jangan commit `.env`; kunci API jangan di-inline di kode.

## Troubleshooting

| Gejala | Penyebab umum | Perbaikan |
|---|---|---|
| Audio choppy/lambat | device index salah, buffer/CPU | probe device, set `OUTPUT_DEVICE` |
| Suara tinggi/slow | sample rate mismatch | `audio_out_sample_rate=24000` |
| `Validation error` format | shim Google tidak aktif | pastikan `GoogleSafeContext` dipakai |
| LLM terus terpicu | VAD mati/ambang salah | aktifkan Silero VAD, isolasi mic |
| Kunci kosong | `.env` tidak dimuat | cek `load_dotenv()`, path `.env` di cwd |

## Rujukan

- references/asli.md
- scripts/friday_agent.py

## Verifikasi

- Jalankan `scripts/friday_agent.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://docs.pipecat.ai/
- https://docs.pipecat.ai/server/services/tts/openai
- https://github.com/pipecat-ai/pipecat
- https://ai.google.dev/gemini-api/docs
