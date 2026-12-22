# Video (async: quote → queue → poll → retrieve)

Prefix `/api/v1`. Semua field **spesifik model**: `constraints.model_type` (`text-to-video`, `image-to-video` termasuk R2V/transition, `video` termasuk v2v/upscale), `durations`, `aspect_ratios`, `resolutions` (case-sensitive: `480P`/`768P`/`1080P`/`2K`), `audio_configurable`, `audio_input`, `prompt_character_limit` (default 2500). Field tak didukung = `400`, bukan diabaikan.

## 1. Quote

```bash
curl -sS https://api.venice.ai/api/v1/video/quote -H "Content-Type: application/json" \
 -d '{"model":"wan-2.6-text-to-video","duration":"5s","aspect_ratio":"16:9","resolution":"720p","audio":true}'
```

`{"quote":0.55}` USD. Quote **membuang** field yang tak dipakai model; sukses quote ≠ body queue valid. Model upscale: quote wajib Bearer + `video_url` (x402 tak bisa quote — queue langsung, andalkan cek `402`). R2V: kirim `reference_video_total_duration` (agregat detik) dan `reference_image_count`; tanpa itu harga kurang.

## 2. Queue — field

| Field | Catatan |
|---|---|
| `model`, `prompt` | wajib (kecuali upscale & `minimax-h3-max-multi-angle`); prompt ≤ batas model |
| `negative_prompt` | batas sama dengan prompt |
| `duration` | string dari `constraints.durations` (`1s`–`30s`); upscale/v2v: detik sebagai string ≤300 atau kosong; `"Auto"` ditolak (kecuali model `*-basic` menerima `auto`/`-1`) |
| `aspect_ratio` | wajib bila model punya `aspect_ratios`; `adaptive`/`auto` hanya model `*-basic` |
| `resolution` | dari `constraints.resolutions`; upscale pakai `upscale_factor` |
| `upscale_factor` | 1/2/4, model upscale; 1 = enhance saja |
| `audio` | hanya bila `audio_configurable` |
| `image_url` | frame awal i2v; ditolak model t2v |
| `end_image_url` | frame akhir; **wajib** model transition |
| `audio_url` | model `audio_input`; WAV/MP3 ≤30 s, ≤15 MB |
| `video_url` | wajib upscale & v2v |
| `reference_image_urls[]`, `reference_video_urls[]`, `reference_audio_urls[]` | donor R2V; audio harus dipasangkan ≥1 gambar/video; sebut `<Audio 1>` di prompt |
| `reference_document_urls[]` | ≤1, hanya `wan-3-0-reference-to-video`, ≤100 MB |
| `elements[]` | ≤4, Kling O3/`kling-v3-4k`; `frontal_image_url` + ≤3 ref atau `video_url`; sebut `@Element1` |
| `scene_image_urls[]` | ≤4, model sama; sebut `@Image1` |
| `camera_trajectory[]` | 2–12, `minimax-h3-max-multi-angle` |
| `omni_reference_task_type` | `auto`/`reference`/`edit`/`extend` (Seedance 2.5 basic) |
| `bitrate_mode` | `standard`/`high`, Seedance 2.x |
| `image_references[]`, `video_references[]` | referensi bertipe (`@ref_name`) |
| `voice_id` | preset Grok voice (`eve`) |
| `consents` | atestasi wajah Seedance |

Batas referensi (gambar/video/audio per klipp): Seedance 2.0 9/3/3 · Seedance 2.5 30/10/10 · Wan 3.0 10/5/5 · MiniMax H3 9/3/3 · Kling O3 4–7/–/– · Gemini Omni 3–10/–/–. Lebih = `400`. Rasio sisi gambar di luar `reference_image_min/max_aspect_ratio` (0,4–2,5) ditolak.

Respons: `{model, queue_id}` (+`download_url` untuk model VPS-backed seperti Grok Imagine; valid 24 jam). Validasi + cek saldo terjadi **sebelum** `200`; API key sudah ditagih di situ, screening konten menyusul dan muncul di retrieve. Kegagalan biasanya direfund (`credits_refunded`), kecuali model Runway pada penolakan kebijakan (`credits_refunded:false`).

## 3. Retrieve (loop)

Body hanya `model`, `queue_id`, `delete_media_on_completion` (default false). `PROCESSING` → JSON ber-`average_execution_time` (P80, ms); selesai → byte `video/mp4`, atau JSON `COMPLETED` untuk model `download_url` (lalu `GET` URL tanpa auth). Poll 5–15 s; 429/502/503 transien; kegagalan terminal diputar ulang pada id sama. `queue_id` kedaluwarsa 24 jam → `400`.

```bash
r=$(curl -sS .../video/retrieve -H "Authorization: Bearer $K" -H 'Content-Type: application/json' \
 -d '{"model":"...","queue_id":"...","delete_media_on_completion":true}' -o clip.mp4 -w '%{http_code} %{content_type}')
case "$r" in "200 video/"*) : ;; "429 "*|"502 "*|"503 "*) sleep 15 ;; *) cat clip.mp4 ;; esac
```

## Resep

- **i2v**: generate still dulu (`/image/generate`), lalu queue dengan `image_url` model image-to-video.
- **Transition**: `image_url` + `end_image_url` pada model transition.
- **R2V karakter**: `reference_image_urls` (+ audio donor bila perlu), sebut `@Element`/`Picture` di prompt.
- **Upscale**: `video_url` + `upscale_factor`, tanpa `duration`; quote butuh kunci.
- **Multi-angle**: `camera_trajectory` 2–12 titik, prompt opsional.

## Jebakan

- `duration` string (`"5s"`), bukan angka; quote mengabaikan field, queue menolak.
- Model t2v menolak `image_url`.
- Polling tidak memulai job baru, tapi status dibatasi 120/menit.
- `/video/transcriptions` `410` → analisis video lewat chat `video_url` (maks 3).
- `/video/complete` menolak id dari `/video/queue`; pakai `delete_media_on_completion`.
- Model Runway tetap menagih walau ditolak kebijakan konten.
