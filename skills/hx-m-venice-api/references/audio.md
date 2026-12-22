# Audio: TTS, musik/SFX, transkripsi, voice changer

Prefix `/api/v1`. Tiga jalur berbeda: **sinkron** `/audio/speech` (per karakter), **async** `/audio/queue` (musik/SFX/TTS berkarakter), **voice-changer** (speech-to-speech, per menit sumber). Semua body ketat: field tak didukung `400`.

## TTS — `POST /audio/speech`

| Field | Nilai | Catatan |
|---|---|---|
| `input` | 1–4096 char, ada teks terucap | markup/emoji saja → `400 "Input must contain speakable text"` |
| `model` | wajib | default skema `tts-kokoro` tak pernah dipakai; tanpa `model` = `400` |
| `voice` | nama voice model itu, handle `vv_…`, atau provider Voice ID (`supports_custom_voice_id`) | case-sensitive (`eve` ≠ `Eve`); voice model lain `400` |
| `response_format` | dari `supported_formats` | jangan asumsikan mp3: Inworld/Chatterbox/Orpheus/Gradium default `wav` |
| `speed` | 0.25–4.0 | diteruskan Kokoro; dijepit xAI 0.7–1.5, ElevenLabs Turbo 0.7–1.2, MiniMax 0.5–2; lain diabaikan |
| `streaming` | bool | `true` = chunked; Venice-only, bukan field SDK OpenAI |
| `language` | kode spesifik model | Qwen 3 nama penuh · xAI `en` · Gemini `English (US)`; Gradium tak punya |
| `prompt`, `temperature`, `top_p` | gaya/emosi | hanya Qwen 3 & Gemini Flash (`top_p` Qwen saja) |

```bash
curl -sS https://api.venice.ai/api/v1/audio/speech -H "Authorization: Bearer $K" \
 -H 'Content-Type: application/json' \
 -d '{"model":"tts-xai-v1","voice":"eve","input":"Halo.","response_format":"mp3","speed":1.0}' -o out.mp3
```

Klon: `POST /audio/voices` multipart `file` (≤25 MB) atau `audio_url` → `vv_…`; handle Chatterbox kedaluwarsa 7 hari. Tak ada `GET /audio/voices`; daftar voice ada di `model_spec.voices` (`GET /models?type=tts`).

## Musik / SFX — async

`/audio/quote` (tanpa auth) → `/audio/queue` (40/min) → `/audio/retrieve` (120/min) → `/audio/complete`.

| Field | Catatan |
|---|---|
| `model` | dari `GET /models?type=music` |
| `prompt` | `min_prompt_length`..`prompt_character_limit` |
| `lyrics_prompt` | hanya `supports_lyrics`; `lyrics_required` pada `minimax-music-v2*` |
| `lyrics_optimizer` | tulis lirik dari prompt; jangan kirim `lyrics_prompt` bersamaan |
| `force_instrumental` | `supports_force_instrumental` |
| `loop` | `supports_loop` (`elevenlabs-sound-effects-v2`) |
| `duration_seconds` | dari `duration_options`/`min_duration`/`max_duration`; `seed-audio-1-0` tak menerima (cap 120 s direservasi) |
| `voice`, `speed`, `language_code` | model vokal/TTS berkarakter |

Bentuk `pricing`: `durations` (tier per detik) · `generation` (flat/job) · `per_second` · `per_thousand_characters` (butuh `character_count` di quote). Model `voice_changer: true` ditolak di sini → `/audio/voice-changer/*`.

Quote dulu, bandingkan dengan `accessPermitted`/`balances` (`/api_keys/rate_limits`) atau `/x402/balance`. Simpan `queue_id` **dan** `model`; media hilang setelah `complete`/`delete_media_on_completion`; poll 2–5 s.

## Transkripsi — `POST /audio/transcriptions`

Multipart: `file` (≤25 MB), `model` (wajib — default tak berlaku), `response_format=json`, `timestamps=true|false`, `language?`. Balasan `{text, duration?, timestamps?}`; granuralitas per model (`segment`/`word`/`char`). Tak ada `verbose_json`/`srt`/`vtt`. JSON+base64 tak didukung. File >25 MB: potong dulu (`ffmpeg -f segment -segment_time 600`), transkripsi per potong, offsetkan timestamp.

## Voice changer — `POST /audio/voice-changer/queue` → `/retrieve`

Model = entri `type=music` dengan `voice_changer:true` (`elevenlabs-voice-changer`). Field: `model`, `voice`, `file` **atau** `audio_url` (jangan keduanya), `remove_background_noise?`, `seed?`. Format sumber dari `accepted_audio_formats` (mp3/wav/ogg/mp4/aac), maks `max_source_audio_duration_seconds` (300). Tagihan per menit **sumber** dibulatkan ke atas → potong senyap. Video (MP4 ber-audio) ditolak: ekstrak track dulu. `404` pada model = kunci belum dibukakan. `504` di retrieve = provider tak menerima, direfund.

## Error khusus

`502` TTS = kegagalan upstream sementara, retry backoff. `422` = kebijakan konten (refund, kecuali DIEM epoch lama). `403` = `PRIVATE_ONLY` + model `anonymized`, atau region. `404` retrieve = media kedaluwarsa/terhapus.

## Jebakan

- `input` 4096: pecah per kalimat, gabung audio di klien.
- Format tak didukung = `400`; cek `supported_formats`.
- Voice case-sensitive; handle kloning hanya untuk `model` pembuatnya.
- Jangan retry queue setelah `200` — sudah ditagih; simpan `queue_id` dan poll.
